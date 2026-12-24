# Incident

**Answers:** what went wrong, why did nothing stop it, and what stops it next time?

For something that already happened. What could fail one day is `operations`. Still broken right now? Help to stop the harm first and draw later.

**Collect times first,** from: monitoring, error and access logs, deploys, commits, CI runs, messages the user gives you. Read-only. Write every time in one time zone and name it. A time from memory is `from you: 24 Dec`, and says "about".

**Five times matter,** and the gaps between them are the lesson:

1. The cause went in, often weeks earlier.
2. The first harm to a user.
3. The first sign somebody could have seen.
4. Somebody noticed.
5. It worked again.

**Draw**
- The times as numbered cards in a row, with the gap on each arrow. `d.bars` for a long one.
- The path of the failure through the parts, in red from the cause to what people saw. Each step needs its line of code or log.
- Every guard on that path, as a card: held (green), failed (red), or missing (red, dashed). A test, a type check, a review, an alert, a limit, a backup.
- The harm in numbers, if they can be shown: how many people, orders, minutes. Else "not known", and who could find out.
- 1 to 5 actions, dashed: what, which guard it repairs, and how you will check that it works. "Be more careful" is not an action.

**Test the cause before you draw it.** Does it explain every sign, also why it began at that minute and not earlier? Would removing it have prevented this? Something that merely happened just before, such as a deploy, is not the cause until a line of code or a log shows how. Otherwise it is dashed, `not confirmed:`.

**No names and no customer data.** Write roles: "a developer", "the owner". A person's mistake is where you begin to ask which guard was missing, not the answer.

It is a snapshot, so never refresh it. Offer to save the missing guards with `findings.py`.

**Easy to get wrong:** two clocks in two time zones, stopping at the first cause, a log that has no errors because logging was down too, a fix that was never tried on the case that failed.
