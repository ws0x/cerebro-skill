# Blueprint

**Answers:** what are we going to build, for whom, in which order, and what could sink it?

For a project **before** it has code, or a big new part of one. One question about how to build something is `design`. Is most of it built already? Then draw what is there with the Understand modes first.

A blueprint is one plan shown from up to six sides. The plan is a file that a script checks, so the same feature has the same name everywhere and nothing is promised that no step builds.

## 1. Resume or begin

The project needs its 3-letter code first: `project.py new`, see [first-time](../reference/first-time.md). Then run `python -I "SKILL/scripts/blueprint.py"`. A saved plan is where you start: don't ask again what was answered.

Take in everything the user already gave: their message, notes, a brief, links, an older app. Never ask what is in there.

## 2. Ask once

At most 7 numbered questions in one message, each with your suggested answer, so "yes to all" works. **One question asks one thing, in a sentence or two.** What stands after "think of" is for you: put it in your suggested answer, and ask it only when a wrong guess would hurt. Leave out what they told you.

1. When did this last go wrong, and what did they do then? Think of: who was there, what they have tried, why it wasn't enough.
2. What are the 1 to 3 things it must do on the first day?
3. What is **not** in the first version? Suggest at least two things people will expect.
4. What must never happen? Think of: money, double bookings, who may see whose data, how long it is kept.
5. Who must take part but will find it hard? Think of: no smartphone, bad network, how many people and how often, two who don't agree.
6. What is fixed: date, money, who builds it? Think of: accounts they have, who fixes it a year from now.
7. What will they count in three months to know that it worked? Think of: the number today, which is often in their first message ("half the time").

Challenge the idea once, in a sentence, when something that exists would do the job or the first version is too big. Name the thing: "a shared form does this, except ...". Then go on with what they choose, and keep the reason in `instead`.

Read the answers against each other before you plan:

- **Two answers can't both be true,** such as "nobody sees addresses" and "show the house on a map". Name both in one sentence and suggest one way that keeps the promise. Never pick one silently.
- **They want everything at once.** Don't argue twice. Put it in order: at most 8 features first, the rest `later` because the first version must work first. Ask if the order is right.
- **"I don't know", or no answer to that point.** Use your suggestion, list it in `assumed` and `waiting`, and ask again in the report.

Ask a second time only when an answer changes the plan. Then ask 3 questions at most. Nobody there to answer? Use your suggestions, list them in `assumed`, and leave the plan `open`.

**Look for what nobody said.** Live one real day as each person, from the first morning to the last. Who puts in the first data? What if it is called off or changed after others have answered? Someone presses the wrong button, loses the link, leaves? How does each person get in the first time, and what keeps the others out? These become `made_by`, `changed_by`, a check or a promise, not more features.

**Play it back before you draw,** in at most 6 lines: the first version, what is left out, the hardest promise, what you assumed. Then go on. Wait for an answer only when a wrong guess would change the first version: six drawings of a misunderstanding help nobody.

## 3. Write the plan

As JSON in `TEMP`, for a change starting from the saved one; the top of `blueprint.py` shows its form. Save with `blueprint.py save FILE`. When it refuses, the plan has a hole: fix the plan, not the wording. Leave `decision` out until the Architecture diagram has its number and its decision is saved.

- **Answers** hold the user's own words, also from their first message. The script numbers them, and each solid card names one. Keep their numbers and limits: "three evenings only" is not "certain evenings". `never` is for what they never want. "Not now" is `later`.
- **Size** is how many, how often and when it is busy.
- **Fixed** is what they can't change: the date, the money, who builds it.
- **Features** say who does what, starting with a verb. The first version is the smallest one somebody would really use, 8 at most. Someone who can't do it alone goes in `helps`. What happens outside the software, such as paying cash, gets `by_hand`.
- **Checks** can fail, and say what a person does and sees. "Works well", "the patient can book" and "it is saved in the database" prove nothing. "Two people press Book for the same time, and one is told it's taken" does.
- **Steps** each end in something a person can use or see. The first goes through every layer, however thin. No step called "backend" or "database". A trial with a few real people may be a step of its own, without features and with a check. A feature's check must be possible in its own step. `live_from` is the step after which real people use it: every promise they rely on is proved by then.
- **Promises** come from question 4, and each names the step that must prove it and the features it is about (`for`).
- **Screens and records** say what they show, hold and who may see them, and what a screen says when it is empty or fails. Each record says what makes it and how a mistake is corrected or the thing called off. A sentence there, such as "every Tuesday is made by itself", becomes a task, because somebody has to build it. The builder reads only the task list, so what stands in a drawing alone is lost.
- **Instead and care** are one sentence each: why what exists isn't enough, and who looks after this at what cost each month.
- **Risks** are what would make the project pointless or impossible, not "delays". Each has the cheapest test, in the earliest step it threatens, before that step is built. When the test needs what the step builds, such as ten real loans, set its `when` to `after`.

## 4. Draw the sides it needs

Scope and Roadmap always, with that word in their purpose, the others only when their line is true. Six at most. For a small tool, put everything in one diagram. Give each its own number, one after the other.

