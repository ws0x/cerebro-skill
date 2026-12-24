# Architecture

**Answers:** what are the parts, who uses them, and how do they talk?

**Look at:** rules files and README, package files, entry points, routes, config, environment variable names, database setup, every outside address the code calls, deploy files. Then the live site and hosting: which of these really answer today?

**Draw**
- Zones by where things run: people, the device, each host or provider, outside services, the team's own tools.
- One card per part that can break or be replaced on its own. Merge the rest.
- Arrows for real calls, in the direction of the request.
- A stack table: each main technology and what it does here, not what it is in general.
- One red card for the fact people must remember, and a grey card for what the project does not have, when that would surprise someone.

**By type**
- Website: pages, rendering, CMS, forms, CDN.
- Mobile app: screens, local storage, push, native modules, stores and updates.
- CLI or desktop tool: commands, processing steps, files, packaging.
- API or automation: endpoints, triggers, queues, limits.

**Easy to get wrong:** packages that are installed but never used, services named in the docs but switched off, two versions of the same thing where only one is live.
