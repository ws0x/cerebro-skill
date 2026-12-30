# Audit

**Answers:** which design choices will hurt later, and what comes first?

Reports only. It changes nothing and it is not a code review.

Read [debt.md](../reference/debt.md), and the part of [systems.md](../reference/systems.md) for what this project does, such as payments or approvals. Keep the steps apart: whoever finds a problem is a poor judge of it.

1. **Facts.** `findings.py` for what was decided before, `facts.py` for the code, then decision records, schema, outside calls, error logs. List the project's promises: rules, targets, guarantees, words on the screen. No opinions yet.
2. **Find.** One group of debt.md at a time, `running` too. Note kind, parts and `file:line`. Don't re-read the old findings while you look, or you will only find those again.
3. **Try to kill each one.** Start again from the claim alone:
   - *Real?* Open the lines. Do they say that? If not, delete it.
   - *Decided already?* A record, comment or the user accepts it: delete it.
   - *Does "not when" fit?* Delete it.
   - *Alive?* Nobody changes it and it is off the main path: `main_path` is false.
   - *Can't tell?* It goes in `unknown` with what is missing. Not a finding, and not "fine".
4. **Fix.** The smallest step that removes it, what it costs, and whether it can be undone.
5. **Save:** `python -I "SKILL/scripts/findings.py" add audit.json`. Its first lines show the format. Accepted findings stay accepted. Later: `accept ID "why"` after the user said so, `fixed ID "src/a.ts:40 checks it now"` when you saw the line.

**Draw** one diagram, up to 8 findings. Only one or two? Tell them in the reply and offer the drawing.
- First a map: the 4 to 7 parts the findings touch, in the order work passes through them, with the finding's number on the weak ones. Without it this is only a list.
- A row per level, "fix now" first. The two lower levels, fix while you are there and just note, are both grey. Each card: what happens to the user or the team, and the first step.
- A green row for what is solid. People need to know what to leave alone.
- A table with finding, evidence and the best argument against it.

Colours mean the level here: use `d.key(y, judge=True)`.

In the report, say which finding deserves a `design` and which is just a fix.

Nothing serious? Say so, and don't draw. **Never promise it is complete.** A second audit finds a slightly different list, so don't run it in a loop until it is empty.

**Security gaps** follow the rule in [security](security.md): general words in the drawing and in audit.json, details in the reply. As evidence name the folder, not the line.