| Diagram | Draw it when | What it shows |
|---|---|---|
| **Scope** | always | A zone for the people and what they want, one for the first version with a card per feature, one for later and never with the reason, one for what it rests on: outside services, assumptions, who looks after it. Chips: goal, success, deadline. The promises in a table, word for word |
| **Journeys** | people hand work to each other, or a step can go wrong | `d.lanes` with a lane per person and one for the system, for the main journey. What happens on a no, and when it fails. A second journey only if it shares few steps |
| **Screens** | it has a screen | A card per screen with what is on it and the one main action. Arrows are what the person presses. Also what an empty, loading and failed screen says, in a table |
| **Data** | it stores something | The records, arrows that mean "points to", who owns each. A table: who may see it, how long it is kept, what corrects it, what happens when it is deleted |
| **Architecture** | there is a real choice, or an outside service | Follow [design.md](design.md) from step 3 on and save it with the mode `design` and `decisions.py`. Its choice names what to build with and where it runs, in words a builder can search for. Save the decision before its picture, and put its number in the plan as `decision`. Only one sane way? Draw that way, and one line on why |
| **Roadmap** | always | A zone per step in order, with its features and "after it, you can ...". Risks in red in the step that tests them. A step without features gets its check on a card. A table: step, what proves it is done, size as small, medium or large. Weeks only when the user told you who builds it |

**Solid means the user said or agreed to it. Dashed means it is your suggestion.** Say so in the subtitle, together with "Nothing is built yet", and once a step is done with what is built. So a card's proof is:

- `- Book a visit => from you: 24 Dec, answer 2`, solid. `proof.py` prints that answer: does it really say this?
- `- Reminder the day before => planned: missed visits are the clinic's main cost`, dashed
- `- About 40 visits a day => assumed: two doctors, 20 each`, dashed

A risk in red may be solid before they agree: it is an argument, not a part. This goes before what design.md says.

The whole card must be theirs. When you add a detail of your own, draw it dashed or leave the detail out. Tables have no dashed lines, so end a row that is your suggestion with "(suggestion)".

Use the plan's exact names on the cards, and put a feature's id in the card's tag (`k="F1"`). When a card has more behind it in another diagram, end its text with that number, such as "See ABC-03". Colours keep their meaning from style.md, and the key is `d.key(y, "Dashed: suggested, not agreed yet")`.

When all are saved, run `blueprint.py` again. It names what no diagram shows, what a diagram still shows although the plan changed, and which were saved before the last change. Fix all three. It also names each word from a dropped or changed name that still stands anywhere, also in the plan itself. Read every place. Only when all of them are right, add the word to `still_right`.

It also lists the user's answers that no card names. Read each one again: that is where the reason for the whole project gets lost. Put it in the plan, then say in `heard` where it went. "left out: " and a reason is for what changed nothing, and the user hears about those.

## 5. Agree, then hand over

In the report, lead with the first version in one sentence and what you left out. List your assumptions as numbered questions they can answer with a word.

Ask about every choice of yours that they would notice or pay for: what is stored and for how long, outside services by name, costs. "Yes to all" covers only what you showed them.

**Changes first.** A new name, a dropped feature or a new choice goes into the plan and the decision, then into every diagram. A word changes "everywhere"? Then on every card and button too: open each diagram, don't just save it again. Somebody dropped? Ask who does their work now. Something added? Ask if it works where they use it, such as without signal. `project.py rename` when the project's name changes too.

A yes to some points is not a yes to the plan: put those in `answers`, keep it `open`, and ask about the rest.

After they agree to the whole: add their words to `answers` and that number as `agreed_in`, save the decision as `chosen` and then the plan as `agreed`. Turn the cards they agreed to solid (`from you: 24 Dec, agreed`; a card that names an answer keeps its number), keep assumptions dashed, and save all of them again under the same numbers. Then offer the task list. On a yes, write it into the project with `blueprint.py tasks docs/plans/YYYY-MM-DD-first-version.md`. It refuses while a diagram is older than the plan. Every task has its check, so any agent or developer can go on from that file alone. Read it once as that person: could you start on the first thing to build? Send the page in `_Share` with it. Building is a separate request.

**The plan changes while they build?** Their yes was to the plan as it was, so the script refuses the old one:

1. Save the changed plan as `open` and update the diagrams. Look at dates and trials that have passed by now.
2. Show in a few lines what changes and which finished work it touches, and ask for a yes to that.
3. Save it as `agreed` with that new answer, then `blueprint.py tasks NEW.md OLD.md`.

A finished task stays ticked only while all it rests on is the same: its words, screens, records and the way it is built. The others say "done before" and why, so nobody builds them twice and nobody trusts them unchecked. What was built and dropped becomes a task to take out. Tell the user which, because that is what the change costs.

**Once there is code,** the lookup marks these diagrams LOOK AGAIN. Compare as described for `refresh`, and tell the user which features were built differently.

**The script finds holes, not nonsense.** It can't tell if a check proves the feature, if an answer means what a card says, or if a feature breaks a promise. Read the plan once for just that, as the person who would love to see it fail: what sinks it that is not in `risks`?

**Easy to get wrong:** a first version with everything in it, screens nobody needs to reach the goal, a story that ends when everything went well, and a technical choice drawn as if the user had made it.
