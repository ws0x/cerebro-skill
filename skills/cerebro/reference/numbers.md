# Numbers and rules for design choices

Use a line here as a reason only with the project's own number beside it.

## Work out

- Requests a second = users a day x actions each / 86,400. Peak = 2 to 5 times that, more for a sale or a deadline.
- Work in progress = requests a second x seconds each takes.
- Storage = items a day x size x days kept x copies.
- Uptime in a chain multiplies: three services at 99.9% give 99.7% at best.
- Uptime a year: 99% = 3.7 days down, 99.9% = 8.8 hours, 99.99% = 53 minutes.
- Money: compare what the problem really costs in a year with building **and running** the fix.
- On a phone: megabytes a session, calls against the provider's quota, memory, start time, hours offline.

Rough times: memory 0.0001 ms, same data centre 0.5 ms, across the world 150 ms. Do the sums with a command, not in your head, and round them.

## Stay simple until a number says otherwise

1. Under about 100 changes a second, one ordinary database copes. World-wide booking sites write about 17 a second.
2. Many more reads than writes: cache, CDN or a read copy. Don't split the database.
3. Big files don't belong in the database. Keep the file in storage and its address in a row.
4. Work that runs less than once a minute doesn't need a server that is always on.
5. Start as one app with clear inner parts. Split off a service when a part must scale, fail, be released or be trusted differently.
6. Plan for 10 times today, not 1,000.
7. The team has to run it. Two people don't run seven services.

## Rules that hold

- **One owner per promise.** "Never sell the same seat twice" lives in one place, in one transaction. If two services must agree, first ask if they should be one.
- **One source of truth.** Say for every store: the original, or a copy of what.
- **Never write to two stores in a row and hope.** Save the change and a "to send" row together, then send from that row.
- **Everything arrives twice sometimes.** Give each request a key and save the key with the result, in the same transaction. For another company's effect, such as a payment or an email, use their key.
- **A timeout is not a "no".** The payment may have gone through. Ask by its number before trying again.
- **Every outside call has** a time limit, one owner for retries with growing pauses, and an answer for "it is down".
- **Only say "saved" when it is safe** from the failure you promised to survive.
- **A copy is not a backup.** It copies the mistake too. A backup counts once someone restored it.
- **Old apps stay out there.** Add fields, don't rename or reuse them. Stop writing a field in one release, stop reading it in a later one.
- **The browser and the phone are not trusted.** Their clock, limits and permissions are checked again on the server.
- **Two people edit at once:** send both through one place if you can. Otherwise compare versions and tell the loser. Merge automatically only when offline work demands it.

## Can't be had

- Under 100 ms while waiting for another continent.
- Always available **and** always exact when the network splits. Choose for each promise. For money, stock and sign-in, refuse the request. For content, show an older copy.
- Exactly one delivery. Only "at least once" plus ignoring repeats.
- A queue that fixes a system that is too slow. It only hides it for a while.
