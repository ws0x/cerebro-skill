# Operations

**Answers:** how does a change go live, what keeps it running, and how do you get back when it breaks?

**Look at:** CI files, deploy scripts, hosting config, scheduled jobs, monitoring and backup settings, branch rules, the last runs on GitHub. Then ask the live system: which version is live, does each environment answer, who is watching it? Docs about deployment age quickly.

**Draw**
- A row per stage: pull request, staging, production. Numbered steps, and who or what starts each one.
- Failure exits in red: what stops, what rolls back by itself, what needs a person.
- "Keep it running": scheduled jobs, logs, monitoring, backups, the plan when CI is down.
- An environments table with address, host and protection, dated "checked <day>".

**If asked what breaks when something dies,** draw a failure map instead: for each part, what the user sees, what is lost, who finds out and how, how to recover. Dashed where nobody would notice.

**Easy to get wrong:** jobs that exist but are switched off, a rollback that covers only half the system, an uptime check that watches the home page and not the part that matters, backups nobody has restored.
