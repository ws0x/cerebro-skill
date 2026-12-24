# Change

**Answers:** what does this pull request or branch change, and what does it touch?

**Look at:** `git diff --find-renames <base>...<branch>`, the pull request's text, and the callers of everything changed. Read the code: the description is a claim. Compare with the real target branch, fetched today.

A small change with no effect on structure, data or a journey needs a sentence, not a diagram.

**Pick the view by what changed:** tables → `data`, parts or services → `architecture`, order of steps or errors → `lifecycle`, folders → `structure`. Two kinds at most, in one drawing.

**Draw one picture that holds before and after**
- Tag cards with `k=`: `new`, `changed`, `removed`. Removed ones are dashed, with the proof `removed: path`. Colours keep their usual meaning.
- Only what changed and its direct neighbours, untagged. Nothing further away.
- For a changed table, request or message: a table with field, before, after.
- A yellow card for the order of release, when an old app or a second service still uses the old form.
- A red card for what could break, only with a line of code behind it.

It explains, it doesn't approve. Bugs are for a code review.

**Name** it after the change: `Change Guest Checkout`. It is a snapshot, so never refresh it. When the change is merged, offer to update the diagrams it made old.
