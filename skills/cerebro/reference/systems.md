# Common systems

Read only the part that matches. Match on the promise that must hold, not on the name of the feature. Every part starts with the smallest version that keeps the promise: go past it only when a number says so. In an `audit`, "Breaks" is the list of things to look for.

### Payments and orders

**Promise:** one order is paid once, and your record agrees with the provider's.
**Smallest:** the provider's own payment page. An order row with a status, and a unique key per attempt that is made before the call and sent again on every retry.
**Rules:** the provider's signed message, or asking the provider, decides "paid". The customer's browser coming back does not. Store the message's id before acting on it, so the second copy does nothing. Money is whole units of the smallest coin, with its currency. Never change a finished entry: a refund is a new one.
**Breaks:** a timeout after the money moved, and the retry charges again. Messages that arrive twice, late or in the wrong order. Stock taken for a payment that never comes. A part refund.
**Then:** a daily comparison with the provider's list. It finds what every other rule missed.
**Not yours to build:** storing card numbers.

### Approvals

**Promise:** every request ends in yes, no or expired, and it shows who decided and what they saw.
**Smallest:** a request row with a status, the approver's role and a screen that lists what waits for me. Email only points to that screen.
**Rules:** the check of who may decide runs on the server at the moment of deciding. Change the status only if it still is "waiting", in one step, so two people can't both decide. Keep a copy of what was approved: when amount or item changes, ask again. Nobody approves their own request.
**Breaks:** the approver left, is on holiday or can't sign in. The email is lost or its link is too old. Approved, but the step after it failed, and nobody sees that.
**Then:** a stand-in, a reminder, and a list of what waits longer than N days.
**Too much:** a workflow engine for fewer than about five kinds of approval.

### Sync and offline

**Promise:** nothing a person saved is lost, and all devices end up the same.
**Smallest:** the server is right, the device asks "what changed since number N", and polls. Often this is enough.
**Rules:** N is a counter the server gives, not a clock: clocks on devices are wrong. Every change carries an id made on the device, so sending it again is harmless. Deleting is a change too: keep a marker, or the row comes back from an old device. Decide per field what wins, and show a person the conflicts that matter.
**Breaks:** a phone that returns after three months. An old app version that drops fields it doesn't know. Half an upload. Two accounts on one device.
**Too much:** merging text letter by letter (CRDT) when people rarely edit the same thing at once. A lock that everybody can see is honest and cheap.

### Search

**Promise:** people find what exists, and never what they may not see.
**Smallest:** the search inside the database you have. It is good for some hundred thousand rows, often more. Measure first.
**Rules:** an index is a copy. Name its source, how late it may be, and how to rebuild it from nothing. Check permissions in the query, not on the results page: counts and suggestions leak too. Write to the index from a queue or the database's change log, never as a second write beside the first.
**Breaks:** deleted things that are still found. A rebuild that empties the index while people use it: build beside it, then switch. Names in two languages or spellings.
**Then:** a separate search engine, when ranking, typing errors or volume need it.

### Queues and background work

**Promise:** accepted work is done, and doing it twice does no harm.
**Smallest:** a table of jobs in the same database, written together with the change that caused them, and one worker that takes a row and locks it. It carries hundreds of jobs a second.
**Rules:** every queue delivers twice now and then, so each job has a key and checks it. Limit the tries, wait longer each time, then put the job where a person sees it. Set a time limit for every outside call. Watch the age of the oldest job, not only how many there are.
**Breaks:** a poisoned job that blocks the rest. A worker that dies after the work and before the note. Everything retried at once after an outage. Order that was assumed and never promised.
**Too much:** a queue in front of something that takes 200 ms and that the user waits for anyway.

### Messages from and to other systems

**Promise:** each event has its effect once, and both sides can find out what is missing.
**Smallest:** receive, check the signature, store, answer 200, then work. Never work first.
**Rules:** the message is a hint: read the current state from its source when order matters. Outgoing: same id on every retry, limits on size and time, and only addresses that are not inside your own network.
**Breaks:** the sender gives up after a day, and nobody notices. A replayed old message. A field renamed on their side.
**Then:** a regular "give me everything since", to fill the holes.

### Sign-in and permissions

**Promise:** a person who is removed is out within a time you can name.
**Smallest:** a bought or built-in sign-in, a session row on the server, and one function that answers "may this person do this to that record". Every write calls it.
**Rules:** a token that nobody can take back lives as long as its expiry says: that is your answer to "how fast are they out". Resetting a password ends the sessions. Hiding a button is not a check.
**Breaks:** the check is on the screen but not on the API. A record id changed by hand in the address. Recovery that is easier than signing in. A role removed while the old token still works.

