#!/usr/bin/env python3
"""Compare the tables drawn on a board (standard section 8) with the schema the Alembic migrations build.

  data_code.py BOARD.excalidraw [BOARD2.excalidraw ...] MIGRATIONS_DIR   prints the differences
  data_code.py --check                                                   self-check, invented data

Reads only. Board: a text block whose first line is a snake_case name and whose next lines start with
"- " is a table; a top-level "- " line is a field; "PK", "#", "nullable" and "unique" are read outside
parentheses ("(#target)" also marks a key). Blocks named `table.field` are value lists, not tables.
Code: the upgrade() of each migration, replayed in revision order (create/drop/rename table,
add/drop/alter column, unique index or constraint, foreign key, batch_alter_table).
Not compared: types, value lists (they live in the code's enums), raw SQL (op.execute is listed).
"""
import ast, json, re, sys
from pathlib import Path

NAME = re.compile(r"^[a-z][a-z0-9_]*$")

# ---- board ---------------------------------------------------------------

def board_tables(text_blocks):
    """({table: {field: {"pk","fk","nullable","unique"} flags}}, [fields written twice])"""
    out, dups = {}, []
    for text in text_blocks:
        lines = text.split("\n")
        if not NAME.match(lines[0].strip()) or len(lines) < 2 or not lines[1].startswith("- "):
            continue
        fields, cur = {}, None
        for line in lines[1:]:
            if line.startswith("- "):
                cur = [line[2:]]
                fields[len(fields)] = cur
            elif cur is not None and not line.startswith(" "):
                cur.append(line)          # a wrapped line of the same field
        table = {}
        for parts in fields.values():
            raw = " ".join(parts).strip()
            name = re.split(r"[\s:#(]", raw, maxsplit=1)[0]
            if not NAME.match(name):
                continue
            bare = re.sub(r"\([^)]*\)?", "", raw)
            flags = {f for f in ("nullable", "unique") if re.search(rf"\b{f}\b", bare)}
            if re.search(r"\bPK\b", bare):
                flags.add("pk")
            if "#" in raw:
                flags.add("fk")
            if name in table:
                dups.append(f"{lines[0].strip()}.{name}")
            table[name] = flags
        out[lines[0].strip()] = table
    return out, dups

def board_from_files(paths):
    blocks = []
    for p in paths:
        d = json.loads(Path(p).read_text())
        blocks += [e.get("originalText") or e.get("text", "") for e in d.get("elements", [])
                   if e.get("type") == "text" and not e.get("isDeleted")]
    return board_tables(blocks)

# ---- migrations ----------------------------------------------------------

def _s(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Call) and node.args:          # op.f("name")
        return _s(node.args[0])
    return None

def _kw(call, name, default=None):
    for k in call.keywords:
        if k.arg == name and isinstance(k.value, ast.Constant):
            return k.value.value
    return default

