# Structure

**Answers:** how is the code itself divided, what depends on what, and where will a change hurt?

`architecture` shows what runs. This shows what is written. For a project of about 15 files or fewer, say it in a few lines instead.

**Start with**

```bash
python -I "SKILL/scripts/facts.py"            # add a folder to look inside one part, --depth 3 for more detail
```

It gives leads, not verdicts. Open the files behind each circle, hub and pair before you draw it. It can't see calls over HTTP, queues or names built at run time: find those by reading. It covers JavaScript, TypeScript, Python, PHP, Kotlin, Java, Go, C#, Rust, Dart, Ruby, Swift, C and C++. Languages it calls "not covered", and imports it couldn't find, need reading by hand. It stops because there is no such code? Read by hand and say in the report that nothing was counted.

**Then find the real rule.** Name the style the code follows, not the one the docs claim: by feature, by layer, core with adapters around it, or none. Check it on three real cases:
- Does any business rule import the database, the web framework or a vendor's library?
- Can one rule be tested without a network or a database? Is there such a test?
- Do two features use one model for different things, such as "customer" as a login and as a buyer?

**Draw**
- A row per layer or group, entry points at the top, the most depended on at the bottom. 6 to 12 parts, each with its files, lines and one job.
- Arrows point at what is depended on. Label the ones that matter with the number of file pairs. A count between two folders belongs to the folders, so say that when the arrow joins two cards.
- In red: circles, and arrows that go against the project's own rule.
- A table "Where change hurts": file, lines, changes in 180 days, used by.
- A grey card with the rule in one sentence, such as "screens call lib, lib never calls screens".

**Clean, hexagonal, onion or domain-driven design** all say one thing: business rules don't depend on tools. Advise them only where rules are complex and change often. For simple create, read, update and delete they add files and no safety.

## A better structure

When they ask how to improve it, or what it should look like. Draw a second diagram, or update that one:

1. **Name the pain first,** with a fact: the circle, the file that changes in every pull request, the rule nobody can test. No pain, no plan: say it is fine.
2. **The target is a rule, not a folder tree.** One or two sentences, such as "prices never import the database". Keep what works. Fewest new parts.
3. **Test the rule on the code of today:** `facts.py --never "src/prices -> src/db"` lists every file that breaks it. That list is the work.
4. **Steps,** 3 to 6. Each fits one pull request, leaves everything working, and is worth having if you stop there. First a test around what will move, then one import turned round, then the move. Renaming folders comes last or never.

Draw three zones: "Today" (solid, the broken links in red), "Target" (dashed, `planned:` and its reason), "Steps" (dashed, numbered, each with the files it touches and how many breaks are left after it). The last step puts the rule in the project's own lint or CI, so it stays true.

**Easy to get wrong:** calling a UI kit a problem because everything uses it, a circle that exists only between folders and not files, counting generated code.
