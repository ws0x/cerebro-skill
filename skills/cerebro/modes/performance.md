# Performance

**Answers:** where does the time go in one real action, and what is worth fixing?

**No number without a measurement.** Take them from, in this order: the project's monitoring, logs with times, a browser or server trace, then your own runs. Write source, date, place and number of runs in the proof. One run is an anecdote: do at least 5, give the middle and the slowest, and keep the first cold run apart.

Measure the live system only as a normal visitor would, about 5 times. Never run a load test. The user can run one and give you the numbers. Nothing to measure with? Draw the steps without times, say "not measured", and tell the user the one thing to switch on.

**Test the measuring tool before you believe it.** Compare one size or time with a second tool, such as `curl --compressed`, and measure one unrelated site. A virus scanner, a proxy or your own test settings can unpack or slow every page on this computer. If the two disagree and you can't explain it, use another place to measure or leave the number out.

**Pick one action** people wait for: opening the page, search, checkout. Say on which device and network.

**Draw**
- A timeline from the click to the useful answer: a bar per step, on one scale, waiting apart from working. Steps that run at the same time lie under each other.
- The longest up to three, each with its cause from the code: a query in a loop, calls one after another, a big image, a cold start. Red only when it misses a target or people wait for it, else purple.
- A table: step, time, share of the total, source.
- The first fix, with what it can save at most. A step that takes 5% can't save more than 5%.

`d.bars` draws them to scale. A bar is not a card, so its proof line is `- Bar: Search query => ...`, with the day. Another line from the same runs can say `same as Bar: Search query`.

**"What does it cost?"** Same way, with money: the bill or the price list, dated, divided by something people know, such as one order or one user a month. Parts that grow with use apart from parts that don't. Name the part that hurts first at ten times the use.

**Games, video, devices:** the target is a budget for each round: 16 ms a frame for 60 a second, or the time between two samples. Draw the bars of one round against that limit, and the worst round, not the middle one.

**Easy to get wrong:** the average hiding slow users, a fast laptop standing in for a phone, time on your own network, a slow step that nobody waits for.
