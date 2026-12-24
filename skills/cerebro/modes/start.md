# Start

**Answers:** I am new here. What do I read first, how do I run it, and what do I leave alone?

For a new developer, someone who takes over a project, or an owner who got one back. Drawn after `architecture` when both are wanted: that shows the parts, this shows the way in.

**Start with**

```bash
python -I "SKILL/scripts/leads.py"
```

It lists the commands, ways in, settings, tables, jobs and outside addresses, each with its line.

**Look at:** rules files and README, the commands in the package file or Makefile, CI (it shows what really has to work), the example settings file, the entry points, what changed most in the last months.

**Draw**
- "Run it": the commands in order, from a fresh copy to a page or a passing test. Only commands that exist in a file. Say what each one needs first, such as a database or a key somebody has to give you. Run them only after the user's yes. Then say so with the day. If not, say "not tried". An `npm run`, `make`, `just` or `task` command that no file defines stops the save. Check every other command yourself. A red card may name one that is missing, such as an old line in the README.
- "Read in this order": 5 to 9 numbered stops, each a file with its line, what you learn there, and why it comes now. Follow one real request from start to end: that is easier to remember than a list of folders.
- "Leave alone at first", in red: code where a small change hurts far away, with the reason from the code, such as payments, migrations or a file 40 others use.
- Two rows for the stops when there are more than 5, so file names stay whole.
- One first change that is safe and useful, dashed: small, covered by a test, easy to undo.
- A table: word, what it means here, where it is in the code. 4 to 8 names a newcomer will get wrong.

**Taking over a project?** Add a table of accounts: hosting, domain, database, mail, payments, stores, monitoring. For each: what the code shows, who has access, when it runs out. Mostly you can't see that. Write "unknown, ask", and list the questions in the report. This table is the reason to draw it.

**Easy to get wrong:** a README that was true two years ago, a command that works only on its author's computer, reading order by folder name, a "quick first fix" in the most dangerous file.
