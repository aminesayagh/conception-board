# Good example (`proposed`: invented, not validated by the user)

Never reuse it in a real project. Role: Librarian. Goal given to the agent: "Answer the reader's request before the next visitor comes."

## The story

**Screen 1.** I see "Review the request to extend the loan." and two buttons. I understand that a reader wants to keep something longer. Two dates, good. I press *Approve request*. I expect it to be done, someone is waiting.

**Screen 2.** Not what I expected: the same card, with a word, "Approved". Does the reader know now? Nothing says it. I would call them, to be sure. That is the second time I do the same thing.

I reached my goal, I think.

## The points

| # | Screen | Element | Unclear | Kind |
| -- | -- | -- | -- | -- |
| 1 | 2 | `request-card.approved` | Doesn't say whether the reader is told | Missing context |
| 2 | 1 | `request-card` | The title of the book isn't there | Missing context |

**Understood differently:** UC-05 says the reader sees the decision. The avatar thought they had to call.

This is a simulation: it finds unclear screens, and doesn't replace a real user.

Which points should be fixed?

## Why it is good

* The avatar's character changes the reading: impatient, hates repeating.
* It only knows what is on the image.
* The points have a label, and no redesign is proposed.
