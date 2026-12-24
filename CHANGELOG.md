# Changelog

## Not released yet

- New mode `blueprint`: a project before it has code, as one checked plan shown from up to six sides, with a task list for whoever builds it
- The plan and its pictures are compared both ways: old names, dropped features and pictures saved before the last change are named, and no task list is written until they match. Words from dropped or changed names are found on any card, in tables, in the decision and in the plan itself
- Scope and Roadmap each have to show the whole first version
- A plan is agreed only with the number of the answer that says yes
- A solid card in a blueprint names the answer it comes from, and `proof.py` prints that answer beside it
- The task list holds the people, screens, data, fixed facts and outside services, tests a risk after its step when the test needs that step, and has a task for deleting data that is kept for a limited time
- The plan refuses checks that say nothing, steps that are layers, users called "everyone" and more than 8 features at first. It accepts work done by hand, trial steps and fixed facts
- Fixed: a card with a long tag was taken for a solid one, and the proof of its arrows was not checked
- `rename` says which pictures still show the old name
- A plan drawn before there was code is marked for a second look once code is added
- How to use it in Codex and Antigravity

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
