# Backlog after 1.1: 30 items in 10 batches

From an audit on 24 December 2026 by four reviewers with different jobs: a bug hunter, a scenario analyst with 40 real requests, a drawing critic who used every helper, and a first-time user who followed the skill on a small shop with traps in it.

Of the 40 requests, 10 were answered well, 20 weakly and 10 not at all. **A batch counts as done only when its own tests pass and the gatekeeper, a reviewer who did not write it, says GO.**

| # | Item | Why: what was seen | Done when |
|---|---|---|---|
| | **1. Still true?** | | |
| 1 | An old picture can't be saved as new | Code changed, the same script and proof were saved again, and the picture was called current | The save is refused and names each card whose cited lines changed |
| 2 | `project.py right NN` | A diagram that is still right stays on LOOK AGAIN for ever | It can be confirmed, only when the lines it cites are still the same |
| 3 | Proof that proves nothing | An empty line, a key file and a line past the end were accepted | All three are refused, more kinds of key files are never opened, a claim proved only by a README is named |
| | **2. Known before saving** | | |
| 4 | `proof.py` reads the drawing too | Missing arrow proof showed up only at the save | It prints each card's words above its code, and what lacks proof |
| 5 | Typing mistakes are caught | Any word was accepted as a mode, and proof for nothing was only a note after saving | Both are refused, with the right names |
| 6 | Findings need real evidence | `worker/nothing.py:999` was saved as "fix now", and "trust me" closed a finding | Evidence is checked like proof, lost data counts for the level, and findings whose code moved are named |
| | **3. Arrows that don't lie** | | |
| 7 | `route` and `loop`, and a `link` that bends | An arrow between two cards that share no side floated in the air | It touches both cards, always |
| 8 | Lanes that go back | "No, send it back" ran through its own card, and "yes" and "no" were printed over each other | Back, skip and two answers from one card draw cleanly |
| 9 | A stricter layout check | Floating arrows, overlapping zones and cards off the page all passed | Each is a problem, and steps without an arrow are named |
| | **4. Every language, every number** | | |
| 10 | Text in any script | Japanese ran out of its card, Arabic hugged the wrong side, long file names didn't break | All fit, and Arabic and Hebrew sit on the right |
| 11 | `bars` | `performance` asks for a timeline, and the kit had none | One call draws it to scale, waiting apart from working, and each bar needs proof |
| 12 | Helpers that help | `gates` drew no arrows between steps, `turn` could not be dashed, errors said `KeyError` | Both work, a table with a missing cell is refused, and errors say what to do |
| | **5. What breaks if I change this?** | | |
| 13 | `facts.py --who` | Nothing listed who uses one file, directly and through others | It does, with the tests that cover it, and says what it can't see |
| 14 | New mode `impact` | 4 of the 40 requests had no home | A direct user of the part that the proof leaves out stops the save |
| 15 | More languages | Projects in Go, C#, Rust, Dart or Ruby stopped the script | Their links are counted. Packages nobody imports are named |
| | **6. Meet a project** | | |
| 16 | `leads.py` | Ways in, addresses, settings, tables and jobs were searched by hand every time | One read-only list, by kind, with file and line |
| 17 | New mode `start` | "First day. Where do I begin?" had no home | Reading order, commands that exist, one safe first change |
| 18 | New mode `product` | "List what this can do" had no home, though `blueprint` sends people there | A card per thing people can do, and what is switched off or half built |
| | **7. When it went wrong, and before it does** | | |
| 19 | New mode `incident` | "Checkout was down on Friday" had no home | Times in order, the guards that failed, and actions with a check |
| 20 | New mode `tests` | "What do the tests protect?" had no home | A promise is green only with a line in a test that is not skipped |
| 21 | Six more common systems | AI steps, moving to a new system, imports, bookings, many customers in one system, files | Each has promise, smallest version, rules and what breaks |
| | **8. Fits the case** | | |
| 22 | Modes know the kind of project | 20 of the 40 requests got general advice: apps, libraries, devices, extensions, no-code, games, models | Each kind has its line in the mode that needs it, also cost and "where does this number come from" |
| 23 | Rules that contradict each other | One mode asked to draw a missing login check, another forbade it | One rule each, for gaps, for "not found", for red, and for reading a pull request |
| 24 | A map from request to mode | A weak match picked the wrong mode | Requests with near misses, tested on a fresh Claude |
| | **9. Holds up** | | |
| 25 | What the bug hunter reproduced, part 1 | See the changelog | Each has a test that failed before |
| 26 | What the bug hunter reproduced, part 2 | See the changelog | Each has a test that failed before |
| 27 | Two sessions, and a way back | Two saves at once could lose a note, and an old version had to be moved by hand | Saves wait for each other, and `project.py back NN` restores the last version |
| | **10. One package** | | |
| 28 | `SKILL.md` stays short | It was at its limit of 1,700 words with 12 modes | Every mode is in it, and it is not longer |
| 29 | The names agree everywhere, and tests are quicker | The list of modes lives in five places | A test compares them. The slowest test file runs its cases side by side |
| 30 | README, map and changelog | They describe 12 modes | They describe what is there, and the map is drawn by Cerebro |

## Looked at and left out

| Idea | Why not |
|---|---|
| Modes for cost, migration, privacy, AI flow, integrations, comparing | Each fits inside a mode that exists. The house rule: a new mode needs a question that no other answers |
| Darker text and arrows for contrast | It would change the agreed look. Measured: card text 3.7 to 4.5 to 1, arrows on white 2.2 to 2.8 to 1. A decision for the owner |
| A second line colour for yellow | Same reason. Dashed orange and dashed yellow look alike today |
| Drawing whole pages from right to left | Text and icons are mirrored per card. Mirroring the flow also mirrors ticks and arrows in icons |
| Bundling the table font | It needs a download and a licence check |
| A code for each package of a monorepo | One project keeps one code. Name a folder to look at one part |
| Two arrows between the same two cards, one deleted by hand | When the drawing is redone with only one of them, or with a third, the deleted one can come back. It shows, and nothing else is lost |
| No question when a card is gone from both sides | Deleted by hand and from the script too: Cerebro still asks. Needless, but safe |
| Naming Git submodules | Rare, and each one can have a code of its own |
| Passwords without a digit | They can't be told from ordinary words |
