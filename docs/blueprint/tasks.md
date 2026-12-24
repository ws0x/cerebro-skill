# School Outings: first version

Written 2026-12-24 from the Cerebro blueprint TRP, agreed 2026-12-24. Diagrams: TRP-01 Scope, TRP-02 Outing Journey, TRP-03 Screens, TRP-04 Data, TRP-05 How To Build, TRP-06 Roadmap. No Excalidraw needed: ask the owner for the page 'TRP - School Outings - All Diagrams.html'

**Goal:** Every child on the bus has a yes from home, and no teacher stands at the gate with a list
**Worked if:** The teacher does not stand at the gate with a list
**Worked if:** Nine of ten families have answered three days before an outing
**Fixed:** Ready before 20 April 2027, for the May outing
**Fixed:** The school pays nothing
**Fixed:** The IT person builds it and comes on Thursdays: about 15 Thursdays from 7 January to 15 April, fewer with holidays
**Now:** nothing is built yet, only what this folder holds
**Approach:** One small web app in Google Apps Script with one Google Sheet as its store, inside the school's own Google Workspace account. Gmail sends the links, because the school pays nothing and the IT person is there one day a week, so there may be no server to pay, patch or restart on the other days
**Must be built so that:** The page looks up the child by a long random code in the link, never by a name or a row number
**Must be built so that:** Saving an answer takes a lock first, so two parents who answer at the same second both stay
**Must be built so that:** Every answer is a new row with day and time, and the page shows the newest one for each parent
**Must be built so that:** The bus list takes a child only when there is a yes and no parent's newest answer is no
**Must be built so that:** Only signed-in teachers can open the pages with all children
**Must be built so that:** No column and no field asks for health information
**Must be built so that:** The late message goes only to parents of children on the bus list, and pressing Send twice sends it once
**Assumed:** The school has a free Google Workspace for Education account. Nobody has checked it yet
**Assumed:** The teacher has an email for every other family
**Assumed:** The allergy list comes to the teacher on paper from the parents or the school, outside this tool
**Assumed:** The teacher explains an outing to parents who read another language, by phone or in person
**Assumed:** At most two parents for each child get the email, so about 480 emails when all classes go
**Not in this version:** See photos of the outing (later): parents ask for them, but nobody needs them to say yes
**Not in this version:** Read the outing in their own language (later): the first version must work first, and until then the teacher explains it
**Not in this version:** Pay online (never): cash in an envelope stays that way
**Not in this version:** Open the allergy list on a phone (never): a list that works without signal must be saved on the phone, and health information may not lie around there

## What it is made of

**Person:** Teacher, wants to see who has not answered, without chasing at the gate
**Person:** Parent, wants to say yes or no without a paper slip
**Person:** Parent without email, wants their yes to count as much as anyone's
**Person:** Parent who reads another language, wants to understand what they say yes to
**Screen:** Outing form (F1, F9): place, day, cost, last day to answer and the classes that go. Main action: Send to the parents
**Screen:** Class list (F2): a row for each child with class and one or two parents' emails. Main action: Paste a class
**Screen:** Yes or no (F3): the child's first name, place, day, cost, and two big buttons. Main action: Yes or No
**Screen:** Who is missing (F4, F6): all children of an outing, no answer first, then 'parents disagree', then no, then yes, with counts. Main action: Remind. Also a button to the bus list
**Screen:** Answer for a parent (F5): a child, an outing, yes or no, and how the teacher heard it: phone, paper or in person. Main action: Save the answer
**Screen:** Bus list (F7): outing, day and only the children with a yes, on one A4 page. Main action: Print
**Screen:** Bus is late (F14): on the teacher's phone: today's outing, one line to type, and who has no email. Main action: Send to all parents
**Record:** Outing (F1): place, day, cost, last day to answer, classes. Belongs to the school. Kept until the summer holidays, then deleted. Seen by teachers, and the parents of its classes
**Record:** Child (F2): first name, last name, class. Nothing about health. Belongs to the school. Kept until the summer holidays, then deleted. Seen by teachers. A parent sees only their own child's first name
**Record:** Parent contact (F1, F2, F6, F14): the child it belongs to and an email, or 'no email'. Belongs to the school. Kept until the summer holidays, then deleted. Seen by teachers only
**Record:** Answer (F3, F4, F5, F7, F14): outing, child, which parent, yes or no, day and time, by link or by the teacher. Belongs to the parent who gave it. Kept until the summer holidays, then deleted. Seen by that parent and teachers
**Outside service:** Gmail (F1, F6, F14)
**Outside service:** Google Workspace (F1, F2, F3, F4, F5, F6, F7, F14)