def _fn(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""

def _strs(node):
    return [_s(e) for e in node.elts] if isinstance(node, (ast.List, ast.Tuple)) else []

def _column(call):
    """sa.Column("name", type, ...) -> (name, flags)"""
    name = _s(call.args[0]) if call.args else None
    flags = set()
    if _kw(call, "nullable", True) and not _kw(call, "primary_key", False):
        flags.add("nullable")
    if _kw(call, "primary_key", False):
        flags.add("pk")
    if _kw(call, "unique", False):
        flags.add("unique")
    if any(isinstance(a, ast.Call) and _fn(a) == "ForeignKey" for a in call.args):
        flags.add("fk")
    return name, flags

def _ordered(files):
    """Migration files in revision order (down_revision chain); branches keep file order."""
    info = {}
    for f in files:
        tree = ast.parse(Path(f).read_text())
        rev = down = None
        for n in tree.body:
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target if isinstance(n, ast.AnnAssign) else None
            if isinstance(t, ast.Name) and n.value is not None:
                if t.id == "revision":
                    rev = _s(n.value)
                elif t.id == "down_revision":
                    down = _s(n.value) or (_strs(n.value) or [None])[0]
        info[rev] = (down, f, tree)
    done, order = set(), []
    while len(order) < len(info):
        ready = [r for r, (d, _, _) in info.items() if r not in done and (d is None or d in done or d not in info)]
        if not ready:
            raise ValueError("migration chain has a cycle")
        for r in ready:
            done.add(r)
            order.append(info[r])
    return [(f, tree) for _, f, tree in order]

def code_tables(files):
    """Replays the migrations. Returns ({table: {field: flags}}, [notes])."""
    tables, notes = {}, []
    def apply(table, call, name):
        t = tables.setdefault(table, {}) if table and name in ("add_column", "drop_column", "alter_column") else None
        a = call.args
        if name == "create_table" and table:
            tables[table] = t = {}
            for c in a[1:]:
                if not isinstance(c, ast.Call):
                    continue
                k = _fn(c)
                if k == "Column":
                    col, flags = _column(c)
                    t[col] = flags
                elif k == "PrimaryKeyConstraint":
                    for col in map(_s, c.args):
                        t.setdefault(col, set()).add("pk"); t[col].discard("nullable")
                elif k == "UniqueConstraint" and len(c.args) == 1:
                    t.setdefault(_s(c.args[0]), set()).add("unique")
                elif k == "ForeignKeyConstraint":
                    for col in _strs(c.args[0]):
                        t.setdefault(col, set()).add("fk")
        elif name == "drop_table":
            tables.pop(table, None)
        elif name == "rename_table" and len(a) > 1:
            tables[_s(a[1])] = tables.pop(table, {})
        elif name == "add_column" and t is not None:
            c = a[1] if len(a) > 1 else None
            if isinstance(c, ast.Call):
                col, flags = _column(c)
                t[col] = flags
        elif name == "drop_column" and t is not None and len(a) > 1:
            t.pop(_s(a[1]), None)
        elif name == "alter_column" and t is not None and len(a) > 1:
            col = _s(a[1]); flags = t.setdefault(col, set())
            n = _kw(call, "nullable")
            if n is True: flags.add("nullable")
            if n is False: flags.discard("nullable")
            new = _kw(call, "new_column_name")
            if new: t[new] = t.pop(col)
        elif name == "create_index" and len(a) > 2 and _kw(call, "unique", False):
            cols = _strs(a[2])
            if len(cols) == 1:
                tables.setdefault(_s(a[1]), {}).setdefault(cols[0], set()).add("unique")
        elif name == "create_unique_constraint" and len(a) > 2:
            cols = _strs(a[2])
            if len(cols) == 1:
                tables.setdefault(_s(a[1]), {}).setdefault(cols[0], set()).add("unique")
        elif name == "create_foreign_key" and len(a) > 3:
            for col in _strs(a[3]):
                tables.setdefault(_s(a[1]), {}).setdefault(col, set()).add("fk")
    for f, tree in _ordered(files):
        up = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "upgrade"), None)
        if up is None:
            continue
        def walk(stmts, batch=None):
            for st in stmts:
                if isinstance(st, ast.With):
                    item = st.items[0].context_expr
                    if isinstance(item, ast.Call) and _fn(item) == "batch_alter_table":
                        walk(st.body, _s(item.args[0])); continue
                    walk(st.body, batch); continue
                for call in (n for n in ast.walk(st) if isinstance(n, ast.Call)):
                    name = _fn(call)
                    if name == "execute":
                        notes.append(f"{Path(f).name}: raw SQL (op.execute) not read")
                    elif batch and isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) \
                            and call.func.value.id != "op":
                        call.args.insert(0, ast.Constant(batch)); apply(batch, call, name); call.args.pop(0)
                    elif isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) \
                            and call.func.value.id == "op":
                        apply(_s(call.args[0]) if call.args else None, call, name)
        walk(up.body)
    return tables, notes

# ---- compare -------------------------------------------------------------

def compare(board, code):
    """Lists of strings: differences on tables both sides have, then tables on one side only."""
    diffs, only_board, only_code = [], sorted(set(board) - set(code)), sorted(set(code) - set(board))
    for t in sorted(set(board) & set(code)):
        b, c = board[t], code[t]
        for f in sorted(set(b) - set(c)):
            diffs.append(f"{t}.{f}: on the board, not in the code")
        for f in sorted(set(c) - set(b)):
            diffs.append(f"{t}.{f}: in the code, not on the board")
        for f in sorted(set(b) & set(c)):
            for flag in ("pk", "fk", "nullable", "unique"):
                if (flag in b[f]) != (flag in c[f]):
                    side = "board" if flag in b[f] else "code"
                    diffs.append(f"{t}.{f}: {flag} on the {side} only")
    return diffs, only_board, only_code

