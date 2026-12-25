# Tests

**Answers:** which promises do the tests really protect, and what could break without anyone noticing?

A percentage of covered lines doesn't answer that: a line can run in a test that checks nothing.

**List the promises first,** without looking at the tests: money is right, nobody sees another's data, nothing is lost, the main journey works, the rules on the screen hold. 8 to 15, in the words of the user, each with the line of code that keeps it.

**Then for each promise, find the test** that would fail if somebody broke it. Open it:
- Does it call the real code, or a stand-in for the very thing it should check?
- What does it compare? "It didn't crash" is not a check.
- Is it skipped, or marked to fail?
- Does CI run it, on every pull request? Read the CI file, not the README.

**Draw**
- A row for each area, a card for each promise:
  - Green: a test would fail, and CI runs it. Its proof names the line in the test that compares.
  - Yellow: a test exists but is skipped, replaces the part that matters, or runs only by hand. Say which.
  - Red: nothing would notice.
- A table: kind of test, how many, how long they take, when they run. From the last CI run, with its day, or from your own run.
- "Write these first": 3 tests at most, dashed, worst harm first. For each: what it does, what it compares, and which kind, the cheapest that can catch it.

End with the key in these words: `d.key(y, means={"green": "A test would fail", "yellow": "Only partly", "red": "Nobody would notice"})`.

**Saving checks it.** A green card must name a line inside a test that is not switched off, and the project must have a CI file. Whether CI really runs that test is for you to read.

**Not sure whether a test catches anything?** Think of the smallest change that breaks the promise and read whether the test would see it. Really changing the code and running the tests is stronger, but only in a copy, in `TEMP`. Running a project's tests or commands needs the user's yes: they can write to a real database or send a real mail.

**Easy to get wrong:** the function is tested but nobody tests that it is called, many tests for easy code and none for the dangerous part, a test that repeats the code's own mistake, tests that pass because the database is empty, a CI step that fails and is ignored.