## Step 1: One class can answer

After it: a teacher sends an outing to one class, parents answer on their phone, and the teacher sees who is missing

- [ ] R1. Find out first: The school may have only Microsoft accounts, and then this way of building does not work. → check: Sign in to the school's account and open script.google.com. If that is not possible, stop and tell the teacher
- [ ] R2. Find out first: The school or its insurance may not accept a yes by link instead of a signature. → check: Ask the head teacher and the insurance in one email, before anything is built
- [ ] R3. Find out first: Parents may ignore the email just like the slip, and the teacher still stands at the gate. → check: Send one class a normal email with a question about the next outing, and count the replies after two days
- [ ] R4. Find out first: The school account may refuse to send some 480 emails in two days. → check: Read the day's remaining email limit of the real school account and compare it with 480
- [ ] R5. Teacher: Put in the class list (F2) → check: Paste a class with one child who has two parents and one child without any email: both parents are kept, and the child without email is shown as 'ask by phone'
- [ ] R6. Teacher: Send an outing to the parents (F1) → check: Send an outing to a class of three test children: each of their parents gets one email with place, day, cost and last day to answer, and a parent from another class gets none
- [ ] R7. Parent: Say yes or no to an outing (F3) → check: Open the link from the email on a phone, press No, open it again and press Yes: the teacher sees one answer, Yes, with day and time
- [ ] R8. Teacher: See who hasn't answered (F4) → check: With one yes, one no and one silent child, the silent child stands on top as 'no answer' and the counts say 1, 1, 1
- [ ] R9. Gmail is down → check: The teacher sees which parents got no email and can press Send again. Nobody gets it twice, and answers already given stay
- [ ] R10. Google Workspace is down → check: Pages don't open and say nothing was saved. The teacher takes answers by phone, and the last printed bus list still holds
- [ ] R11. Always true: A parent's link shows only their own child → check: Change one letter in a link: the page says the link does not work and names no child

## Step 2: Every family can answer

After it: families without email or with another language are counted too, and silent families get a reminder

- [ ] R12. Teacher: Write down an answer for a parent (F5) → check: The teacher puts in a yes for a child without email: the list shows Yes with 'by phone' and the day
- [ ] R13. Teacher: Remind the parents who are missing (F6) → check: With one answered and one silent family, press Remind: only the silent family gets an email

## Step 3: A safe bus list

After it: the teacher goes to the forest with two papers: who may come, and the allergy list

- [ ] R14. Teacher: Print the bus list (F7) → check: With one yes, one no, one silent child and one child whose parents disagree, the printed list holds only the first child
- [ ] R15. Teacher: Take the allergy list on paper (F8, by hand, nothing to build) → check: On the morning of the outing the teacher holds the paper list, and after it the paper is destroyed
- [ ] R16. Teacher: Collect the money in an envelope (F9, by hand, nothing to build) → check: The email names the amount and says 'cash in an envelope', and nothing in the tool asks for a card
- [ ] R17. Always true: No child is on the bus list without a yes from home → check: Print the list for a class with a yes, a no and a silent child: only the yes is on it
- [ ] R18. Always true: No health information is in this tool → check: Go through every page, email and table: nothing asks for or shows health information, and the outing form says not to write any
- [ ] R19. Always true: One no keeps a child off the bus list until the teacher has settled it → check: One parent says yes and the other no, in both orders: both times the teacher sees 'parents disagree' and the child is not on the list

## Step 4: Parents know when the bus is late

After it: the teacher tells all parents of the children on the bus, from a phone, in one go

- [ ] R20. Find out first: There may be no signal where the bus is late, so the message comes too late to help. → check: On the next drive home, note on a phone where the signal comes back
- [ ] R21. Teacher: Tell all parents the bus is late (F14) → check: Type 'late, 17:30' on a phone and press Send: every parent of a child on the bus list gets one email, a parent of a child who stayed home gets none, and the teacher sees the families without email to call

## Step 5: Try it with one real outing

After it: one class goes on a small real outing without a single paper slip

- [ ] R22. Try it with one real outing → check: Before 20 April 2027 one class of real parents answers a real outing, and the teacher names every silent family without going to the gate
- [ ] R23. Nothing is kept too long: Outing (until the summer holidays, then deleted), Child (until the summer holidays, then deleted), Parent contact (until the summer holidays, then deleted), Answer (until the summer holidays, then deleted) → check: a test entry past its time is gone everywhere, also from lists and copies
- [ ] R24. The approach was kept → check: for each 'Must be built so that' above, name the file and line that does it

**Next:** R1. Finish and check one step before starting the next.
