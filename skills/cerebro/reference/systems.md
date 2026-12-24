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
