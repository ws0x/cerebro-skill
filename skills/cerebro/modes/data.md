# Data

**Answers:** where does data enter, live and leave, who can read it, and how long is it kept?

**Look at:** schema and migrations in order, validation, access rules, content folders, caches, what is kept on the device, what goes to outside services, cleanup jobs. With read-only access, compare the migrations with the live tables, but read structure and counts only, never people's data.

**Draw**
- The path of one record from entry to use, numbered.
- The 5 to 9 records that matter, with arrows that mean "points to" and carry the field's name. Leave helper tables to a line of text.
- The rule that decides who sees a record, as a decision: `d.tree`.
- What is kept on the user's device.
- Two tables: "Who can read what" (data, where, who, kept for) and "What is cached" (what, how long).

**Easy to get wrong:** counts that mix drafts with public records, access rules that exist but aren't switched on, "deleted" data that is only hidden, a retention time nobody wrote down. Say "not set in the code" for that one.
