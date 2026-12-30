# Changelog

## Unreleased

**Archived projects stay taken**
- The Cerebro app puts an archived project in `_Archive/Projects`, where `/cerebro` did not look. A new project could get its code, and an old link then opened the wrong diagram. Now the code and the diagram numbers stay taken

**New mode `next`**, 19 in all
- *What should I do now?* gets at most three answers, from all your projects together: what to do, why now, who has to do it and the first step
- A script puts saved findings, decisions and tickets in one order: what is being lost, what is broken, the rest of "fix now", what waits for you, then plans. Each candidate is checked again on the day before it is named
- The same cause in several projects, such as one unpaid bill, is shown as one thing
- It counts work that only this computer has: changed files and commits that no server holds
- "Not now" hides one until a day you name. A finished project is left out, and a paused one only shows what is being lost

**Problems are remembered**
- A red card in a drawing is now either a saved finding or a normal way to fail. Until you say which, the drawing isn't saved. Before, most problems were drawn once and forgotten
- Seven new kinds of findings about how a project lives today: not in Git, only one copy, broken now, nobody is told, one keyholder, runs out, known hole. What exists only once is always "fix now"
- A finding remembers the drawing it was noticed in
- Not asked for in `design`, `blueprint`, `audit`, `tests`, `start`, `change`, `impact` and `incident`, where red has its own meaning. Older drawings are asked at their next update

**"Look again" names the cards**
- A drawing is marked when a line behind one of its cards changed, or the line right beside it, and those cards are named. Before, any change in the same file marked the whole drawing
- Changes elsewhere in those files are still mentioned, without the mark. So a new part far from every cited line no longer raises the mark by itself
- A card that names a file without a line is still marked with every change in that file

## 1.4.0 (25 December 2026)

One new mode, 18 in all, and ten bugs from one more full look. Each has a test.

**New mode `tickets`**
- It turns findings, decisions, task lists and cards into small tickets in Linear, or as text for another tool. You see one table, and nothing is created before your yes
- A script refuses vague titles, checks that can't fail, more than one pull request in a ticket, code that changed since the finding, too many urgent ones, private data, and what looks like a ticket you have
- If it stops halfway, nothing is made twice: every ticket carries a mark
- `sync` compares tickets with commits and proof. A merge is not taken for a fix, and tickets move only when you say so

**Nothing gets lost**
- `project.py back` with the drawing open in another program lost the earlier version. Now it stops, and nothing changes
- `project.py rename` with one file open renamed only half of them. Now it is all or nothing, also when a drawing is damaged
- A damaged file with fingerprints no longer crashes the scripts or gets written over

**Proof**
- Line 0 is no proof, and neither is a day that doesn't exist or is still to come
- When the choice or the checks of a decision change, "built" no longer stays. The build must be checked again
- A decision takes the next free number, and no other diagram can take it before its drawing is there
- `npm start`, `npm test` and `npm run-script x` need a script in the project, as `npm run x` already did

**Private things**
- Keys of Linear, Notion, Figma, Shopify, Docker, PyPI, Google, Sentry and Resend are caught
- Links you add by hand are checked too

## 1.3.0 (25 December 2026)

Thirty improvements after a full look at every mode and script. Five new modes, 17 in all.

**Five new modes**
- `impact`: what breaks if you change or remove this, and in which order is it safe? A file that imports the thing and that nobody names stops the save. Files that name a table are listed
- `start`: for a new developer, or someone who takes a project over. An `npm run`, `make`, `just` or `task` command that no file defines stops the save
- `product`: what people can do today, and what is only half there. It names the pages and commands you left out
- `tests`: which promises the tests protect. Green needs a line inside a test that is switched on, and a CI file
- `incident`: what went wrong, why nothing stopped it, and what will next time

**Proof follows the code**
- Every cited line has a fingerprint. When code moves, `proof.py --move` corrects the numbers. When a line says something else, its card must be read again
- `right`, findings and decisions use the same check. A finding is marked when its lines change, and it is fixed only with a line, a commit or a day
- Empty lines, lines past the end, a wrong spelling of the path and key files are no proof
- Bars in a timeline need a proof too

**It reads more**
- Imports in Go, C#, Rust, Dart, Ruby, Swift, C and C++, and more kinds of short paths. It says when it can't be sure, and names packages that no file uses
- `facts.py --who PATH`: who uses a file, directly and through others, and which tests reach it
- `leads.py`: ways in, commands, jobs, tables, settings and outside addresses, each with its line
- Guidance by kind of project: apps, libraries, devices, extensions, no-code, games, models, several repositories. Also cost, "where does this number come from" and "delete everything about one person"
- Six more common systems: AI steps and agents, moving from old to new, imports, bookings, many customers in one system, files
- `scenarios.md`: 50 requests and the mode that fits, with the close calls

**Drawing**
- Arrows find their way around cards and back to the same card. Labels of arrows and long names fit
- Text in any script fits its card, and Arabic and Hebrew sit on the right
- The checker finds arrows that end in the air, text half over a card and zones over each other

