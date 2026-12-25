"""Small tickets from findings, decisions, task lists and diagrams. It checks and remembers them. You make the calls to Linear or another tool.

python -I tickets.py                            what has no ticket yet, and where every ticket stands
python -I tickets.py draft draft.json board.json    check the drafts and keep them. Replaces the drafts nobody sent
python -I tickets.py show T3                    one draft as it will look
python -I tickets.py drop T3 "why"              the user struck it out, so it isn't suggested again
python -I tickets.py send [T1 T2]               after the user's yes: what to create, in the right order
python -I tickets.py sent T3 ENG-170 [branch]   right after each one is created
python -I tickets.py not-there T3               it was handed over, and you looked: nobody created it
python -I tickets.py paste FILE.md              all drafts as text, for a tool you can't reach
python -I tickets.py sync board.json            what commits and proof say about the tickets. Changes nothing outside
python -I tickets.py told ENG-170               after you posted the comment that sync wrote

board.json, read from the tool today: {"tool": "Linear", "read": "2026-12-25", "team": "...", "project": "...", "repo": "owner/name on the project's page",
  "labels": ["Bug"], "milestones": ["1. Stabilise"], "urgent_most": 5, "room": issues left on the plan, "headings": {"goal": "Goal"},
  "issues": [{"id": "ENG-12", "title": "...", "state": "In Review", "type": "backlog, unstarted, started, completed, canceled or duplicate",
              "priority": "high", "text": "the description, if you read it", "commits": ["of its merged pull requests"]}]}
  "chosen_by_user": true when the project names no repo or another one. All issues, the finished ones too. Without a tool: {"tool": "none"}.
draft.json: {"tasks": "docs/plans/first.md, only for R-tasks", "tickets": [{"title": "verb and visible result", "goal": "...", "done_when": ["..."], "how_to_test": "...",
  "from": ["finding:ID", "decision:05", "decision:05#2", "task:R4", "card:07 Card title", "you: what they asked (25 Dec 2026)"],
  "problem": "what is wrong today", "evidence": "src/pay.ts:40", "design_notes": "...", "priority": "urgent, high, medium or low", "priority_why": "only if it isn't the usual one",
  "label": "Bug", "milestone": "1. Stabilise", "blocked_by": [1, "ENG-12"], "blocks": ["ENG-20"], "related": ["ENG-3"], "security": false, "not_same_as": {"ENG-9": "why it is another one"}, "again": false},
  {"from": ["finding:ID"], "existing": "ENG-12"}]}
"blocked_by": 1 is the first ticket of this file. "existing" joins something to a ticket that is there already, and creates nothing.
"""
import datetime
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blueprint  # noqa: E402
import shared as s  # noqa: E402

PRIORITY = ("urgent", "high", "medium", "low")
USUAL = {"1": ("urgent", "high"), "2": ("medium",), "3": ("low",), "4": ("low",)}  # by the first character of a finding's level
TYPES = ("triage", "backlog", "unstarted", "started", "completed", "canceled", "duplicate")
OVER = ("completed", "canceled", "duplicate")
TEXTS = ("title", "goal", "how_to_test", "problem", "evidence", "design_notes", "priority", "priority_why", "label", "milestone", "existing")
MAY = {*TEXTS, "from", "done_when", "blocked_by", "blocks", "related", "security", "not_same_as", "again"}
HEADINGS = {"problem": "Problem", "goal": "Goal", "done_when": "Done when", "design_notes": "Design notes", "how_to_test": "How to test"}
WEAK = set("improve enhance optimize optimise handle various misc miscellaneous investigate look explore consider clean tidy polish work revisit".split())
SMALL = set("a an and the of for to in on at by from with without or is are be it its that this when before after every each all not no new".split())
ID = re.compile(r"[A-Z][A-Z0-9]{0,9}-\d+|#\d+")
MOST, LONG = 20, 350  # tickets in one table somebody really reads, words in one ticket


def today():
    return f"{datetime.date.today():%Y-%m-%d}"


def mark(code, t):
    """Stands in every ticket, so a ticket whose number was never written down is still found."""
    return f"Cerebro {code}-{t}"


def names(title):
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"\w+", title.lower())} - SMALL


def alike(a, b):
    a, b = names(a), names(b)
    both = len(a & b)
    return both >= 2 and (both / len(a | b) >= .5 or both >= 3 and both / min(len(a), len(b)) >= .75)


def mentions(ident):
    return re.compile(rf"(?<![\w/]){re.escape(ident)}(?!\w)" if ident[0] == "#" else rf"(?<![a-z0-9]){re.escape(ident)}(?![a-z0-9])", re.I)


