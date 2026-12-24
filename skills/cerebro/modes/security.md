# Security

**Answers:** who can get in, what stops them, and what is left open?

**Look at:** every way in (routes, webhooks, uploads, admin pages, scheduled jobs, open ports in config), sign-in and sessions, permission checks, database access rules, headers, names of secrets, what is public in the browser bundle, packages (`npm audit` or `pip-audit`, read-only), who can deploy. Then the live site: headers and public pages, with normal requests only.

**For each way in, follow one request:** who is it, may they do this, may they see **this** record, is the input checked, is it limited, is it logged? The check that counts is on the server.

**Draw**
- Zones as trust borders: anyone, signed in, admin, server only, outside services.
- A yellow check on every border an arrow crosses. No check found: a red card.
- A table: way in, who may use it, what checks it, where in the code.
- What is well protected, in green. Colours mean judgement here: use the judgement key from style.md.

**The drawing sits in a shared drive.** It names a gap in general words: "one endpoint lacks an owner check". Which one, and how it is abused, goes only in the reply, worst first. The proof file follows the same rule. If a real key is exposed, say so at the top of the reply and advise replacing it. Never copy it.

**Never** try to break in, guess passwords, send attack input or load a live system.

**Easy to get wrong:** a hidden button that is not a permission check, database rules that exist but are switched off, a "secret" that ships to the browser, a package warning in a tool that never runs in production.
