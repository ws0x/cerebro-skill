# Impact

**Answers:** what breaks if I change or remove this, and in which order is it safe?

For a change nobody has made yet. Is there a pull request or branch already? That is `change`.

**Name the thing exactly:** one file, function, table, field, address, setting or package. "The login" is too wide: ask which part, or take the one file everything goes through and say so.

**Start with**

```bash
python -I "SKILL/scripts/facts.py" --who src/lib/price.ts
```

It lists who imports the file, who uses it through others, and the tests that reach it. For a table, a field, an address or a setting, search its name in the whole project instead: queries, migrations, templates, config, scripts, docs.

**Then look where no import shows:** names built at run time, SQL written as text, templates, scheduled jobs, webhooks, a second project that calls this one, saved data in the old form, apps people installed months ago.

**Draw**
- The thing in the middle, in yellow, with what it promises to the others.
- Three zones around it: uses it directly, uses it through those, outside the code.
- A card for each direct user: what it takes from the thing, and what would happen to it. Red only when it would break and no test or type check would tell you.
- Many users of one kind can share a card, such as "9 report pages". Its proof names each file, or the folder.
- A table: place, what breaks, how you would notice, which test covers it.
- Arrows from the thing to many cards: give each its own place with `d.route(thing, card, colour, at=(0, 80))`.
- "In this order": 2 to 5 numbered steps, dashed and `planned:`. Usually: add the new one beside the old, move the users, watch that nobody uses the old one, remove it. The key then says so: `d.key(y, "Dashed: planned, not done yet")`.

**Saving checks it.** Name the thing in a proof line of its own: `- The change => src/lib/price.ts:12`. A file that imports the thing and that no proof line names stops the save. For a table, name the line that creates it: files that name the table are listed for you to read. For a field, an address or a setting nothing is checked, so your own search counts. Is one of them really not touched? Say so: `- Not affected: src/a.ts => src/a.ts:3 takes only the type`.

**Never write "safe to delete".** Write what you searched, where, and what you can't see.

**Easy to get wrong:** "no import" read as "not used", a type that still fits while the meaning changed, the export or report that runs once a month, the people who read the number in a spreadsheet.
