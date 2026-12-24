# Operations

**Answers:** how does a change go live, what keeps it running, and how do you get back when it breaks?

**Look at:** CI files, deploy scripts, hosting config, scheduled jobs, monitoring and backup settings, branch rules, the last runs on GitHub. Then ask the live system: which version is live, does each environment answer, who is watching it? Docs about deployment age quickly.

**Draw**
- A row per stage: pull request, staging, production. Numbered steps, and who or what starts each one.
- Failure exits in red: what stops, what rolls back by itself, what needs a person.
- "Keep it running": scheduled jobs, logs, monitoring, backups, the plan when CI is down.
- An environments table with address, host and protection, dated "checked <day>".

**If asked what breaks when something dies,** draw a failure map instead: for each part, what the user sees, what is lost, who finds out and how, how to recover. Where no alert exists, write "nobody is told" in red on the card of that failure. You couldn't find out? Then it is dashed, `not confirmed:`.

**By type**
- Mobile app: build, signing, store review, slow release to a part of the users, over-the-air updates, and old versions that stay on phones for years. A store version can't be rolled back, an over-the-air update mostly can: draw how each bad version is stopped.
- Library or package: who may publish, from where, version rules, how a bad version is withdrawn.
- Device or machine: how it gets an update, what it does without power or network halfway, how one that hangs is saved.
- Infrastructure as code: plan, who approves, apply, where the state is kept, changes made by hand.
- No code, or a hosted platform: who changes it live, whether there is a test copy, how to get yesterday's version back.

**Easy to get wrong:** jobs that exist but are switched off, a rollback that covers only half the system, an uptime check that watches the home page and not the part that matters, backups nobody has restored.
