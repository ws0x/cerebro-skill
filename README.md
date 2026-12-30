<p align="center"><img src="docs/art/hero.svg" width="100%" alt="Cerebro. See how your software really works, and decide what to build next. An animated example: one sentence becomes 7 questions, 6 drawings and 32 tasks."></p>

<p align="center">
<a href="https://github.com/ws0x/cerebro-skill/actions/workflows/test.yml"><img src="https://github.com/ws0x/cerebro-skill/actions/workflows/test.yml/badge.svg?branch=main" alt="Tests"></a>
<img src="https://img.shields.io/badge/modes-19-8b5cf6" alt="19 modes">
<img src="https://img.shields.io/badge/packages_to_install-0-22c55e" alt="No packages to install">
<img src="https://img.shields.io/badge/Windows_%7C_macOS_%7C_Linux-tested-4a9eed" alt="Tested on Windows, macOS and Linux">
<a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-f59e0b" alt="MIT licence"></a>
</p>

<p align="center">
<a href="#install-it">Install</a> · <a href="#from-an-idea-to-a-well-built-project">The whole path</a> · <a href="#the-19-modes">19 modes</a> · <a href="#why-you-can-trust-a-box">Trust</a> · <a href="#questions">Questions</a> · <a href="CHANGELOG.md">What is new</a>
</p>

