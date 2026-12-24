# Cerebro

**Understand, judge and design software projects as hand-drawn diagrams, with proof behind every box.**

Cerebro is a skill for [Claude Code](https://claude.com/claude-code). It can be installed in Codex and Google Antigravity too. Ask a question about your project in plain words. It reads the code, draws the answer as a real, editable [Excalidraw](https://excalidraw.com) file, and saves it with a number and a name you will recognise.

![Map of Cerebro's modes: understand, judge, decide, check, refresh](docs/mode-map.png)

*This map was drawn by Cerebro. [Open the editable file](docs/mode-map.excalidraw) at excalidraw.com.*

## See it work

**The question,** asked about [Uptime Kuma](https://github.com/louislam/uptime-kuma), a public project that watches websites:

> What happens from the moment a website I monitor goes down until I get the message, and what happens when it comes back?

**The answer:**

![Ten numbered steps from a failing website to the Down message and back to the Up message, and three cases in which no message comes](docs/example.png)

**Part of its proof,** saved with the diagram:

| Box or arrow | Where it comes from |
|---|---|
| Any retries left? | [`server/model/monitor.js:1024`](https://github.com/louislam/uptime-kuma/blob/90ad84f78c9f4ae9a00b0dc38cc90496694e6b73/server/model/monitor.js#L1024) |
| Status becomes Down -> Write the message | [`server/model/monitor.js:1046`](https://github.com/louislam/uptime-kuma/blob/90ad84f78c9f4ae9a00b0dc38cc90496694e6b73/server/model/monitor.js#L1046) |
| Maintenance in between | [`server/model/monitor.js:1536`](https://github.com/louislam/uptime-kuma/blob/90ad84f78c9f4ae9a00b0dc38cc90496694e6b73/server/model/monitor.js#L1536) |

It was made by a fresh Claude session, from the code only. The steps are easy to guess. The three cases at the bottom, when you hear nothing, are why you ask. [Open the editable file](docs/example.excalidraw) at excalidraw.com and select a card to jump to its code.

## Start in 3 steps

**1. Install it**

```bash
npx skills add ws0x/cerebro-skill -g
```

`-g` makes it work in all your projects. Leave it out to install it in the current project only.

**2. Open Claude Code in any project and type**

```
/cerebro
```

**3. Answer one question**

The first time, it asks where to save your diagrams. After that it looks at your project and suggests the 2 to 4 diagrams most worth having.

The drawing engine is included. There are no packages to install and no accounts to connect.

<details>
<summary><b>What you need</b></summary>

| | |
|---|---|
| Claude Code | Any recent version |
| Python | 3.11 or newer |
| Git | For "which diagrams are out of date?" |
| Edge, Chrome or Chromium | For the preview Claude checks before saving. Without one, diagrams are still made |
| Node.js | Only for the install command above |

The scripts and the preview are tested on Windows, macOS and Ubuntu. Real projects have been drawn on Windows only so far.
</details>

<details>
<summary><b>Use it in Codex or Antigravity</b></summary>

Both read `.agents/skills` in your home folder. If the install command didn't put Cerebro there, copy the folder `skills/cerebro` into it. Use a real copy: Antigravity ignores links to folders.

- **Codex:** type `$cerebro` instead of `/cerebro`.
- **Antigravity:** name Cerebro in your message. With very many skills installed it leaves some out to save room. If it doesn't know Cerebro, turn off plugins you don't use.

Start a new chat after installing. Most real use so far has been in Claude Code.
</details>

<details>
<summary><b>Install without Node.js</b></summary>

```bash
git clone https://github.com/ws0x/cerebro-skill
```

Then copy the folder `cerebro-skill/skills/cerebro` into `.claude/skills` in your home folder.
</details>

## Just ask

| You type | You get |
|---|---|
| `/cerebro` | Suggestions for this project, then your pick |
| `/cerebro architecture` | One diagram. Several work too: `/cerebro security performance` |
| `/cerebro all` | Every "understand" mode with something real to show |
| `/cerebro list` | Your diagrams, and which may be out of date |
| `/cerebro refresh` | Only the diagrams your code has outgrown |
| *How does login work here?* | Plain words are fine. This one becomes `lifecycle` |
| *I have an idea for a booking app* | A blueprint before any code: what comes first, what is left out, and what could sink it |
| *How should we divide this code?* | Today, a better structure, and safe steps between |
| *Put this diagram on pull request 41* | A comment with the picture and its proof. You see it first and say yes |

## The 12 modes

### Understand

| Mode | Question | What it looks at | What it draws |
|---|---|---|---|
| `architecture` | What are the parts and how do they talk? | Code, config, live addresses | Zones, cards and a table of the tools used |
| `structure` | How is the code divided, and how should it be? | Which folders depend on which, in JavaScript, TypeScript, Python, PHP, Kotlin and Java | Layers, shortcuts past the rules, big files that change often. On request a target and the steps to it |
| `lifecycle` | What happens from click to answer? | Route, checks, error codes | Numbered steps, and what a "no" looks like at each check. Also a project's hardest feature |
| `data` | Where does data live, and for how long? | Tables, storage, cache rules | Records, how they connect, who can read them |
| `operations` | How does it go live and recover? | Build, hosting, logs, backups | The release path and a map of failures |
| `business` | How does work move between people? | Roles, statuses, approvals, then you | One lane per person. It asks you at most 5 questions |
| `change` | What does this pull request touch? | The difference between two versions, and the decision behind it | One picture with new, changed and removed parts |

### Judge

| Mode | Question | What it looks at | What it draws |
|---|---|---|---|
| `audit` | Which design choices will hurt later? | Ownership, failures, coupling | Findings ranked: fix now, plan it, small, solid |
| `security` | Who can get in, and what stops them? | Every way in, and its check | Each border with its guard. Attack details never go in the drawing |
| `performance` | Where does the time go? | Real measurements only | A timeline with the waits that matter in red |

### Decide

| Mode | Question | What it looks at | What it draws |
|---|---|---|---|
| `design` | How should we build this, and why? | Rough numbers, promises, open findings | Options side by side, one suggestion, and what would change it |
| `blueprint` | What are we going to build, for whom, in which order? | Your idea, and your answers to at most 7 questions | Up to six sides of a project before it has code: scope, journeys, screens, data, architecture, roadmap. Then a task list, if you want one |

A small question gets a short answer, not a diagram.

## How the modes work together

Each step reuses what the one before it found:

1. **Understand** the project. Every box gets a line of proof.
2. **Judge** it. The findings are kept, so a weak point you accepted isn't raised again as new.
3. **Decide** with `design`. It must deal with the open findings it touches. The decision is saved with 3 to 7 checks, so you can stop and resume another day.
4. **Build it.** That is a separate request.
5. **Check** with `change`: each check of the decision is answered with a line of code, or named as missing.
6. **Refresh** the diagrams that are now out of date.

You can start anywhere. Nothing is required first.

## Names you can find again

```
ABC-05 - Corner Shop Website - Login Journey.excalidraw
```

The code and number are the label. The project name and purpose say what it is. Each project keeps its own code and count.

```
your diagrams folder/
  ABC-05 - Corner Shop Website - Login Journey.excalidraw    the real, editable diagram
  _Share/     a picture of each diagram, and one web page per project with all of them
  _Archive/   older versions
  _Cerebro/   the memory: proof, drawing scripts, findings and decisions
```

**For people without Excalidraw,** send them the one web page from `_Share`. It works offline and holds every diagram of the project. Cerebro never uploads it.

## Why you can trust a box

- **Proof for every card and arrow.** A small file beside your diagrams says which file, or which dated check, each one came from. A missing file, a line that doesn't exist or a vague reason stops the save.
- **The right copy.** Before drawing, it compares your folder with the server and warns you when it is behind or was replaced by another project.
- **Dashed means not certain.** Missing, planned or unconfirmed parts are never drawn as solid.
- **Checked twice.** A script looks for crossing arrows and text that doesn't fit. Then Claude looks at the picture.
- **Updates stay small.** The script behind each drawing is kept, so an update changes only what is no longer true. Changed comments and blank lines don't count as changes in most languages.
- **Your edits are safe.** What you moved, wrote or recoloured by hand is carried into the next version. When an edit no longer fits, Cerebro asks. Old versions go to `_Archive`.
- **One click to the code.** When the project is on GitHub, a card opens the exact lines it came from.

It can still be wrong. The script sees that a file exists, not that it proves the box: Claude judges that. For a decision that matters, open the proof and check it.

## What it never does

- Change your project, its hosting or its accounts
- Open files that hold passwords or keys
- Attack or load-test a live system
- Upload or post anything, unless you ask for a pull request comment and approve it
- Save a diagram with an email address, phone number, licence key or password-like token it recognises, or the full name of someone in the project's Git history. It can't recognise other people's names

## If something goes wrong

| You see | Do this |
|---|---|
| "First run" or "NOT READY" | Tell Claude which folder to use, or ask it to run Cerebro's setup |
| "NO PREVIEW" | Install Edge, Chrome or Chromium. Diagrams still work without it |
| Wrong project name | Ask: "rename this project in Cerebro to ..." |
| Diagrams saved in the wrong place | Ask: "change the Cerebro folder to ..." |

To update Cerebro, run the install command again. What is new is in the [changelog](CHANGELOG.md).

## Credits

Cerebro combines ideas from three projects. No files were copied from them. [Details](skills/cerebro/CREDITS.md).

| Project | What Cerebro learned |
|---|---|
| [pinchen147/system-design-skill](https://github.com/pinchen147/system-design-skill) | Sizing a question first, reasons that are numbers, findings that keep their identity, guides for common systems, decisions you can resume |
| [tt-a1i/archify](https://github.com/tt-a1i/archify) | Facts read from code, proof you can open, before and after in one picture, timelines, output that is easy to share |
| [wshobson/agents](https://github.com/wshobson/agents) `architecture-patterns` | Which way code should depend, how to divide it, and how to get there |

The preview uses [Excalidraw](https://github.com/excalidraw/excalidraw) and its Excalifont.

## Help make it better

Reports of a wrong box are the most useful ones. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). Parts by others are listed in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