def main(args):
    *boards, mig = args
    board, dups = board_from_files(boards)
    code, notes = code_tables(sorted(Path(mig).rglob("*.py")))
    diffs, ob, oc = compare(board, code)
    print(f"Board: {len(board)} tables. Code: {len(code)} tables.\n")
    print("## Differences on tables both sides have\n")
    print("\n".join(f"- {d}" for d in diffs) or "- none")
    print("\n## Tables on the board only (not built yet, or renamed)\n")
    print("\n".join(f"- {t}" for t in ob) or "- none")
    print("\n## Tables in the code only\n")
    print("\n".join(f"- {t}" for t in oc) or "- none")
    if dups:
        print("\n## Fields written twice on the board\n")
        print("\n".join(f"- {d}" for d in dups))
    if notes:
        print("\n## Not read\n")
        print("\n".join(f"- {n}" for n in notes))

def check():
    import tempfile
    board, dups = board_tables([
        "shelves\n- id: PK\n- name unique\n- note nullable (null: none)\n- owner_id (#members)\n    wrapped",
        "books\n- id: PK uuid\n- shelf_id # nullable\n(null: not shelved)\n- title\n- status: smallint\n    0 new\n    1 read\n- isbn",
        "books.status\n- 0 new",
        "a title\nnot a table",
        "pens\n- id: PK\n- ink\n- ink nullable",
    ])
    assert dups == ["pens.ink"], dups
    del board["pens"]
    assert set(board) == {"shelves", "books"}, board
    assert board["shelves"] == {"id": {"pk"}, "name": {"unique"}, "note": {"nullable"}, "owner_id": {"fk"}}, board["shelves"]
    assert board["books"]["shelf_id"] == {"fk", "nullable"} and board["books"]["id"] == {"pk"}
    m1 = '''
revision = "a1"
down_revision = None
import sqlalchemy as sa
from alembic import op
def upgrade():
    op.create_table("shelves",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("note", sa.String(), nullable=True),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["owner_id"], ["members.id"]))
    op.create_index(op.f("ix_shelves_name"), "shelves", ["name"], unique=True)
    op.create_table("books",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("shelf", sa.Integer(), sa.ForeignKey("shelves.id")),
        sa.Column("title", sa.String(), nullable=False))
    op.create_table("logs", sa.Column("id", sa.Integer(), primary_key=True))
def downgrade():
    op.drop_table("books")
'''
    m2 = '''
revision: str = "b2"
down_revision: str | None = "a1"
from alembic import op
import sqlalchemy as sa
def upgrade() -> None:
    with op.batch_alter_table("books") as b:
        b.add_column(sa.Column("status", sa.SmallInteger(), nullable=False))
    op.alter_column("books", "shelf", new_column_name="shelf_id")
    op.drop_table("logs")
    op.execute("UPDATE books SET status = 0")
'''
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "2_b.py").write_text(m2)   # file order is the reverse of the chain
        (Path(d) / "1_a.py").write_text(m1)
        code, notes = code_tables(sorted(Path(d).glob("*.py")))
    assert set(code) == {"shelves", "books"}, code
    assert code["shelves"] == {"id": {"pk"}, "name": {"unique"}, "note": {"nullable"}, "owner_id": {"fk"}}, code["shelves"]
    assert code["books"] == {"id": {"pk"}, "shelf_id": {"fk", "nullable"}, "title": set(), "status": set()}, code["books"]
    assert notes == ["2_b.py: raw SQL (op.execute) not read"]
    diffs, ob, oc = compare(board, code)
    assert diffs == ["books.isbn: on the board, not in the code"], diffs
    assert ob == [] and oc == []
    code["books"]["title"].add("nullable"); code["members"] = {}
    diffs, ob, oc = compare(board, code)
    assert "books.title: nullable on the code only" in diffs and oc == ["members"]
    print("ok")

if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif len(sys.argv) < 3:
        sys.exit(__doc__)
    else:
        main(sys.argv[1:])
