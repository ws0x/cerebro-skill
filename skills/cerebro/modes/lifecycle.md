# Lifecycle

**Answers:** what happens from the tap or click to the answer, and what does the user see when it fails?

**Pick the journey** the project exists for: the order, the quote, the sync, the message. If the user named one, take that. One journey per diagram, two only when they share most steps.

**Look at:** the component that starts it, the route or handler, every check in its real order, the database or service call, and each error path. Read the code top to bottom and copy the order of the checks: it is often not the order you expect. Error logs show which failures really happen.

**Draw**
- A row per place: browser or app, on the way, server, result. Number every step.
- Checks as yellow gates in a row, with a red card under each: the code or status, and the words the user sees. `d.gates` draws this.
- Login and permission checks as their own gates. None, and anyone may use it: a grey card. None where there should be one: one journey shows which address it is, so leave the gap out of the drawing and start your reply with it.
- What breaks on its own: lost network, timeout, outside service down. Put it under the step where it happens, or in a last row "When something breaks". Say whether the user's work is saved, retried or lost.

**No click?** A timer, a queue or a message can start it too. Then use a row per phase, begin with what sets it off and how often, and leave out the login gate.

**Easy to get wrong:** retries that don't exist, a success message shown before the work is done, a check in the browser that the server doesn't repeat.

**If asked for the hard part,** pick the feature that makes this project special or risky: offline sync, an AI step, permissions, payments. Draw how it works the same way, and add what would go wrong without each guard.

**If asked about the states of one thing,** such as an order or a ticket, draw those instead: a card per state, arrows that name who or what moves it, the final states at the end, `d.loop` for one that repeats, and in red the states it can get stuck in. Take the moves from the code that writes the status, not from the list of names.