Cerebro is a skill for [Claude Code](https://claude.com/claude-code), and it works in Codex and Google Antigravity too. Say what you want to know, or what you want to build, in plain words. It answers with real, editable [Excalidraw](https://excalidraw.com) drawings, and it says where every box comes from.

### Where are you now? Click one

<p align="center">
<a href="#start-from-an-idea"><img src="docs/art/idea.svg" width="49%" alt="I have an idea: plan it before any code"></a>
<a href="#understand-code-you-have"><img src="docs/art/code.svg" width="49%" alt="I have code: see how it really works"></a>
<a href="#find-out-if-it-is-well-built"><img src="docs/art/judge.svg" width="49%" alt="Is it well built? Find what will hurt later"></a>
<a href="#choose-build-and-check-a-change"><img src="docs/art/decide.svg" width="49%" alt="What should change? Choose, build, check"></a>
</p>

## Install it

**1.** Run this in a terminal. If it asks which AI apps should get Cerebro, pick yours.

```bash
npx skills add ws0x/cerebro-skill -g
```

**2.** Open a new chat in any project, or in an empty folder, and type:

```
/cerebro
```

**3.** Answer one question: where should your drawings be saved? That's all. There are no packages to install and no accounts to connect.

<details>
<summary><b>Only for one app</b>: Claude Code, Codex or Antigravity</summary>
<br>

| App | Install | Start it with |
|---|---|---|
| Claude Code | `npx skills add ws0x/cerebro-skill -g -a claude-code` | `/cerebro` |
| Codex | `npx skills add ws0x/cerebro-skill -g -a codex` | `$cerebro` |
| Antigravity | `npx skills add ws0x/cerebro-skill -g -a antigravity` | Name Cerebro in your message |

For two apps, repeat the last part: `-a claude-code -a codex`. Without `-g` it is installed in the current project only.

**Antigravity** leaves some skills out when very many are installed. If it doesn't know Cerebro, turn off plugins you don't use. Most real use so far has been in Claude Code.
</details>

<details>
<summary><b>Let your AI install it</b></summary>
<br>

Paste this into Claude Code or Codex:

```
Install the skill from https://github.com/ws0x/cerebro-skill for this app only, for all my projects.
Then run its setup and ask me where my drawings should be saved.
```
</details>

<details>
<summary><b>Without Node.js</b></summary>
<br>

```bash
git clone https://github.com/ws0x/cerebro-skill
```

Copy the folder `cerebro-skill/skills/cerebro` into `.claude/skills` in your home folder. For Codex and Antigravity, copy it into `.agents/skills`.
</details>

<details>
<summary><b>What you need</b></summary>
<br>

| | |
|---|---|
| An AI app | Claude Code, Codex or Antigravity, in a recent version |
| Python | 3.11 or newer |
| Git | To know which drawings are out of date |
| Edge, Chrome or Chromium | For the preview, the pictures and the web page in `_Share`. Without one, you still get the drawings |
| Node.js | Only for the install command |
| A connection to Linear | Only if you want `tickets` to create them there. You set it up in your AI app, and Cerebro never sees a key |

The scripts are tested on Windows, macOS and Ubuntu. Real projects have been drawn on Windows only so far.
</details>

<details>
<summary><b>Update or remove it</b></summary>
<br>

```bash
npx skills update cerebro -g
```

```bash
npx skills remove cerebro -g
```

Your drawings stay where they are. What is new is in the [changelog](CHANGELOG.md).
</details>

## Start from an idea

You don't need code, a repository or a technical background. Open an empty folder and say it as you would to a friend:

```
/cerebro blueprint: I want something so parents can say yes to school trips without paper slips
```

| | What happens | What you do |
|---|---|---|
| **1** | It asks **at most 7 questions** in one message, each with a suggested answer | Answer, or say "yes to all" |
| **2** | It writes **one plan**, and a script looks for holes: a check that can't fail, something used before it exists, a mistake nobody can correct, an answer of yours that went nowhere | Nothing |
| **3** | It draws **up to six sides** of that plan. Solid is what you said, dashed is its suggestion | Look, and change your mind freely |
| **4** | After your yes, it writes a **numbered task list**, each task with its own check | Give it to a developer, or to any AI |

**Two of the six drawings it made from that sentence and the answers that followed.** The teacher was made up for a test. Click to enlarge.

<table>
<tr>
<td width="50%" valign="top"><a href="docs/blueprint/scope.webp"><img src="docs/blueprint/scope.webp" alt="Scope: the people, the first version, what is left out, and what must always be true"></a><br><b>Scope.</b> Who it is for, what comes first, and what is left out</td>
<td width="50%" valign="top"><a href="docs/blueprint/roadmap.webp"><img src="docs/blueprint/roadmap.webp" alt="Roadmap: four things to find out first, then five steps that each end in something usable"></a><br><b>Roadmap.</b> What to find out first, then steps that each end in something you can use</td>
</tr>
</table>

<details>
<summary><b>Open the other four:</b> journey, screens, data, architecture</summary>
<br>

**Journey.** Who does what, and what happens on a "no"

<a href="docs/blueprint/journey.webp"><img src="docs/blueprint/journey.webp" alt="The journey of one outing between teacher, parent and system"></a>

**Screens.** What is on each one, and its main action

<a href="docs/blueprint/screens.webp"><img src="docs/blueprint/screens.webp" alt="Seven screens and how people move between them"></a>

**Data.** What is stored, who sees it, how a mistake is corrected, and when it is deleted

<a href="docs/blueprint/data.webp"><img src="docs/blueprint/data.webp" alt="Four records, who may see them and how long they are kept"></a>

**Architecture.** How to build it, and why this way

<a href="docs/blueprint/architecture.webp"><img src="docs/blueprint/architecture.webp" alt="Options side by side and the one that was chosen"></a>
</details>

<details>
<summary><b>See three of its 32 tasks</b></summary>
<br>

> **R3.** Find out first: The school may have only Microsoft accounts, and then this way of building does not work.<br>
> **Check:** Sign in to the school's account and open script.google.com. If that is not possible, stop and tell the teacher
>
> **R10.** Teacher: See who hasn't answered<br>
> **Check:** With one yes, one no and one silent child, the silent child stands on top as "no answer" and the counts say 1, 1, 1
>
> **R23.** Always true: No child is on the bus list without a yes from home<br>
> **Check:** Print the list for a class with a yes, a no and a silent child: only the yes is on it

[Read the whole task list](docs/blueprint/tasks.md)
</details>

The editable files are in [docs/blueprint](docs/blueprint). Download one and open it at excalidraw.com.

## Understand code you have

Open your project and ask. This question was about [Uptime Kuma](https://github.com/louislam/uptime-kuma), a public project that watches websites:

> What happens from the moment a website I monitor goes down until I get the message, and what happens when it comes back?

<a href="docs/example.png"><img src="docs/example.png" alt="Ten numbered steps from a failing website to the Down message and back to the Up message, and three cases in which no message comes"></a>

The steps are easy to guess. The three cases at the bottom, when you hear nothing, are why you ask. A fresh Claude session drew it from the code only.

<details>
<summary><b>Open part of its proof</b></summary>
<br>

| Box or arrow | Where it comes from |
|---|---|
| Any retries left? | [`server/model/monitor.js:1024`](https://github.com/louislam/uptime-kuma/blob/90ad84f78c9f4ae9a00b0dc38cc90496694e6b73/server/model/monitor.js#L1024) |
| Status becomes Down -> Write the message | [`server/model/monitor.js:1046`](https://github.com/louislam/uptime-kuma/blob/90ad84f78c9f4ae9a00b0dc38cc90496694e6b73/server/model/monitor.js#L1046) |
| Maintenance in between | [`server/model/monitor.js:1536`](https://github.com/louislam/uptime-kuma/blob/90ad84f78c9f4ae9a00b0dc38cc90496694e6b73/server/model/monitor.js#L1536) |

[Open the editable file](docs/example.excalidraw) at excalidraw.com and select a card to jump to its code.
</details>

**Try saying:** *How does login work here?* · *I start here on Monday, where do I begin?* · *What can people do with this app today?* · *Where does customer data live?* · *How is this code divided, and how should it be?*

## Find out if it is well built

| Say | You get |
|---|---|
| *Is this well built?* | An `audit`: findings ranked as fix now, plan it, small, and solid |
| *Who can get in, and what stops them?* | `security`: every way in, with its guard. Details that would help an attacker are never drawn |
| *Why is it slow, or so expensive?* | `performance`: a timeline of real measurements, or what one order costs |
| *Would our tests notice?* | `tests`: each promise, and the test that protects it. Green needs a line in a test that is switched on |
| *Why did orders stop on Friday?* | `incident`: the times, the cause, and why nothing stopped it |

Findings are remembered, also the problems Cerebro notices while it draws something else: no backup, work that isn't in Git, a page that is down. A weak point you accepted isn't raised again as new.

## Choose, build and check a change

| Say | You get |
|---|---|
| *What breaks if I remove this table?* | `impact`: everything that uses it, and the safe order. A file that imports it and is forgotten stops the save |
| *Should we add a queue?* | `design`: options side by side with rough numbers, one suggestion, and what would change it |
| *What does this pull request change?* | `change`: one picture with new, changed and removed parts |
| `/cerebro refresh` | Only the drawings your code has outgrown, with the cards to read again |

A decision is saved with 3 to 7 checks. After building, each one is answered with a line of code, or named as missing.

## Know what to do next

| Say | You get |
|---|---|
| *What should I do now?* | `next`: at most three things from all your projects, each with the reason, who has to do it and the first step |
| *Not now, ask me again in February* | It stays off the list until that day, with your reason |

It reads what Cerebro saved: findings, decisions and tickets. Lost work and broken things come first, and one act that helps several projects counts once. Each one is checked again on the day, because a saved problem may be fixed already. It also tells you about work that only your computer has. It starts nothing by itself.

## Turn it into tickets

| Say | You get |
|---|---|
| *Put the findings in Linear* | `tickets`: a table of small tickets with priority, milestone and what waits for what. Nothing is created before your yes |
| *Which tickets are really done?* | Commits and proof next to each ticket. A merge alone doesn't count as done, and it moves a ticket only when you say so |

Each ticket is one result that fits one pull request, with the lines of code it is about. A script refuses vague titles, tickets nobody can check, private data, and ones that look like a ticket you have. It needs a connection from your AI app to Linear. Without one, you get the tickets as text.

## From an idea to a well-built project

Cerebro plans and checks. Building is your job, or your AI's. This is how they take turns:

| | You type | You have | Go on when |
|---|---|---|---|
| **1. Plan** | `/cerebro blueprint: your idea` | Up to six drawings and one checked plan | You agree with the plan |
| **2. Hand over** | *Write the task list* | A numbered list in your project | The first task is clear |
| **3. Build** | *Build step 1 of the task list* | Something a person can use | Its checks pass. Plan changed? Ask for a new list: finished tasks stay ticked, and what the change touches is marked to check again |
| **4. Compare** | `/cerebro refresh` | Each planned box compared with the code: built, built differently, or not yet | You know what was built differently |
| **5. Look inside** | `/cerebro architecture lifecycle` | Drawings of the real thing, with proof | They match what you meant |
| **6. Harden** | `/cerebro audit security` | Weak points, worst first | The "fix now" list is empty |
| **7. Split up** | *Make tickets of what is left* | Small tickets in your tool, in the right order | Each one is proven, not only merged |
| **8. Grow** | `/cerebro design: your next question` | A saved decision with checks | Go back to 3 |

You can start at any row. Nothing before it is required.

![Map of Cerebro's modes: understand, judge, decide, check, refresh](docs/mode-map.png)

*Cerebro drew this map of itself. [Open the editable file](docs/mode-map.excalidraw) at excalidraw.com.*

## The 19 modes

You don't have to remember them. Plain words are enough, and a small question gets a short answer instead of a drawing.

<details open>
<summary><b>🔵 Understand</b>: 10 modes</summary>
<br>

| Mode | Question | What it draws |
|---|---|---|
| `start` | I am new here, or take it over. Where do I begin? | Commands that exist, what to read in which order, what to leave alone, who has access |
| `product` | What can people do with it today? | Every way in, what works, and what is only half there |
| `architecture` | What are the parts and how do they talk? | Zones, cards and a table of the tools used |
| `structure` | How is the code divided, and how should it be? | Layers, shortcuts past the rules, and big files that change often. On request a target and safe steps to it |
| `lifecycle` | What happens from click to answer? | Numbered steps, and what a "no" looks like at each check |
| `data` | Where does data live, and for how long? | Records, how they connect, who can read them |
| `operations` | How does it go live and recover? | The release path and a map of failures |
| `business` | How does work move between people? | One lane per person. It asks you at most 5 questions |
| `change` | What does this pull request touch? | One picture with new, changed and removed parts |
| `impact` | What breaks if I change or remove this? | Who uses it, directly and through others, and the safe order |
</details>

<details>
<summary><b>🟣 Judge</b>: 5 modes</summary>
<br>

| Mode | Question | What it draws |
|---|---|---|
| `audit` | Which design choices will hurt later? | Findings ranked: fix now, plan it, small, solid |
| `security` | Who can get in, and what stops them? | Each border with its guard |
| `performance` | Where does the time go, or the money? | A timeline from real measurements only |
| `tests` | Which promises do the tests protect? | Promises in green, yellow and red, and the first test to write |
| `incident` | What went wrong, and why did nothing stop it? | Times, cause, guards that held or failed, and actions with a check |
</details>

<details>
<summary><b>🟡 Decide</b>: 4 modes</summary>
<br>

| Mode | Question | What it draws |
|---|---|---|
| `design` | How should we build this, and why? | Options side by side, one suggestion, and what would change it |
| `blueprint` | What are we going to build, for whom, in which order? | Up to six sides of a project before it has code, then a task list |
| `tickets` | What work is left, in small pieces, and where does each stand? | Nothing. It makes tickets in Linear or another tool, after your yes |
| `next` | What should I do now, in all my projects? | Nothing. It names at most three things, checked today, and why those |
</details>

<details>
<summary><b>⚪ More commands</b></summary>
<br>

| You type | You get |
|---|---|
| `/cerebro` | Suggestions for this project, then your pick |
| `/cerebro security performance` | Several drawings at once |
| `/cerebro all` | Every "understand" mode with something real to show, except `change` and `impact` |
| `/cerebro list` | Your drawings, and which may be out of date |
| `/cerebro refresh` | Only the drawings your code has outgrown |
| `/cerebro next` | At most three things worth doing now, from all your projects |
| `/cerebro tickets` | What has no ticket yet, then small tickets for your yes |
| *Which tickets are really done?* | Your tickets next to the commits and the proof |
| *Bring back the last version of ABC-05* | The drawing, its proof and its notes, as before the last save |
| *Put this diagram on pull request 41* | A comment with the picture and its proof. You see it first and say yes |
</details>

## Why you can trust a box

**Solid is proven. Dashed is not certain:** missing, planned, suggested or not confirmed. In a `blueprint` nothing is built yet, so solid means you said it or agreed to it.

<details>
<summary><b>How it stays honest</b></summary>
<br>

- **Proof for every card and arrow.** A small file beside your diagrams says which file, or which dated check, each one came from. A missing file, a line that doesn't exist or a vague reason stops the save.
- **Changed lines are noticed.** Every cited line has a fingerprint. When the code moves, the proof follows. When the line says something else, the card has to be read again.
- **The right copy.** Before drawing, it compares your folder with the server and warns you when it is behind or was replaced by another project.
- **Checked twice.** A script looks for crossing arrows and text that doesn't fit. Then Claude looks at the picture.
- **Updates stay small.** The script behind each drawing is kept, so an update changes only what is no longer true. Changed comments and blank lines don't count as changes in most languages.
- **Your edits are safe.** What you moved, wrote or recoloured by hand is carried into the next version. When an edit no longer fits, Cerebro asks. Old versions go to `_Archive`, and the last one comes back when you ask.
- **One click to the code.** When the project is on GitHub, a card opens the exact lines it came from.
</details>

<details>
<summary><b>What it never does</b></summary>
<br>

- Change your code, your hosting or your accounts. It adds a task list or a decision record to your project, or tickets to your tool, only after your yes
- Open files that hold passwords or keys
- Attack or load-test a live system
- Upload or post anything, unless you ask for a pull request comment or for tickets, and approve them
- Save or export a diagram with a key or token it recognises. An email address, a phone number or the full name of someone in the project's Git history needs your yes first. It can't recognise other people's names
</details>

**It can still be wrong.** The scripts see that a file or an answer exists, not that it proves the box. Claude judges that. For a decision that matters, open the proof and check it. The `blueprint` mode is new: it has been tried with made-up owners, not yet with a real one.

<details>
<summary><b>Which projects it knows best</b></summary>
<br>

It draws any project, because your AI reads the code. A script also counts and follows imports by itself in JavaScript, TypeScript, Python, PHP, Kotlin, Java, Go, C#, Rust, Dart, Ruby, Swift, C and C++. For other languages it says so, and your AI reads by hand. See [50 requests and the mode that fits](skills/cerebro/reference/scenarios.md). They cover apps, shops, libraries, devices, games, no-code tools and AI agents.
</details>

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
  _Cerebro/   the memory: proof, drawing scripts, findings, decisions and tickets
```

**For people without Excalidraw,** send them the one web page from `_Share`. It works offline and holds every diagram of the project. Cerebro never uploads it.

## Questions

<details>
<summary><b>I'm not a developer. Can I use it?</b></summary>
<br>

Yes, for planning. `blueprint` asks in plain words and draws what it understood. You still need someone, or an AI app, to build it.
</details>

<details>
<summary><b>Does it write the code?</b></summary>
<br>

No. It gives whoever builds it a list where every task has a check. Ask your AI app to build from that list, one step at a time.
</details>

<details>
<summary><b>Does it work with Jira, GitHub Issues or another tool?</b></summary>
<br>

Linear is the one it was made for and tried with. For any other tool, ask for the tickets as text and paste them in. The `tickets` mode is new: it has made real tickets in one project so far.
</details>

<details>
<summary><b>Is my code sent somewhere?</b></summary>
<br>

Cerebro uploads nothing by itself. Your AI app reads your code as it always does, under its own terms. A ticket holds its text and links to lines on GitHub, never the code itself, and only after your yes.
</details>

<details>
<summary><b>Something went wrong</b></summary>
<br>

| You see | Do this |
|---|---|
| "First run" or "NOT READY" | Tell Claude which folder to use, or ask it to run Cerebro's setup |
| "NO PREVIEW" | Install Edge, Chrome or Chromium. Drawings still work without it |
| Wrong project name | Ask: "rename this project in Cerebro to ..." |
| "relink ABC" | The project's address changed. Say yes, if it is the same project |
| Drawings saved in the wrong place | Ask: "change the Cerebro folder to ..." |
</details>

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

[MIT licence](LICENSE). Parts by others are listed in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