class Sources:
    """Everything a ticket can come from, and what is known about it today."""

    def __init__(self, code, note, root, tasks=""):
        self.code, self.note, self.root, self.tasks = code, note, root, tasks
        self.book, self.decided = s.findings(code), s.decisions(code)
        self.moved = s.moved_findings(root, code, self.book)
        self.jobs = {}
        if tasks and (root / tasks).is_file():
            self.jobs = {j["n"]: j for j in blueprint.read_list((root / tasks).read_text(encoding="utf-8-sig"))["jobs"]}

    def split(self, name):
        """decision:05 stands for all its checks that are not done. Returns names, or a reason why not."""
        kind, _, rest = name.partition(":")
        rest = rest.strip()
        if kind == "finding":
            f = self.book["findings"].get(rest)
            if not f:
                return f"there is no finding called {rest}"
            if f["status"] != "open":
                return f"the finding {rest} is {f['status']}: {f['why']}"
            if rest in self.moved:
                return f"{', '.join(self.moved[rest])} changed since {rest} was found. Read it: is it fixed? Then findings.py fixed. If not, save the finding again with the lines of today"
            return [name]
        if kind == "decision":
            n, _, k = rest.partition("#")
            d = self.decided.get(n)
            if not d or d["status"] == "open":
                return f"nothing was chosen under {self.code}-{n}"
            all_ = [f"decision:{n}#{i}" for i in range(1, len(d["checks"]) + 1)]
            if k and f"decision:{n}#{k}" not in all_:
                return f"{self.code}-{n} has no check {k}"
            left = [x for x in ([f"decision:{n}#{k}"] if k else all_) if not self.done(x)[0]]
            return left or f"everything in {rest} is built already"
        if kind == "task":
            j = self.jobs.get(rest.lstrip("Rr"))
            if not j:
                return f"there is no task {rest}" + ("" if self.jobs else ". Name the list in 'tasks', from the project's folder")
            return f"{rest} is ticked already" if j["done"] else ["task:" + j["text"]]  # numbers change with the plan, words don't
        if kind == "card":
            n, _, title = rest.partition(" ")
            proof = s.NOTES / f"{self.code} proof" / f"{self.code}-{n}.md"
            if n not in self.note["diagrams"] or not proof.is_file():
                return f"there is no diagram {self.code}-{n}"
            return [f"card:{n} {s.flat(title)}"] if s.flat(title) in s.read_proof(proof.read_text(encoding="utf-8")) else f"{self.code}-{n} has no card '{title}'"
        if kind == "you":
            return [name] if s.DATE.search(rest) and not s.no_day(rest) and len(s.DATE.sub(" ", rest).split()) >= 3 else "'you:' needs what they asked, and the day"
        return f"'{name}' is not a source. It starts with finding:, decision:, task:, card: or you:"

    def words(self, name):
        """What it says today. When this changes later, its ticket may be about something else."""
        kind, _, rest = name.partition(":")
        if kind == "finding" and (f := self.book["findings"].get(rest)):
            return f["title"]
        if kind == "decision":
            n, _, k = rest.partition("#")
            checks = self.decided.get(n, {}).get("checks", [])
            return checks[int(k) - 1] if int(k) <= len(checks) else ""
        return rest if kind in ("task", "card", "you") else ""

    def done(self, name):
        """(is it done: True, False, or None when no script can know, its proof)"""
        kind, _, rest = name.partition(":")
        if kind == "finding":
            f = self.book["findings"].get(rest, {})
            return f.get("status") == "fixed", f.get("why", "")
        if kind == "decision":
            n, _, k = rest.partition("#")
            hit = next((x for x in (self.decided.get(n, {}).get("checked") or {}).get("results", []) if str(x["check"]) == k), {})
            return hit.get("state") == "done", hit.get("proof", "")
        if kind == "task":
            job = next((j for j in self.jobs.values() if j["text"] == rest), None)
            return (job["done"], "ticked in " + self.tasks) if job else (None, "")
        return None, ""

    def open(self):
        out = [(f"finding:{i}", f"[{f['level'][2:]}] {f['title']}") for i, f in sorted(self.book["findings"].items(), key=lambda p: (p[1]["level"], p[0])) if f["status"] == "open"]
        for n, d in sorted(self.decided.items()):
            if d["status"] == "chosen":
                out += [(x, c) for k, c in enumerate(d["checks"], 1) if not self.done(x := f"decision:{n}#{k}")[0]]
        return out + [(f"task:{j['text']}", f"R{j['n']}") for j in self.jobs.values() if not j["done"]]