**Nothing gets lost**
- Two sessions can save at the same time
- A used number isn't taken by a different kind of diagram, unless you say `--replace`. `project.py back 05` brings the last version back
- Links, line widths, turns, opacity, arrowheads, fill patterns, fonts and the way of an arrow are kept when you change them by hand
- One damaged file no longer stops everything. `project.py relink ABC` joins a project whose address changed
- More kinds of keys are caught, also in what you typed by hand before sharing. Names that only look like keys pass

**Quicker and tougher**
- Projects with thousands of Python or C files are read in seconds instead of minutes, and long lines or thousands of blank lines no longer hold it up
- A drawing script can't reach files, settings or other programs, and an endless one is stopped
- A drawing that is open in another program is left as it was, with a message

**If you already use Cerebro**
- Diagrams made with 1.1.0 or 1.2.0 keep working. Their lines get fingerprints at the next save. A computer that still has one of those versions can use the same diagrams folder
- A text such as an address that you once allowed on a picture is asked about once more. Your answer is kept: `share.py --allow "exact text"`

**Known limit:** when two arrows join the same two cards and you delete one by hand, it can come back if the number of arrows between them changes.

## 1.2.0 (25 December 2026)

A stricter `blueprint`, after testing it with plans that should have failed and with a new made-up owner.

**Before you agree**
- Shorter questions: each asks one thing. It plays your idea back in a few lines before it draws
- Three more questions: why isn't what exists enough, who looks after it and what does it cost, and after which step do real people use it?
- **Nothing you said gets lost.** Answers that no card names are listed, and no task list is written until each one is in the plan or left out with a reason

**The plan is checked harder**
- **The story doesn't end when everything went well.** Each record says what makes it, and how a mistake is corrected or the thing called off. When no feature does that, it becomes a task
- **The order must work.** A step can't use something that only a later step makes, and a promise is proved before real people rely on it
- **Better checks.** A check that only repeats the feature, is only an opinion, or that only the builder can see, is refused. So is a success nobody can count
- "Call it voice group everywhere, not voice" is followed up in every drawing, and a card that misses one of its features is named

**When the plan changes**
- **A yes counts for the plan it was given to.** After a change, a newer answer must say yes. "No changes, go ahead" now counts as a yes, and "Show me again first" doesn't
- `blueprint.py tasks NEW.md OLD.md`: a finished task stays ticked only while its screens, records and the way it is built stay the same. The others say "done before" and why, and built work that was dropped becomes a task to take out

**Also better**
- The task list starts with how it is today and with the assumptions, tests that lost data can be brought back, and says how to use it
- The school example has what it lacked: what happens when the day changes, and who looks after the tool

**If you already have a plan from 1.1.0:** it needs the new answers before it becomes a task list. The script names them. The task list also needs at least one drawing now.

`blueprint` has still been tried only with made-up owners, not yet with a real one. Tell us what goes wrong.

## 1.1.0 (24 December 2026)

Start from an idea, before there is any code.

**New mode: `blueprint`**
- At most 7 questions in one message, then one plan, shown from up to six sides: scope, journeys, screens, data, architecture and roadmap
- After your yes, a numbered task list for whoever builds it. Every task has a check
- Solid is what you said, dashed is a suggestion. A solid card names the answer it comes from, and `proof.py` prints that answer beside it

**The plan is checked**
- It refuses checks that say nothing, steps that are layers, users called "everyone", and more than 8 features at first. Work done by hand, trial steps and fixed facts are fine
- It counts as agreed only with the number of the answer that says yes
- When you change your mind, it names every place that still shows the old name or a dropped part: cards, tables, the decision and the plan itself. No task list is written until they match
- Scope and roadmap must each show the whole first version
- The task list holds the people, screens, data and outside services, tests each risk at the right moment, and has a task for deleting data that is kept for a limited time

**Also better**
- A plan drawn before there was code is marked for a second look once code is added
- `rename` says which pictures still show the old name
- Arrows from and to planned parts can be dashed in lanes and rows
- Fixed: a card with a long tag was taken for a solid one, and the proof of its arrows was not checked
- A new README: a full example, a path from idea to a well-built project, and how to install, update and remove it in Claude Code, Codex and Antigravity

`blueprint` has been tried with made-up owners, not yet with a real one. Tell us what goes wrong.

## 1.0.0 (24 December 2026)

The first release.

**Trust**
- Every card and arrow needs proof: a file and line that exist, or a check with its day
- Before drawing, it compares your copy with the server, and warns when it is behind or was replaced
- Phone numbers, licence keys, long tokens and names from the Git history are kept out of drawings
- Diagrams are marked for a second look when files behind them change, appear or disappear. Comments and blank lines don't count

**Every day**
- Each drawing keeps its script, so an update changes only what is no longer true
- What you changed by hand is carried into the next version
- A picture of each diagram, and one web page per project for people without Excalidraw
- Cards open their exact lines on GitHub

**Deeper**
- Guides for payments, approvals, sync, search, queues, messages between systems, and sign-in
- Decisions are saved, can be resumed, and are checked against the build
- `structure` can show a better structure and safe steps to it, and list every file that breaks a rule
- A diagram can go on a pull request, after your yes
- Code facts for PHP, Kotlin and Java, next to JavaScript, TypeScript and Python
