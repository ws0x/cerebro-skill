# Changelog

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
