# Blueprint

**Answers:** what are we going to build, for whom, in which order, and what could sink it?

For a project **before** it has code, or a big new part of one. One question about how to build something is `design`. Is most of it built already? Then draw what is there with the Understand modes first.

A blueprint is one plan shown from up to six sides. The plan is a file that a script checks, so the same feature has the same name everywhere and nothing is promised that no step builds.

## 1. Resume or begin

Run `python -I "SKILL/scripts/blueprint.py"`. A saved plan is where you start: don't ask again what was answered.

Take in everything the user already gave: their message, notes, a brief, links, an older app. Never ask what is in there.

## 2. Ask once

At most 7 numbered questions in one message, each with your suggested answer, so "yes to all" works. Choose the ones that change the plan:

1. Who uses it, and what do they do today instead?
2. What are the 1 to 3 things it must do on the first day?
3. What is **not** in the first version? Suggest at least two things people will expect.
4. What must never happen? Money, double bookings, someone else's private data.
5. How many people, how often, and on what: phone, computer, bad network?
6. What is fixed: deadline, money, who builds it, tools and accounts they have?
7. How will they know in three months that it worked?

Challenge the idea once, in a sentence, when something that exists would do the job or the first version is too big. Then go on with what they choose.

Second round only when an answer opens something that changes the plan, 3 questions at most. Nobody there to answer? Use your suggestions, list them in `assumed`, and leave the plan `open`.

## 3. Write the plan

As JSON in `TEMP`; the top of `blueprint.py` shows its form. Save with `blueprint.py save FILE`. When it refuses, the plan has a hole: fix the plan, not the wording.

- **Features** say who does what, starting with a verb. The first version is the smallest one somebody would really use, 8 at most.
- **Checks** can fail. "Works well" can't. "Two people press Book for the same time, and one is told it's taken" can.
- **Steps** each end in something a person can use or see. The first goes through every layer, however thin. No step called "backend" or "database".
- **Promises** come from question 4, and each names the step that must prove it.
- **Risks** are what would make the project pointless or impossible, not "delays". Each has the cheapest test, in the earliest step it threatens.

## 4. Draw the sides it needs

Scope and Roadmap always, the others only when their line is true. Six at most. For a small tool, put everything in one diagram. Give each its own number, one after the other.

| Diagram | Draw it when | What it shows |
|---|---|---|
| **Scope** | always | A zone for the people and what they want, one for the first version with a card per feature, one for later and never with the reason, one for what it rests on: outside services and assumptions. Chips: goal, success, deadline. The promises in a table |
| **Journeys** | people hand work to each other, or a step can go wrong | `d.lanes` with a lane per person and one for the system, for the main journey. What happens on a no, and when it fails. A second journey only if it shares few steps |
| **Screens** | it has a screen | A card per screen with what is on it and the one main action. Arrows are what the person presses. Also what an empty, loading and failed screen says, in a table |
| **Data** | it stores something | The records, arrows that mean "points to", who owns each. A table: who may see it, how long it is kept, what happens when it is deleted |
| **Architecture** | there is a real choice, or an outside service | Follow [design.md](design.md) from step 3 on and save it with the mode `design` and `decisions.py`. Put its number in the plan as `decision`. Only one sane way? Draw that way, and one line on why |
| **Roadmap** | always | A zone per step in order, with its features and "after it, you can ...". Risks in red in the step that tests them. A table: step, what proves it is done, size as small, medium or large. Weeks only when the user told you who builds it |

**Solid means the user said or agreed to it. Dashed means it is your suggestion.** Say so in the subtitle, together with "nothing is built yet". So a card's proof is:

- `- Book a visit => from you: 24 Dec, answer 2`, solid
- `- Reminder the day before => planned: missed visits are the clinic's main cost`, dashed
- `- About 40 visits a day => assumed: two doctors, 20 each`, dashed

Use the plan's exact names on the cards, and put a feature's id in the card's tag (`k="F1"`). When a card has more behind it in another diagram, end its text with that number, such as "See ABC-03". Colours keep their meaning from style.md.

When all are saved, run `blueprint.py` again. It names what no diagram shows: add it, or take it out of the plan.

## 5. Agree, then hand over

In the report, lead with the first version in one sentence and what you left out. List your assumptions as numbered questions they can answer with a word.

After they agree: set `agreed`, turn the cards they agreed to solid, and save again under the same numbers. Then offer the task list. On a yes, write it into the project with `blueprint.py tasks docs/plans/YYYY-MM-DD-first-version.md`. Every task has its check, so any agent or developer can go on from that file alone. Building is a separate request.

**Once there is code,** the lookup marks these diagrams LOOK AGAIN. Compare as described for `refresh`, and tell the user which features were built differently.

**Easy to get wrong:** a first version with everything in it, a user who is "everyone", screens nobody needs to reach the goal, a risk without a test, and a technical choice drawn as if the user had made it.
