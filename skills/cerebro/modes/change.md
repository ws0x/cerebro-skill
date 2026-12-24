# Change

**Answers:** what does this pull request or branch change, and what does it touch?

**Look at:** `git diff --find-renames <base>...<branch>`, the pull request's text, and the callers of everything changed. Read the code: the description is a claim. Compare with the real target branch, fetched today.

**The branch is not the one the user has open?** Never switch theirs. Proof needs the new files on disk, so put them beside it, and run every Cerebro script from that folder:

```bash
git fetch origin pull/123/head
git worktree add --detach TEMP/pr FETCH_HEAD
```

When the diagram is saved, take it away again, from the project's own folder: `git worktree remove TEMP/pr`. This is the one thing you may add to the user's repository, and nothing of it stays.

A small change with no effect on structure, data or a journey needs a sentence, not a diagram.

**Was it designed?** Run `decisions.py`. If this change carries out a decision, open the code for each of its checks and save the answers: `decisions.py check NN result.json`. `done` needs the line that does it. Then draw a small table: decided, in the code, proof. Something `different` can be a better idea: say it, don't judge it.

**Pick the view by what changed:** tables → `data`, parts or services → `architecture`, order of steps or errors → `lifecycle`, folders → `structure`. Two kinds at most, in one drawing.

**Draw one picture that holds before and after**
- Tag cards with `k=`: `new`, `changed`, `removed`. Removed ones are dashed, with the proof `removed: path`. Colours keep their usual meaning.
- Only what changed and its direct neighbours, untagged. Nothing further away.
- For a changed table, request or message: a table with field, before, after.
- A yellow card for the order of release, when an old app or a second service still uses the old form.
- A red card for what could break, only with a line of code behind it.

It explains, it doesn't approve. Bugs are for a code review.

**Name** it after the change: `Change Guest Checkout`. It is a snapshot, so never refresh it. When the change is merged, offer to update the diagrams it made old.

**On the pull request itself:** only when the user asks. `python -I "SKILL/scripts/pr.py" 123 NN` shows the comment and who can see it. Show them that, and add `--post` after their yes. For a `security` drawing, advise against it.
