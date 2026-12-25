# Data

**Answers:** where does data enter, live and leave, who can read it, and how long is it kept?

**Look at:** schema and migrations in order, validation, access rules, content folders, caches, what is kept on the device, what goes to outside services, cleanup jobs. With read-only access, compare the migrations with the live tables, but read structure and counts only, never people's data.

**Draw**
- The path of one record from entry to use, numbered.
- The 5 to 9 records that matter, with arrows that mean "points to" and carry the field's name. Leave helper tables to a line of text.
- The rule that decides who sees a record, as a decision: `d.tree`.
- What is kept on the user's device.
- Two tables: "Who can read what" (data, where, who, kept for) and "What is cached" (what, how long).

**"Where does this number come from?"** Go backwards: the screen, the query, each step that changes it, the source. A card per step with what it filters, rounds or joins, and when it last ran. Two screens that disagree? Draw both paths and mark in red where they part.

**"Delete everything about one person", or privacy questions:** list every copy: tables, files, search, caches, logs, backups, outside services, exports by mail. For each: deleted by what, after how long, or nobody does. It shows what the code does. Whether that is legal is for a lawyer: say so.

**Easy to get wrong:** counts that mix drafts with public records, access rules that exist but aren't switched on, "deleted" data that is only hidden, a retention time nobody wrote down. Say "not set in the code" for that one.