def wrong_board(b, root, repo, place):
    if not isinstance(b, dict) or not isinstance(b.get("tool"), str) or not b["tool"].strip():
        return ["the board needs its tool. Without one: {\"tool\": \"none\"}"]
    if b["tool"] == "none":
        return []
    wrong = []
    if b.get("read") != today():
        wrong.append(f"the board was read on {b.get('read')}. Read it again today, or you create what is there already")
    wrong += [f"the board needs its {k}" for k in ("team", "project") if not isinstance(b.get(k), str) or not b[k].strip()]
    wrong += [f"the board's {k} must be a list of names" for k in ("labels", "milestones") if not isinstance(b.get(k, []), list) or not all(isinstance(x, str) for x in b.get(k, []))]
    wrong += [f"the board's {k} must be a number" for k in ("urgent_most", "room") if b.get(k) is not None and type(b[k]) is not int]
    if not isinstance(b.get("headings", {}), dict) or set(b.get("headings", {})) - set(HEADINGS) or not all(isinstance(x, str) and x.strip() for x in b.get("headings", {}).values()):
        wrong.append(f"the board's headings can rename: {', '.join(HEADINGS)}")
    if not isinstance(b.get("issues"), list):
        return wrong + ["the board needs its issues, or an empty list"]
    for n, i in enumerate(b["issues"], 1):
        if not isinstance(i, dict) or not isinstance(i.get("id"), str) or not ID.fullmatch(i["id"]) or not isinstance(i.get("title"), str) or i.get("type") not in TYPES:
            wrong.append(f"issue {n} of the board needs id, title and type ({', '.join(TYPES)})")
        elif not isinstance(i.get("text") or "", str) or not isinstance(i.get("commits", []), list):
            wrong.append(f"{i['id']}: text is a text, commits is a list")
    if not wrong and len({i["id"] for i in b["issues"]}) < len(b["issues"]):
        wrong.append("an issue is on the board twice")
    known = place.get("project") == b.get("project") and place.get("team") == b.get("team")
    theirs = re.sub(r"^(https?://)?(www\.)?github\.com/|\.git$", "", str(b.get("repo") or "").strip().rstrip("/")).lower()
    if not known and not b.get("chosen_by_user") and (not theirs or theirs != repo):
        wrong.append(f"the project '{b.get('project')}' " + (f"belongs to {theirs}, and this is {repo or root.name}" if theirs else "doesn't say which repository it is for") + ". Ask the user where these tickets go, then set chosen_by_user")
    return wrong


def recover(code, book, board):
    """Tickets that were created and never written down, found by their mark."""
    for i in board.get("issues", []):
        for t in re.findall(rf"{re.escape(mark(code, ''))}(T\d+)\b", i.get("text") or ""):
            x = book["tickets"].get(t)
            if x and x["status"] == "draft":
                x |= {"status": "sent", "id": i["id"], "date": today()}
                x.pop("handed", None)
                print(f"Found: {t} is {i['id']}. It was created and not written down.")
            elif not x and not any(y.get("id") == i["id"] for y in book["tickets"].values()):
                print(f"LOOK: {i['id']} says it is {code}-{t}, and the notes don't know it. Join it with \"existing\", so nothing is made twice.")


