# Next

**Answers:** what should I do now, in all my projects together?

It draws nothing and starts nothing. It picks **at most three** things and says why those. One good pick beats three weak ones.

## 1. Gather

`python -I "SKILL/scripts/next.py"` works from any folder and needs no lookup. Only some projects? Add their codes. It puts the saved findings, decisions and tickets in one order. The order is a start: it knows what was saved, not what is true today.

## 2. Check from the top, until three hold

For each candidate, from its own folder:

1. **Is the copy current?** `project.py` compares it with the server. BEHIND means the fix may be there already: read that file on the server, and don't pull.
2. **Is it still true today?** Read the cited lines again. Was the proof a check, such as a failed run, a page or a backup date? Do that check again, read-only.
3. **Fixed?** `findings.py fixed ID "proof"`, and take the next one. **Not possible to check?** Say so beside the pick.

**ONE CAUSE?** Look whether one act repairs them all, such as one unpaid bill. Then it is one pick that names every project it helps. Different causes are different things.

**ONLY ON THIS COMPUTER** is counted, not judged. Is it work somebody would miss? Then it can be a pick, and a `no-history` finding.

A ticket's state lives in its tool. Connected? Read it before you name the ticket: it may be done, or somebody has it.

## 3. Pick

In this order, and say so if you leave it:

1. Something is being lost, or can't be brought back.
2. People rely on it and it doesn't work.
3. A short answer or act of the user lets other work go on.
4. The next piece of an active project.

Between two alike, take the one with a day it runs out, then the smaller one. Would nobody notice if it waited a month? It isn't a pick, whatever its level says. Projects without a state: don't guess which matter. Ask once which they are working on, after the answer.

## 4. Answer

For each pick, short enough to read on a phone:

- **What to do,** as an order that starts with a verb, and the project
- **Why now:** what happens if it waits, with the fact you checked today
- **Who:** the user, when it needs their account, money or word. Else you
- **The first step,** and how they see that it is done

Then one line on what you passed over that they may expect here, and why. No table and no scores. End with one question: which one shall we start? Start nothing before the answer.

| They say | You do |
|---|---|
| Not now | Ask until when, if they didn't say. `next.py later "ABC finding:ID" 2027-02-01 "their reason"` |
| Never, it is fine | `findings.py accept ID "their reason"`, in that project |
| It is done | `findings.py fixed ID "proof"`, after you saw it yourself |
| Do it | A request of its own, in that project. Then say it is fixed, with proof |

**Nothing saved, or little?** Say so. Name the one project where an `audit` would tell most. Don't invent work to reach three.

**Easy to get wrong:** the script's list repeated as the answer, a pick nobody checked today, three picks from the loudest project, "improve" or "look into" as a thing to do, and work for you when the block is a bill only they can pay.
