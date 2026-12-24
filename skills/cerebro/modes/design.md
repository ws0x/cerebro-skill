# Design

**Answers:** how should we build or change this, and why that way?

One question about how to build. A whole project before it has code is [blueprint](blueprint.md). Everything planned is dashed (`gap=True`), everything that exists is solid.

## Is it a real question?

Do the rough numbers from [numbers.md](../reference/numbers.md) first. If a number, a rule or an earlier decision already settles it, **answer in a paragraph with that reason and stop**. No diagram. Most questions end here.

## Otherwise

0. **Resume.** Run `python -I "SKILL/scripts/decisions.py"`. A saved decision on this question is where you start: don't ask again what was answered. Working on [a common system](../reference/systems.md)? Read its part.
1. **Today.** Existing project: read the proof of its `architecture` diagram, or map the parts involved. Run `findings.py`: a design that touches an open finding fixes it or says why not. Read the decision records. They bind you unless their reason is gone.
2. **What it must do.** Take everything you can from the code. Then ask at most 5 numbered questions in one go, only those that change the design, each with your suggested answer, so "yes to all" works. Nobody there to answer? Use your suggestions and mark them assumed. Waiting for answers? Save what you have with status `open`. You need:
   - the 2 or 3 main actions, and what is out of scope
   - the promises that must never break
   - users, peak, growth, data size
   - the three qualities that matter most, such as speed, cost or safety. Not more than three
   - team, money, deadline
3. **Data first.** For each main record: who owns it, its key, who may write, what happens when two write at once, when it counts as saved, how it is deleted.
4. **The simplest thing that works.** For rewrite, replace or buy, "keep it and fix the worst part" is always one of the options. Moving? List what the old one does today, also what nobody asked for, from `product` or `leads.py`. Add a second or third option only if it survives the numbers **and** differs in something that matters. The rest get one line: "no queue: 3 orders a minute". Never invent a rival to fill the page.
5. **Test each option** in this design's own words: sent twice, everyone at once, the outside service slow and not dead, the network cut after the payment, an old app version, a wrong delete, one step back during the release. What breaks first?
6. **Choose one.** The reason is a number, a promise or a failure. "Cleaner", "modern" and your own scores are not reasons. Say what would change your mind.

**Draw**
- Top: what it must do, the promises, the numbers.
- A zone per option with its parts, its way of working, and one honest weakness in red. The chosen one first.
- A comparison table: the three qualities, cost, effort, what breaks first.
- "How to get there": 3 to 6 steps, each safe to stop after.
- A yellow card: the measurement that would change the choice.

**Proof** for a planned card says why it is there: `- Outbox table => planned: a failed email must not lose a quote`. An assumed number starts with `assumed:`. A weakness in red may stay solid: it is an argument, not a part. Two options with the same part need two titles, such as "Request waits (B)". Below the cards add `## Decision` with the choice, the options you closed, and the open assumptions.

**Save it** with `decisions.py save NN decision.json`, `open` until the user chooses. The checks matter most: 3 to 7 things a reader can see in the code later, such as "the status changes only if it is still waiting".

**After they choose,** set it to `chosen` and update the same diagram: the choice in the subtitle, the others as one line each. Offer a decision record in the project's own format, or `docs/adr/NNNN-title.md` with context, decision, consequences and rejected options. Write it only on a yes. Building is a separate request.