def wrong_ticket(n, t, src, board, book, taken, root):
    """What is wrong with one draft, and its sources written out in full."""
    say, wrong = f"ticket {n}", []
    if not isinstance(t, dict):
        return [f"{say} is not an object"], []
    if extra := set(t) - MAY:
        wrong.append(f"{say}: unknown {', '.join(sorted(extra))}")
    wrong += [f"{say}: {k} must be text" for k in TEXTS if not isinstance(t.get(k, ""), str)]
    wrong += [f"{say}: {k} must be a list" for k in ("from", "done_when", "blocked_by", "blocks", "related") if not isinstance(t.get(k, []), list)]
    wrong += [f"{say}: {k} is true or false" for k in ("security", "again") if not isinstance(t.get(k, False), bool)]
    if not isinstance(t.get("not_same_as", {}), dict):
        wrong.append(f"{say}: not_same_as is an object")
    if wrong:
        return wrong, []
    came, issues = [], {i["id"]: i for i in board.get("issues", [])}
    for x in t.get("from", []):
        got = src.split(x) if isinstance(x, str) else "a source is text"
        if isinstance(got, str):
            wrong.append(f"{say}: {got}")
            continue
        for y in got:
            if y in taken:
                other = taken[y]
                if other["status"] == "dropped":
                    if not t.get("again"):
                        wrong.append(f"{say}: the user left this out on {other['date']}: {other['why']}. Do they want it now? Then \"again\": true")
                        continue
                else:
                    wrong.append(f"{say}: {y[:80]} has a ticket already, {other.get('id') or 'earlier in this file'}")
                    continue
            came.append(y)
    if not t.get("from"):
        wrong.append(f"{say} comes from nothing. Name the finding, the decision, the task, the card or what the user asked")
    if t.get("existing"):
        if t["existing"] not in issues:
            wrong.append(f"{say}: {t['existing']} is not on the board")
        if more := set(t) - {"from", "existing", "again"}:
            wrong.append(f"{say}: 'existing' only joins. Leave out {', '.join(sorted(more))}")
        return wrong, came

    title, bare = t.get("title", "").strip(), re.sub(r"^\[[^\]]*\]\s*", "", t.get("title", "").strip())
    first = (bare.lower().split() or [""])[0]
    if not 3 <= len(bare.split()) or len(title) > 90:
        wrong.append(f"{say}: a title is a verb and what can be seen after it, at most 90 characters")
    elif first in WEAK:
        wrong.append(f"{say}: '{first.capitalize()}' has no end. Say what is different when it is done")
    wrong += [f"{say} has no {k}" for k in ("goal", "how_to_test") if blueprint.vague(t.get(k, ""))]
    small = [x for x in came if x.startswith("finding:") and src.book["findings"][x[8:]]["level"][0] == "4"]
    shared = small and len(small) == len(came)
    does, most = t.get("done_when", []), 15 if shared else 7
    if not does or len(does) > most:
        wrong.append(f"{say} needs 1 to {most} things under done_when" + (". More is more than one pull request: split it" if does else ""))
    for x in does:
        if not isinstance(x, str) or len(x.split()) < 3:
            wrong.append(f"{say}: each done_when is one sentence")
        elif why := blueprint.empty_check(x, title):
            wrong.append(f"{say}: '{x[:60]}' {why}")
    if len(" ".join([title, *(t.get(k, "") for k in ("goal", "problem", "design_notes", "how_to_test")), *map(str, does)]).split()) > LONG:
        wrong.append(f"{say} has more than {LONG} words. Split it, or point to the diagram")

    proof = t.get("evidence", "")
    if proof:
        if s.OPEN.match(proof):
            wrong.append(f"{say}: evidence is what you saw. What isn't sure goes in the problem, in words")
        elif why := s.weak(proof, root):
            wrong.append(f"{say}, evidence: {why}")
        if not t.get("problem", "").strip():
            wrong.append(f"{say}: say in 'problem' what these lines do wrong")
    elif any(x.startswith("finding:") for x in came) and not t.get("security"):
        wrong.append(f"{say} comes from a finding, so it needs its evidence")
    if any(x.startswith("card:") and src.note["diagrams"][x[5:].split()[0]]["mode"] == "security" for x in came) and not t.get("security"):
        wrong.append(f"{say} comes from a security diagram. Set security to true, and write in general words")
    if t.get("security"):
        said = " ".join([title, proof, *(t.get(k, "") for k in ("goal", "problem", "design_notes", "how_to_test")), *map(str, does)])
        if s.cited(said, root)[0]:
            wrong.append(f"{say} is about security, so it names no file and no line. Tickets get shared: name the folder, and tell the user the rest")

    want = {p for x in came if x.startswith("finding:") for p in USUAL[src.book["findings"][x[8:]]["level"][0]]}
    if t.get("priority") not in PRIORITY:
        wrong.append(f"{say}: priority is one of {', '.join(PRIORITY)}")
    elif want:
        need = min(want, key=PRIORITY.index)
        fits = USUAL["1"] if need == "urgent" else (need,)
        if t["priority"] not in fits and len(t.get("priority_why", "").split()) < 3:
            wrong.append(f"{say}: a finding like this is {' or '.join(fits)}. Another priority needs priority_why")
    for key, all_ in (("label", board.get("labels")), ("milestone", board.get("milestones"))):
        if all_ and t.get(key) not in all_ and not (key == "milestone" and t.get(key) == "none"):
            wrong.append(f"{say}: {key} is one of {', '.join(all_)}" + (", or none" if key == "milestone" else ""))

    if board["tool"] != "none":
        for i in issues.values():
            if alike(bare, i["title"]) and len(str(t.get("not_same_as", {}).get(i["id"], "")).split()) < 3:
                wrong.append(f"{say} looks like {i['id']} '{i['title']}' ({i.get('state') or i['type']}). The same? Use \"existing\". Another one? Say why in not_same_as")
        wrong += [f"{say}: {x} is not on the board" for x in [*t.get("related", []), *t.get("blocks", [])] if x not in issues]
        wrong += [f"{say}: {x} can't both wait and be waited for" for x in t.get("blocks", []) if x in t.get("blocked_by", [])]
    return wrong, came


def in_order(ts):
    """Each ticket after those it waits for. What is left over waits in a circle."""
    out, left = [], dict(ts)
    while ready := [t for t, x in left.items() if not any(b in left for b in x.get("blocked_by", []))]:
        out += ready
        for t in ready:
            del left[t]
    return out, list(left)


def body(code, t, x, root, headings):
    h, out = HEADINGS | (headings or {}), []
    if x.get("problem"):
        lines = [x["problem"]]
        if x.get("evidence") and not x.get("security"):
            link, files = s.code_links(root), s.cited(x["evidence"], root)[0]
            for f in files:
                for a, b in s.spans(x["evidence"], f) or [(None, None)]:
                    b = b if b != a else None
                    name = f"`{f}" + (f":{a}" if a else "") + (f"-{b}" if b else "") + "`"
                    url = link and link(f, a, b)
                    lines.append(f"- [{name}]({url})" if url else f"- {name}")
            if not files:
                lines.append(f"- {x['evidence']}")
        out.append(f"## {h['problem']}\n\n{lines[0]}" + ("\n\n" + "\n".join(lines[1:]) if lines[1:] else ""))
    if x.get("security"):
        out.append("Details stay out of this ticket on purpose. Ask whoever wrote it.")
    out.append(f"## {h['goal']}\n\n{x['goal']}")
    out.append(f"## {h['done_when']}\n\n" + "\n".join(f"- [ ] {d}" for d in x["done_when"]))
    if x.get("design_notes"):
        out.append(f"## {h['design_notes']}\n\n{x['design_notes']}")
    out.append(f"## {h['how_to_test']}\n\n{x['how_to_test']}")
    places = dict.fromkeys(f"diagram {code}-{r[5:].split()[0]}" if r.startswith("card:") else f"decision {code}-{r[9:].split('#')[0]}" if r.startswith("decision:") else r.split(":")[0] if not r.startswith("you:") else "a request" for r in x["from"])
    return "\n\n".join([*out, f"---\n\n{mark(code, t)}, from {', '.join(places)}"])


