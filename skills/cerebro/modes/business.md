# Business

**Answers:** how does the work move between people, and where does it wait?

The code shows what the system does, not why, and not what happens on the phone or in a spreadsheet.

**Look at:** roles and permissions, status fields and who may change them, notifications, approvals, scheduled jobs, reports. The states a record can have are usually the real process.

**Draw first, then ask.** Draw what the code proves and the rest dashed, and save it. In the report ask at most 5 numbered questions, each with what you believe: who starts it, who decides, what happens on a no, what is done outside the system, where it gets stuck. Update the same diagram with the answers.

**Draw**
- A lane per role with `d.lanes`, and one for the system. Steps from left to right, one action each, starting with a verb and numbered with `k=`. The kit README explains `lanes`.
- A person's decision in yellow, with both answers going somewhere. A check the system does alone is purple. A normal "no" is grey, not red.
- Handovers between people are where work gets lost: label what is passed on.
- Red for where it waits or fails, grey for steps outside the system.
- A table: step, who, how they know it is their turn, time limit. Write "none" when there is none.

**Proof** says where each step comes from: `- Approve the price => from code: lib/quotes/status.ts` or `=> from you: 24 Dec`.

Until the user answers "is this how it really works?", call it a draft in the report.

**Easy to get wrong:** the ideal process instead of the real one, a role that is the same person, a status that exists in the code and is never used.
