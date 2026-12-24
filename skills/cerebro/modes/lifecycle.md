# Lifecycle

**Answers:** what happens from the tap or click to the answer, and what does the user see when it fails?

**Pick the journey** the project exists for: the order, the quote, the sync, the message. If the user named one, take that. One journey per diagram, two only when they share most steps.

**Look at:** the component that starts it, the route or handler, every check in its real order, the database or service call, and each error path. Read the code top to bottom and copy the order of the checks: it is often not the order you expect. Error logs show which failures really happen.

**Draw**
- A row per place: browser or app, on the way, server, result. Number every step.
- Checks as yellow gates in a row, with a red card under each: the code or status, and the words the user sees.
- Login and permission checks as their own gates. If there are none, say so in a grey card.
- A last row, "When something breaks": lost network, timeout, outside service down. Say whether the user's work is saved, retried or lost.

**Easy to get wrong:** retries that don't exist, a success message shown before the work is done, a check in the browser that the server doesn't repeat.

**If asked for the hard part,** pick the feature that makes this project special or risky: offline sync, an AI step, permissions, payments. Draw how it works the same way, and add what would go wrong without each guard.

**If asked about the states of one thing,** such as an order or a ticket, draw those instead: a card per state, arrows that name who or what moves it, the final states at the end, and in red the states it can get stuck in. Take the moves from the code that writes the status, not from the list of names.