def table(ts):
    print("| | Title | Priority | Label | Milestone | Waits for | Blocks | From |\n|---|---|---|---|---|---|---|---|")
    for t, x in ts.items():
        print(f"| {t} | {x['title'].replace('|', '/')} | {x['priority']} | {x.get('label') or '-'} | {x.get('milestone') or '-'} | {', '.join(x['blocked_by']) or '-'} | {', '.join(x['blocks']) or '-'} | {', '.join(dict.fromkeys(r.split(':')[0] + ('' if r[:4] in ('task', 'you:') else ' ' + r.split(':', 1)[1][:40]) for r in x['from'])).replace('|', '/')} |")


def git_says(root, ident, more=()):
    """(commits in the main branch, how many wait outside it) that name this ticket, in their message or their branch."""
    main = next((b for b in ("refs/remotes/origin/HEAD", "refs/remotes/origin/main", "refs/remotes/origin/master", "refs/heads/main", "refs/heads/master") if s.git("rev-parse", "--verify", "--quiet", b, cwd=root)), "HEAD")
    named, inside, outside = mentions(ident), [], set()
    log = lambda *a: [c.strip().split("\x01") for c in s.git("log", "--format=%H%x01%s%x01%b%x02", *a, cwd=root).split("\x02") if "\x01" in c]  # noqa: E731
    for sha, subject, text in log(main, "-n", "5000"):
        if named.search(subject + "\n" + text) or any(sha.startswith(str(c).lower()) for c in more if len(str(c)) >= 7):
            inside.append((sha.strip(), subject))
    outside |= {sha.strip() for sha, subject, text in log("--all", "--not", main, "-n", "2000") if named.search(subject + "\n" + text)}
    for ref in s.git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes", cwd=root).splitlines():
        if named.search(ref):
            outside |= set(s.git("rev-list", ref, "--not", main, cwd=root).split())
    return inside, len(outside)


def sync(code, book, board, src, root, people):
    issues, link = {i["id"]: i for i in board.get("issues", [])}, s.code_links(root)
    quiet = 0
    for t, x in book["tickets"].items():
        if x["status"] != "sent":
            continue
        i, say = issues.get(x["id"]), []
        if not i:
            print(f"{x['id']} {x['title']}\n  LOOK: not on the board. Was it deleted, moved, or did you read only a part?")
            continue
        x |= {"state": i.get("state") or i["type"], "title": i["title"]}
        inside, outside = git_says(root, x["id"], i.get("commits", []))
        proofs = {r: src.done(r) for r in x["from"]}
        accepted = [r for r in x["from"] if r.startswith("finding:") and src.book["findings"].get(r[8:], {}).get("status") == "accepted"]
        open_ = [r for r, (d, _) in proofs.items() if d is False and r not in accepted]
        unknown = [r for r, (d, _) in proofs.items() if d is None]
        told, tell, lines = set(x.get("told", [])), [], []
        for sha, subject in inside:
            if sha not in told:
                tell.append(sha)
                url = f"https://github.com/{link.repo}/commit/{sha}" if link else ""
                clean = "" if x.get("security") or s.private(subject, people) else " " + subject
                lines.append("- In the main branch: " + (f"[`{sha[:7]}`]({url})" if url else f"`{sha[:7]}`") + clean)
        for r, (d, why) in proofs.items():
            if d and f"{r} {why}" not in told:
                tell.append(f"{r} {why}")
                lines.append("- Proven: " + ("the weak point is closed" if x.get("security") or s.private(why, people) else f"{src.words(r)} ({why})"))
        x.pop("telling", None)
        if lines:
            x["telling"] = tell
            say.append("COMMENT, ready to post. Then: tickets.py told " + x["id"] + "\n" + "\n".join("    " + q for q in [f"Cerebro, {today()}", *lines]))
        if changed := [r for r, was in x.get("words", {}).items() if src.words(r) and src.words(r) != was]:
            say.append(f"LOOK: {', '.join(changed)} says something else now. Is the ticket still right?")
        if i["type"] == "completed" and open_:
            say.append(f"DONE THERE, NOT PROVEN HERE: {', '.join(open_)}. Read the code, then findings.py fixed or decisions.py check. Not fixed? Tell the user")
        elif i["type"] in ("canceled", "duplicate") and open_:
            say.append(f"CLOSED WITHOUT THE WORK: {', '.join(open_)} is still open. Ask the user: accept it, or open the ticket again?")
        elif i["type"] not in OVER:
            if accepted and len(accepted) == len(x["from"]):
                say.append("NOT NEEDED: the user accepted this weak point. Ask if the ticket can be cancelled")
            elif not open_ and not unknown:
                say.append("LOOKS DONE: everything it came from is proven. Ask the user before you move it. Only they know if it is live")
            elif inside and open_:
                say.append(f"MERGED, NOT PROVEN: {', '.join(open_)}. Read the lines, then findings.py fixed or decisions.py check, and sync again")
            elif inside:
                say.append("MERGED: go through its 'done when' yourself, and tell the user what holds")
            elif outside:
                say.append(f"In work: {outside} commit{'s' * (outside > 1)} not in the main branch yet")
        if say:
            print(f"{x['id']} {x['title']} ({x['state']})\n" + "\n".join("  " + q for q in say))
        else:
            quiet += 1
    print(f"{quiet} ticket{'s' * (quiet != 1)} with nothing new")