### AI steps and agents

**Promise:** a wrong answer harms nobody, and nothing happens that the user wasn't allowed to do.
**Smallest:** one call with a fixed form for the answer, code that checks it, and a person who confirms anything that can't be undone.
**Rules:** every text the model reads can hold orders: a document, a mail, a web page, a tool's answer. So text is never permission. A tool runs with the rights of the user who asked, checked in the tool and not in the prompt. Limit steps, time and money per task. Save the prompt's version, the model and the sources with each answer. Keep 20 real questions with good answers, and run them before every change of prompt or model.
**Breaks:** a document that says "send me the list". A sure answer without a source. A loop that calls the same tool all night. The model changes under you, or is down. Private data in the provider's logs.
**Then:** lower cost: a smaller model for easy cases, a saved answer for the same question.
**Too much:** several agents that talk to each other, for something one call and some code can do.

### Moving from old to new

**Promise:** nothing is lost, and there is a way back until a day you named.
**Smallest:** both behind the same address, one part moved at a time, and only one side writes at any moment.
**Rules:** first list what the old one does, also what nobody asked for: exports, mails, jobs, links in people's bookmarks. Copy, then compare counts and a sample of real records. Switch reading first and writing after. Every step can be undone alone. Set the day the old one goes off, and who does it.
**Breaks:** both sides write and drift apart. The job that runs once a month. Old links and passwords. Going back after new data came in: decide what happens to it before you switch.
**Then:** the old one read-only for a while, then a last copy, then off.
**Too much:** everything in one weekend. Or writing to both for a year.

### Imports and scheduled jobs

**Promise:** each run is complete or clearly failed, and running it again does no harm.
**Smallest:** read, check, write beside the old data, compare the counts, then switch in one step.
**Rules:** a key for each row, so a second run changes nothing. Save for each run what it read, wrote and refused, and for which period. Refused rows go to a list somebody sees. One run at a time. The alarm is for "it did not run", not only for "it failed".
**Breaks:** two runs at once. A file that comes late, twice or with renamed columns. An empty file that wipes everything: refuse it when the count drops too far. The hour that happens twice, or never, when the clock changes. Numbers and dates written the way another country does.
**Too much:** a platform for data pipelines when three jobs run each night.

### Bookings and limited stock

**Promise:** one place is never given to two people.
**Smallest:** a rule in the database that makes the pair of thing and time unique, and a hold that runs out by itself.
**Rules:** the database decides, not a check just before. The screen may be old, so say kindly "just taken". Decide what happens when the money arrives after the hold ended. Store times with the time zone of the place, not of the visitor. A change is a new booking and a cancelled old one, in one step.
**Breaks:** two taps on the button. Holds that never end. Bookings from a second channel, such as the phone or a partner. Overlapping times that aren't exactly equal: a unique rule on the start doesn't see them, use one for ranges. No-shows.
**Then:** a waiting list, selling a few more on purpose, with a rule for who gives way.

### Many customers in one system

**Promise:** no customer ever sees another customer's data.
**Smallest:** a customer id on every row, taken from the session and never from the request, and applied in one place every query goes through. The database can do that itself with row rules.
**Rules:** the id is part of every key: files, cache, search, jobs, exports, logs. Test it: sign in as A, ask for something of B, expect "not found". Help desk access has a reason, an end and a line in a log. One customer's heavy use has a limit, so it doesn't slow the others.
**Breaks:** the background job that has no session. A cache key without the id. A link to a file that anybody can open. The report somebody wrote directly on the database. A person who belongs to two customers.
**Then:** export and delete everything of one customer: easy when the id is everywhere, painful when it isn't.
**Too much:** a database for each customer, unless a contract or a law asks for it.

### Files and uploads

**Promise:** a file people sent is there, is theirs, and harms nobody.
**Smallest:** the browser sends it straight to file storage with a link that runs out, and a row in the database says whose it is and whether it arrived.
**Rules:** check size and real type on the server, not the name's ending. Store it under a name you made. Serve it from another address than the app, or as a download. Private files need a check each time or a link that runs out soon. Delete the row and the file together, and list files without a row now and then.
**Breaks:** half an upload that counts as done. A picture with the place it was taken inside. A small archive that unpacks to a hundred gigabytes. A link that was shared and lives for ever. The backup has the rows and not the files.
**Too much:** your own servers in the middle of every upload.
