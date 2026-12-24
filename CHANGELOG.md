# Changelog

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