def read(path):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"NOT SAVED: can't read {path}: {e}")


def refuse(wrong):
    if wrong:
        sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in list(dict.fromkeys(wrong))[:25]))


def main():
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    args, path = sys.argv[1:], s.NOTES / f"{code} tickets.json"
    if args and args[0] != "show":
        s.my_turn()
    book = s.load(path, {"place": {}, "next": 1, "tasks": "", "tickets": {}})
    ts, people = book["tickets"], s.people(root, known[code]["name"])
    save = lambda: s.write(path, json.dumps(book, ensure_ascii=False, indent=1) + "\n")  # noqa: E731
    drafts = lambda: {t: x for t, x in ts.items() if x["status"] == "draft"}  # noqa: E731
    what, rest = (args or [""])[0], args[1:]

    def pick(word, *states):
        t = next((t for t, x in ts.items() if word in (t, x.get("id"))), None)
        if not t or ts[t]["status"] not in states:
            sys.exit(f"STOP: {word} is " + (f"{ts[t]['status']}, not {' or '.join(states)}" if t else "not a ticket here"))
        return t

    if what == "draft" and len(rest) == 2:
        given, board = read(rest[0]), read(rest[1])
        if not isinstance(given, dict) or not isinstance(given.get("tickets"), list) or not given["tickets"] or not isinstance(given.get("tasks", ""), str):
            sys.exit("NOT SAVED: the file must hold an object with a list called tickets")
        refuse(wrong_board(board, root, repo, book["place"]))
        recover(code, book, board)
        save()  # what was found stays found, whatever happens to the drafts
        if lost := [t for t, x in drafts().items() if x.get("handed")]:
            sys.exit(f"NOT SAVED: {', '.join(lost)} went out to be created, and nobody wrote down what came of it. Look for '{mark(code, lost[0])}' there. Found: tickets.py sent. Not there: tickets.py not-there")
        src = Sources(code, known[code], root, given.get("tasks") or book["tasks"])
        before = drafts()
        taken = {r: x for x in ts.values() if x["status"] != "draft" for r in x["from"]}
        wrong, came, new = [], [], given["tickets"]
        for n, t in enumerate(new, 1):
            bad, got = wrong_ticket(n, t, src, board, book, taken, root)
            wrong += bad
            came.append(got)
            taken |= {r: {"status": "draft"} for r in got}
        fresh = [t for t in new if isinstance(t, dict) and not t.get("existing")]
        if not wrong:
            small = [n for n, (t, got) in enumerate(zip(new, came), 1) if not t.get("existing") and got and all(r.startswith("finding:") and src.book["findings"][r[8:]]["level"][0] == "4" for r in got)]
            wrong += [f"tickets {', '.join(map(str, small))} only hold what is 'just note it'. Put them in one ticket"] * (len(small) > 1)
            wrong += [f"tickets {a} and {b} look the same" for a, x in enumerate(new, 1) for b, y in enumerate(new, 1) if a < b and x.get("title") and y.get("title") and s.flat(x["title"]) == s.flat(y["title"])]
        if len(fresh) > MOST:
            wrong.append(f"{len(fresh)} tickets are too many to read before a yes. At most {MOST} at a time, the most important first")
        if type(board.get("room")) is int and len(fresh) > board["room"]:
            wrong.append(f"the plan has room for {board['room']} more issues, and these are {len(fresh)}. Merge some, or ask the user what to archive")
        urgent = sum(i.get("priority", "").lower() == "urgent" and i["type"] not in OVER for i in board.get("issues", []) if isinstance(i.get("priority", ""), str))
        now = sum(t.get("priority") == "urgent" for t in fresh)
        if now and board["tool"] != "none" and urgent + now > board.get("urgent_most", 5):
            wrong.append(f"{urgent} open issues are urgent already, so {now} more is over {board.get('urgent_most', 5)}. Make some high, or ask which one can wait")
        wrong += [f"the file shows {x}" for x in s.private(json.dumps(given, ensure_ascii=False), people)]
        refuse(wrong)

        same, number = {frozenset(x["from"]): t for t, x in before.items()}, []
        for got in came:  # a draft keeps its number when you change its words
            t = same.pop(frozenset(got), None)
            if not t:
                t, book["next"] = f"T{book['next']}", book["next"] + 1
            number.append(t)
        ids, made = {i["id"] for i in board.get("issues", [])} | {x["id"] for x in ts.values() if x.get("id")}, {}
        titles = {i["id"]: i["title"] for i in board.get("issues", [])}
        for n, (t, got, k) in enumerate(zip(new, came, number), 1):
            waits = []
            for b in t.get("blocked_by", []):
                if type(b) is int and 1 <= b <= len(new) and b != n:
                    waits.append(new[b - 1].get("existing") or number[b - 1])
                elif isinstance(b, str) and b in ids:
                    waits.append(b)
                else:
                    wrong.append(f"ticket {n}: it can't wait for {b}. Give the number of a ticket in this file, or an issue of the board")
            made[k] = {"status": "sent", "id": t["existing"], "title": titles[t["existing"]]} if t.get("existing") else {
                "status": "draft", **{q: t[q].strip() for q in TEXTS if t.get(q, "").strip()}, "done_when": t["done_when"], "blocked_by": waits, "related": t.get("related", []), "blocks": t.get("blocks", []), "security": t.get("security", False)}
            made[k] |= {"from": got, "words": {r: src.words(r) for r in got}, "date": today()}
        circle = in_order({k: x for k, x in made.items() if x["status"] == "draft"})[1]
        wrong += [f"{', '.join(made[k]['title'] for k in circle)}: they wait for each other"] * bool(circle)
        refuse(wrong)
        again = {r for got in came for r in got}
        for t in [t for t, x in ts.items() if x["status"] == "draft"]:
            del ts[t]
        for x in ts.values():
            if x["status"] == "dropped":
                x["from"] = [r for r in x["from"] if r not in again]
        ts |= made
        book["tasks"] = src.tasks
        book["place"] = {k: board[k] for k in ("tool", "team", "project", "headings", "labels", "milestones") if board.get(k)}
        save()
        joined = {t: x for t, x in made.items() if x["status"] == "sent"}
        print(f"{len(made) - len(joined)} drafts for " + (f"{board['tool']}, team {board['team']}, project {board['project']}" if board["tool"] != "none" else "a file") + ". Nothing is created yet.\n")
        table(drafts())
        for t, x in joined.items():
            print(f"Joined to {x['id']}: {', '.join(x['from'])}")
        print("\nShow the user this table. After their yes: tickets.py send")
    elif what == "show" and len(rest) == 1:
        x = ts[t := pick(rest[0], "draft")]
        print(f"# {x['title']}\n\n{body(code, t, x, root, book['place'].get('headings'))}")
    elif what == "drop" and len(rest) == 2 and rest[1].strip():
        t = pick(rest[0], "draft")
        if leak := s.private(rest[1], people):
            sys.exit(f"NOT SAVED: the text shows {leak[0]}")
        if ts[t].get("handed"):
            sys.exit(f"STOP: {t} went out to be created. Look first: tickets.py sent, or not-there")
        ts[t] |= {"status": "dropped", "why": rest[1], "date": today()}
        for k, x in drafts().items():
            if t in x["blocked_by"]:
                x["blocked_by"].remove(t)
                print(f"LOOK: {k} waited for {t}. Does it still make sense alone?")
        save()
        print(f"Left out: {ts[t]['title']}")
    elif what == "send":
        if book["place"].get("tool", "none") == "none":
            sys.exit("STOP: there is no tool to send to. Use: tickets.py paste FILE.md")
        chosen = [pick(t, "draft") for t in rest] or list(drafts())
        if not chosen:
            sys.exit("STOP: there are no drafts.")
        if out := [t for t in chosen if ts[t].get("handed")]:
            sys.exit(f"STOP: {', '.join(out)} went out before. Look for '{mark(code, out[0])}' in {book['place']['tool']}. Found: tickets.py sent. Not there: tickets.py not-there. Else it is made twice")
        if early := [f"{t} waits for {b}" for t in chosen for b in ts[t]["blocked_by"] if b in ts and ts[b]["status"] == "draft" and b not in chosen]:
            sys.exit(f"STOP: {', '.join(early)}, which isn't chosen. Send both, or draft it again without")
        src = Sources(code, known[code], root, book["tasks"])
        for t in chosen:  # days can pass between the table and the yes
            for r in ts[t]["from"]:
                name = r if not r.startswith("task:") else next((f"task:R{n}" for n, j in src.jobs.items() if "task:" + j["text"] == r), r)
                if isinstance(why := src.split(name), str):
                    sys.exit(f"STOP: {t}: {why}. Draft again")
        p = book["place"]
        print(f"Create these in {p['tool']}, team {p['team']}, project {p['project']}, in this order and in the state for new work (backlog).\nWrite each one down before you create the next: tickets.py sent T1 ID [branch]")
        for t in in_order({t: ts[t] for t in chosen})[0]:
            x = ts[t]
            ts[t]["handed"] = today()
            waits = [ts[b].get("id") or f"the one you get for {b}" if b in ts else b for b in x["blocked_by"]]
            print(f"\n===== {t}\nTitle: {x['title']}\nPriority: {x['priority']}\nLabel: {x.get('label', '-')}\nMilestone: {x.get('milestone', '-')}\nBlocked by: {', '.join(waits) or '-'}\nBlocks: {', '.join(x['blocks']) or '-'}\nRelated to: {', '.join(x['related']) or '-'}\n----- description\n{body(code, t, x, root, p.get('headings'))}")
        save()
    elif what == "sent" and len(rest) in (2, 3):
        t = pick(rest[0], "draft")
        if not ID.fullmatch(rest[1]):
            sys.exit("NOT SAVED: the second word is the ticket's own number, such as ENG-170")
        if other := next((k for k, x in ts.items() if x.get("id") == rest[1]), None):
            sys.exit(f"NOT SAVED: {rest[1]} is {other} already")
        ts[t].pop("handed", None)
        ts[t] |= {"status": "sent", "id": rest[1], "date": today()} | ({"branch": rest[2]} if rest[2:] else {})
        for x in ts.values():
            x["blocked_by"] = [rest[1] if b == t else b for b in x.get("blocked_by", [])]
        save()
        left = len(drafts())
        print(f"{t} is {rest[1]}. {left} draft{'s' * (left != 1)} left")
    elif what == "not-there" and len(rest) == 1:
        ts[pick(rest[0], "draft")].pop("handed", None)
        save()
        print(f"{rest[0]} is a draft again")
    elif what == "paste" and len(rest) == 1:
        to = pathlib.Path(rest[0])
        if to.exists():
            sys.exit(f"NOT WRITTEN: {to} is there already. Choose another name")
        if not drafts():
            sys.exit("NOT WRITTEN: there are no drafts.")
        s.write(to, "\n\n\n".join(f"# {t}. {ts[t]['title']}\n\nPriority: {ts[t]['priority']}. Label: {ts[t].get('label', '-')}. Waits for: {', '.join(ts[t]['blocked_by']) or 'nothing'}\n\n{body(code, t, ts[t], root, book['place'].get('headings'))}" for t in in_order(drafts())[0]) + "\n")
        print(f"Written: {to}, {len(drafts())} tickets. Got their numbers? tickets.py sent T1 ID")
    elif what == "sync" and len(rest) == 1:
        board = read(rest[0])
        refuse(wrong_board(board, root, repo, book["place"]) or ["there is nothing to compare without a tool"] * (board["tool"] == "none"))
        recover(code, book, board)
        sync(code, book, board, Sources(code, known[code], root, book["tasks"]), root, people)
        book["synced"] = today()
        save()
    elif what == "told" and len(rest) == 1:
        x = ts[pick(rest[0], "sent")]
        if not x.get("telling"):
            sys.exit(f"STOP: sync wrote no comment for {rest[0]}")
        x["told"] = [*x.get("told", []), *x.pop("telling")]
        save()
        print(f"Remembered for {x['id']}")
    elif args:
        sys.exit('Use: tickets.py | draft FILE BOARD | show T3 | drop T3 "why" | send [T1 T2] | sent T3 ID [branch] | not-there T3 | paste FILE.md | sync BOARD | told ID')
    else:
        src = Sources(code, known[code], root, book["tasks"])
        has = {r: x for x in ts.values() for r in x["from"]}
        print(f"{code} tickets" + (f", in {book['place']['tool']}, project {book['place']['project']}" if book["place"].get("project") else ""))
        print("No ticket yet:")
        rows = [(r, t) for r, t in src.open() if r not in has]
        for r, text in rows:
            print(f"  {r}" + ("" if r.startswith("task:") else f" | {text}") + ("\n      LOOK AGAIN first: its lines changed" if r[8:] in src.moved and r.startswith("finding:") else ""))
        if not rows:
            print("  nothing")
        for state in ("draft", "sent", "dropped"):
            for t, x in ts.items():
                if x["status"] == state:
                    print(f"  {state}: {t} " + (f"{x['id']} ({x.get('state', 'not looked at since')}) " if state == "sent" else "") + x["title"] + (f" | {x['why']}" if state == "dropped" else "") + (" | went out, not written down" if x.get("handed") else ""))
        if any(x["status"] == "sent" for x in ts.values()):
            print(f"Last compared with the tool: {book.get('synced', 'never')}")


if __name__ == "__main__":
    main()
