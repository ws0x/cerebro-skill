# Weak points: the closed list

A finding is **a design choice that makes later change harder or riskier, and nobody wrote the cost down**, or a fact from the group `running`: something about how the project lives today that can hurt people. A missing feature is a wish and one wrong result is a bug: neither belongs here.

Every kind has a "not when". If it fits, there is no finding.

### boundaries

| Kind | You see | Not when |
|---|---|---|
| `wrong-cuts` | Parts split by technical layer, so one user action crosses all of them | The layers really scale or are trusted differently |
| `does-too-much` | One part guards several unrelated promises, or needs "and" to describe it | Splitting it would split one transaction |
| `rule-in-two-places` | The same business rule written in two parts | The two only look alike and would change for different reasons |
| `pass-through` | A part that only forwards, with the same interface as the next one | It is a trust border, or it picks between several targets |
| `leaky-core` | Business rules that need the database, web framework or a vendor's types to run | A small app where the framework is the design, and it says so |

### ownership

| Kind | You see | Not when |
|---|---|---|
| `two-writers` | Two parts write the same record and nobody decides the order | They write different fields, and that is written down |
| `shared-table` | Two parts both treat one table as their own | One only reads, through a declared path |
| `double-write` | One action writes to two stores in a row, with no recovery if the second fails | The second is a cache with a known age limit |
| `copy-without-source` | A copy, index or report with no named source or no way to rebuild it | It fills itself on demand and the slow start is accepted |
| `lost-update` | Two people can edit the same thing, the last save wins, nobody is told | Only one person can ever edit it |

### coupling

| Kind | You see | Not when |
|---|---|---|
| `circle` | Parts that import or call each other in a loop | Inside one small part with one owner |
| `hub` | One part nearly everything depends on, and it changes often | It is a stable helper, a UI kit or a gateway made for that |
| `shared-secret-knowledge` | A format, key or limit that two parts must know, with no single definition | An outside contract you don't control |
| `one-in-name-only` | Services or packages that must always be released together | That is on purpose and written down |
| `special-in-shared` | A shared part that names one specific customer, screen or caller | Nothing else uses it anyway |

### contracts

| Kind | You see | Not when |
|---|---|---|
| `no-deadline` | A network call without a time limit | The platform sets one, and you checked it |
| `no-retry-owner` | Nobody retries, or two layers both do | Repeating is unsafe, and it says so |
| `endless-queue` | Work can pile up without a limit | The producer is limited |
| `endless-list` | An endpoint or query that returns everything | The number is small by nature |
| `unsafe-repeat` | A repeated request or webhook does the work twice | Doing it twice changes nothing |
| `breaking-change` | A field or message changes while old apps still use it | Both sides always ship together |

### failure

| Kind | You see | Not when |
|---|---|---|
| `silent-loss` | Something fails, the user's work is gone, and no one is told | The loss is accepted in writing |
| `said-done-too-early` | "Saved" or "sent" is shown before it is safe | The gap is stated to the user |
| `one-takes-all` | A slow or dead outside service stops unrelated features | They truly can't work without it |
| `never-restored` | Backups that nobody has restored | The data can be rebuilt, and that runs often |
| `never-cleaned` | Logs, files or rows that only grow | A clean-up job runs, and you saw it run |
| `single-guard` | A limit or permission checked only in the browser or app | It is a convenience, and the server checks too |

### excess

| Kind | You see | Not when |
|---|---|---|
| `more-than-needed` | Queues, services, caches or shards that the real numbers don't ask for | The need is dated and agreed |
| `unused-option` | Settings, plug-in points or layers with one user or none | It makes something testable |
| `pattern-for-show` | A known pattern with no number, promise or failure behind it | It is the framework's normal way |

### outdated

| Kind | You see | Not when |
|---|---|---|
| `old-reason` | A choice that was right once, and its reason is gone | The reason still holds |
| `half-moved` | The old way still runs beside the new one | The move has an end date |
| `stale-doc` | The doc or decision record describes something else, and **the code is right** | The code is wrong: then it is another kind |
| `dead-part` | Nothing calls it | A person, a schedule or an emergency does |

### running

Mostly you see these outside the code, so the evidence is what you checked and the day: "git status on this computer shows 72 changed files, 24 Dec 2026".

| Kind | You see | Not when |
|---|---|---|
| `no-history` | The project isn't in Git, or a lot of work is on one computer only | An experiment the user would throw away |
| `one-copy` | Data or files with no second copy anywhere you could look | It can be made again, or the user showed you the copy |
| `broken-now` | Something people rely on doesn't work today, and you saw it fail | It is switched off on purpose, and says so |
| `nobody-told` | It can stop, and no person would hear of it | Someone uses it so often that they notice at once |
| `one-keyholder` | One person or account alone can sign in, pay or restore | A second way in is written down and was tried |
| `runs-out` | A domain, certificate, trial or paused service with an end, and nobody watches the day | It renews itself, and you saw that it did |
| `known-hole` | A version in use has a published security warning | That part never runs where others can reach it |

`no-history` and `one-copy` are always "fix now". For `known-hole` name the package, not how to abuse it.

## The level

Two facts decide it, and `findings.py` looks it up:

| | On the main path, or in something about to change | Elsewhere |
|---|---|---|
| **Breaks a named promise**, or loses data for good | fix now | plan it |
| **Costs effort**, breaks nothing yet | fix while you are there | just note it |

A promise is a rule, target or guarantee you can point to: a decision record, a test, a contract, the words on the screen. Can't name one? Then `breaks` stays empty.

Data that is lost and can't be brought back is always "fix now": set `loses_data` to true, also off the main path.

## Not weak points

- Being simple: one server, one database, a direct call, a monolith. Silence about the limits is the problem, not simplicity.
- Code that looks the same but means different things.
- A trade-off the project names and accepts.
- Not doing what a famous company does.
- Prototypes, generated code, tests, and quiet corners nobody uses or changes.

## Never advise

- A full rewrite. Give the first small step.
- Restructuring code without tests, unless the first step adds them.
- A queue, a new service or a new layer as a routine fix. Say what it costs to run.
- Speeding something up without a measurement.
