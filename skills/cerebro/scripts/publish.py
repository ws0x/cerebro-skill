"""Draw, check and save a diagram as CODE-NN - Project - Purpose.excalidraw. The only way Cerebro writes to the diagrams folder.

python -I publish.py ABC 05 "Login Journey" lifecycle ABC-05.py ABC-05.md

It runs the drawing script itself, so the script kept for the next update always makes the saved picture.
A new number makes a new diagram. A used number updates that diagram and keeps the old one in _Archive.
--replace: the number is used by another diagram, and the user wants this one there instead.
--read-again: you read the changed lines behind the cards it names, and the cards are still right.
Edits the user made by hand are carried into the new version. Refuses when the layout check fails, a card or arrow
has no real proof, something private shows, or a hand edit no longer fits. Only after the user agreed: --over-my-edits to lose their edits,
--allow "exact text" to show one phone number, address or name.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import carry  # noqa: E402
import draw  # noqa: E402
import facts  # noqa: E402
import leads  # noqa: E402
import share  # noqa: E402
import shared as s  # noqa: E402

sys.path.insert(0, str(s.KIT))
import kit  # noqa: E402

flat = s.flat
HOME = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|(?<![\w.)\]-])/(?:home|Users)/\w")


def parts(elements, mode=""):
    """The cards {title: dashed?}, the arrows between two things [(from, to, dashed?)], titles used twice, and arrows with a loose end."""
    boxes = s.boxes(elements)
    cards, name, twice = {}, {}, []
    for e in elements:
        if e["type"] != "text":
            continue
        if e.get("containerId"):
            name[e["containerId"]] = flat(e["text"])
        elif e["fontSize"] == 18 and (hit := [boxes[g] for g in e["groupIds"] if g in boxes]):
            title = s.title(e)
            twice += [title] if title in cards else []
            # a design may argue on a solid red card: a weakness is a reason, not a part
            cards[title] = hit[0]["strokeStyle"] == "dashed" or mode in s.PLANS and hit[0]["backgroundColor"] == "#ffc9c9"
            name[hit[0]["id"]] = title
    arrows, loose = [], 0
    for e in (e for e in elements if e["type"] == "arrow"):
        a, b = (name.get((e.get(k) or {}).get("elementId")) for k in ("startBinding", "endBinding"))
        loose += not (a and b)
        arrows += [(a, b, e["strokeStyle"] == "dashed")] if a and b else []
    return cards, arrows, twice, loose


def links(elements, proof, root):
    """Make each card open the exact lines on GitHub. Only for files that are there in just this form."""
    if not (link := s.code_links(root)):
        return None
    boxes = s.boxes(elements)
    made = 0
    for e in elements:
        box = next((boxes[g] for g in e["groupIds"] if g in boxes), None) if e["type"] == "text" and e["fontSize"] == 18 else None
        if not box or s.OPEN.match(line := proof.get(s.title(e), "")):
            continue
        if files := [f for f in s.cited(line, root)[0] if link(f)]:
            at = re.search(re.escape(files[0]) + r"`?(?::(\d+)(?:-(\d+))?|\s+lines?\s+(\d+)(?:\s*(?:-|to)\s*(\d+))?)", line)
            a, b = (at.group(1) or at.group(3), at.group(2) or at.group(4)) if at else (None, None)
            box["link"] = link(files[0], a, b)
            made += 1
    return made


def unproved(elements, proof, root, mode):
    """What the proof file does not cover, and proof lines that prove nothing in the drawing."""
    cards, arrows, twice, loose = parts(elements, mode)
    bad = {title: why for title, p in proof.items() if (why := s.weak(p, root, {t for t, q in proof.items() if not q.lower().startswith("same as")}))}
    wrong = [f"two cards are called '{t}'. Proof is found by title, so rename one" for t in twice]
    wrong += [f"no proof for the card '{t}'" for t in cards if t not in proof]
    wrong += [f"weak proof for '{t}': {why}" for t, why in bad.items()]
    wrong += [f"'{t}' is {m.group(1).lower()}, so draw it dashed with gap=True" for t, dashed in cards.items() if not dashed and (m := s.OPEN.match(proof.get(t, "")))]
    steps = {}  # "a -> b -> c" proves both arrows
    for title, p in proof.items():
        chain = [title] if title in cards or title.startswith("bar:") else re.split(r"\s*->\s*", title)
        steps |= {pair: p for pair in zip(chain, chain[1:])}
    for a, b, dashed in dict.fromkeys(arrows):
        if (a, b) not in steps:
            wrong.append(f"no proof for the arrow '{a} -> {b}'" + (". The proof has it the other way round" if (b, a) in steps else ""))
        elif s.OPEN.match(steps[a, b]) and not dashed and not cards.get(a) and not cards.get(b):
            wrong.append(f"the arrow '{a} -> {b}' is not a fact yet, so draw it dashed: dash=True, or in lanes (step, label, 0, True)")
    bars = {"bar: " + flat(e["customData"]["bar"]) for e in elements if (e.get("customData") or {}).get("bar")}
    wrong += [f"no proof for the {t}. Write: - Bar: Name => where the time comes from, and the day" for t in sorted(bars - set(proof))]
    known = set(cards) | (bars or {t for t in proof if t.startswith("bar:")})  # bars drawn by hand have no name to compare
    drawn = {(a, b) for a, b, _ in arrows}
    said = {flat(e["text"]) for e in elements if e["type"] == "text"}  # a chip in the title may have its proof too
    extra = ("the change", "not affected") if mode == "impact" else ("\0",)
    for t in (t for t in proof if not t.startswith(extra) and t not in known | said and ("->" not in t or t.startswith("bar:"))):
        bar = t.startswith("bar:")
        near = s.close(t, sorted(bars - set(proof)) if bar else [c for c in cards if c not in proof] or cards)
        wrong.append(f"the proof line '{t}' has no {'bar' if bar else 'card'}" + (f". Is it '{near[0]}'?" if near else ". Remove the line, or draw it"))
    for a, b in (pair for pair in steps if pair not in drawn):
        unknown = [t for t in (a, b) if t not in cards]
        wrong.append(f"the proof line '{a} -> {b}' has no arrow" + (f": no card is called '{unknown[0]}'" if unknown else (" from the first card to the second" + (". An arrow is drawn without the ids of both cards" if loose else "")) if (b, a) not in drawn else ": it is drawn the other way round"))
    return wrong


def forgotten(proof, root):
    """impact: files that import the thing about to change, and that no proof line names."""
    line = proof.get("the change", "")
    files, folders, _ = s.cited(line, root)
    if not files and not folders:
        return ["say what changes, in a line of its own: - The change => src/lib/price.ts (or the line that defines the table, field or setting)"]
    project = facts.Project(root)
    thing = {n for path in files + folders for n in project.under(path)}
    rings = project.users(thing)
    named = [s.cited(p, root)[:2] for t, p in proof.items() if t != "the change"]
    named = {f for fs, _ in named for f in fs}, tuple(d for _, ds in named for d in ds)
    miss = [n for n in (rings[0] if rings else []) if n not in project.tests and n not in named[0] and not n.startswith(named[1] or ("\0",))]
    return [f"{n} uses it, and no proof line names that file. Draw it, or write: - Not affected: {n} => {n}:LINE and why" for n in miss[:12]] + ([f"and {len(miss) - 12} more users. facts.py --who lists them"] if len(miss) > 12 else [])


def by_name(proof, root):
    """impact: files that name the table that is about to change, and that no proof line names. For the reader to judge: a word can mean something else."""
    cited = s.cited(line := proof.get("the change", ""), root)[0]
    project = facts.Project(root, links=False)
    tables = {what.split(".")[-1] for what, n, at in leads.collect(project)["tables"] if n in cited and any(a <= at <= b for a, b in s.spans(line, n))}
    if not tables:
        return []
    found = [s.cited(p, root)[:2] for t, p in proof.items()]
    files, folders = {f for fs, _ in found for f in fs}, tuple(d for _, ds in found for d in ds) or ("\0",)
    word = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(tables))) + r")\b")
    return [n for n in project.names if n not in files and not n.startswith(folders) and n.endswith(leads.READ) and not s.secret(n) and not facts.TEST.search(n)
            and (root / n).stat().st_size < 400_000 and word.search(facts.read(root / n))]


def old_places(elements, proof, root):
    """Places written on the picture, such as server.ts:9, that the proof gives another line."""
    at = {}
    for p in proof.values():
        for f in s.cited(p, root)[0]:
            at.setdefault(f.rpartition("/")[2], []).extend(s.spans(p, f))
    out = []
    for text in (e["text"] for e in elements if e["type"] == "text"):
        for f, n in re.findall(r"([\w.-]+\.[A-Za-z]\w*):(\d+)", text):
            if at.get(f) and not any(a <= int(n) <= b for a, b in at[f]):
                out.append(f"{f}:{n}")
    return list(dict.fromkeys(out))


RUN = re.compile(r"\b(?:(?:npm|pnpm|yarn|bun) run(?:-script)?|composer run(?:-script)?) ([\w@][\w:./@-]*)")  # can only be a command
ALONE = re.compile(r"(?:^(?:\d+[.)])?|&&|[;$`])\s*(make|just|task|npm|pnpm|yarn|composer) ([a-z][\w:-]*)(?=\s*(?:$|&&|[;`]))")  # a whole line of its own. "make sense" inside a sentence is English
FILE = re.compile(r"(?:^|&&|[;$`]|\d[.)])\s*(?:node|python3?|py|tsx|ts-node|bash|sh|php|ruby) ((?:[\w.-]+/)*[\w-]+\.(?:[cm]?[jt]s|py|sh|php|rb))\b")
NPM = {"i", "ci", "run", "login", "version", "view", "ls", "pack", "prune", "rebuild", "uninstall", "cache", "config", "help", "stop", "restart", "t", "it"}
OWN = {"install", "add", "create", "init", "exec", "test", "start", "ci", "update", "require", "dump-autoload", "dlx", "workspace", "global", "remove", "why", "audit", "outdated", "up", "link", "publish", "node", "dev"}


def no_command(elements, root):
    """start: (commands on the picture that no file of the project defines, commands nobody can check here)."""
    project = facts.Project(root, links=False)
    run = [c for c, _, _ in leads.collect(project)["run"]]
    there, tools = {c.removeprefix("npm run ").partition(" ")[2] or c.removeprefix("npm run ") for c in run}, {c.split()[0] for c in run}
    installed = {w for n in project.names if n.endswith("package.json") and isinstance(p := facts.loose_json(root / n), dict) for k in ("dependencies", "devDependencies") for d in (p.get(k) if isinstance(p.get(k), dict) else ()) for w in (d, d.rpartition("/")[2])}
    wrong, ask = set(), set()
    for text in (" ".join(e["text"].split()) for e in elements if e["type"] == "text" and e["strokeColor"] != RED):  # a red card may say that a command is not there
        ask |= {m.group(1) for m in FILE.finditer(text) if m.group(1) not in project.names}
        for m in RUN.finditer(text):
            name = m.group(1).rstrip(".:/")
            if name not in there and not ("/" in name or "." in name) or ("/" in name or "." in name) and name not in there and not (root / name).is_file():
                wrong.add(m.group().rstrip(".:"))
        for m in ALONE.finditer(text):
            tool, name = m.groups()
            if tool in ("npm", "pnpm", "yarn", "composer") and name in ("test", "t", "start"):  # short for "run test": without that script it only fails
                script = f"{'composer' if tool == 'composer' else 'npm run'} {'test' if name == 't' else name}"
                if script not in run and not (script == "npm run start" and tool == "npm" and any(n.rpartition("/")[2] == "server.js" for n in project.names)):
                    wrong.add(f"{tool} {name}")
                continue
            if tool == "npm" and name in OWN | NPM:
                continue
            if tool != "npm" and name in there or tool in ("pnpm", "yarn", "composer") and name in OWN | installed or tool in ("just", "task") and tool not in tools:
                continue
            (ask if tool in ("npm", "pnpm", "yarn", "composer") else wrong).add(f"{tool} {name}")
    return [f"the picture says '{w}', and no file of this project defines {w.split()[-1]}" for w in sorted(wrong)], sorted(ask)


GREEN, RED = kit.C["green"][0], kit.C["red"][2]
PROBLEMS = ("architecture", "structure", "lifecycle", "data", "operations", "business", "product", "security", "performance")  # in the others red has its own meaning, or argues
# where a test begins, and what switches it off (read with the words in quotes taken out)
BEGIN = re.compile(r"""^\s*(?:(?:x|f)?(?:it|test|describe|context|scenario)\b(?!\.(?:setTimeout|slow|info|step|use|extend|before|after|expect|configure)|\.(?:skip|fixme|fail)\(\s*[^\s'"`])[\w.]*\s*(?:\(|['"`])|(?:async\s+)?def\s+test|func\s+(?:\([^)]*\)\s*)?Test|func\s+test|(?:public\s+)?function\s+(?:test|it_)|@(?:Parameterized|Repeated)?Test\b|\[(?:Fact|Theory|Test|TestMethod|TestCase)|\#\[(?:[\w\\]+(?:::|\\))?[Tt]est\b|testWidgets?\(|TEST(?:_F|_P)?\(|class\s+\w*Test)""")
OFF = re.compile(r"""^\s*(?:(?:x(?:it|test|describe|context)|(?:it|test|describe|context|suite)(?:\.\w+)*\.(?:skip|todo|fixme|failing)(?:\.\w+)*\s*(?=\(\s*(?:""|\)|\[|$|true\b)|\(.*(?:=>|\bfunction\b)|""|`))|(?:(?:return|throw|try|await)\s+)*(?:(?:t|b|this|self|pytest|\$this|self::|XCT)?(?:\.|->)?(?:skip|pending|Skip|Skipf|SkipNow|skipTest|markTestSkipped|markTestIncomplete)|GTEST_SKIP)\s*(?:\(|""|$)|@(?:pytest\.)?mark\.(?:skip|xfail)\b|@(?:unittest\.)?(?:skip\b|expectedFailure)|@(?:Disabled|Ignore)\b|\#\[ignore)|\[Ignore|\bSkip\s*=\s*""|\b(?:skip|pending):\s*(?:true|"")""")
STRING = re.compile(r"""\"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\\n]|\\.)*`""")
deep = lambda r: len(r) - len(r.lstrip())  # noqa: E731


LONG = re.compile(r"""(\"{3}|'{3}|`)(.*?)(\1|$)|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'""")


def blank(rows):
    """The same lines, with the inside of texts that run over several lines emptied. Such a text can stand at the left edge."""
    out, open_ = [], ""
    for r in rows:
        if open_:
            _, mark, r = r.partition(open_)
            if not mark:
                out.append(" " * 200 + ".")  # deeper than any test
                continue
            out.append(" " * 200 + r)
        else:
            out.append(r)
        open_ = "" if leads.comment(r) else next((m.group(1) for m in LONG.finditer(r) if m.group(1) and not m.group(3)), "")
    return out


def test_around(rows, a):
    """(why line a proves nothing, or None). Finds the test the line is in, where that test ends, and what switches it off."""
    if a > len(rows) or leads.comment(rows[a - 1]):
        return "names a comment"
    top = next((n for n in range(a, 0, -1) if BEGIN.match(rows[n - 1])), None)
    if not top:
        return "names no line of a test"
    rows = blank(rows)
    edge, head = deep(rows[top - 1]), top
    while head < len(rows) and re.match(r"\s*(@|\[|#\[)", rows[head - 1]):  # the annotations above a test
        head += 1
    end = len(rows)
    for n in range(head + 1, len(rows) + 1):
        r = rows[n - 1]
        if r.strip() and deep(r) <= edge and not (re.match(r"\s*[)}\]{`]", r) and r.rstrip().endswith(("{", "(", ":", "=>"))):  # the head can go on: ") {"
            end = n if deep(r) == edge and re.match(r"\s*(?:[}\])]|end\b)", r) else n - 1
            break
    if a > end:
        return "names a line outside the test"
    bare = [STRING.sub('""', r) for r in rows]
    around, at = [], edge
    for r in reversed(bare[:top - 1]):  # the groups this test stands in
        if deep(r) == at and re.match(r"\s*test\.(?:describe\.)?(?:skip|fixme)\(\s*(?:true\b.*)?\)", r):  # playwright: switches off everything beside it
            around.append(r)
        if r.strip() and deep(r) < at:
            around, at = [*around, r], deep(r)
    inside = []
    for n in range(top, a + 1):
        before = next((r for r in reversed(bare[top - 1:n - 1]) if r.strip() and deep(r) < deep(bare[n - 1])), "")
        inside += [] if re.match(r"\s*(?:\}?\s*else\s+)?(?:if|unless|guard)\b", before) else [bare[n - 1]]  # only switched off sometimes
    above = [r for r in bare[max(0, top - 4):top - 1] if re.match(r"\s*(@|#\[|\[)", r)]
    whole = [r.partition("=")[2].strip().lstrip("[").replace("pytest.mark", "@mark", 1) if "pytestmark" in r else r for r in bare if re.match(r"\s*pytestmark\s*=", r)]
    off = next((r.strip() for r in [*inside, *above, bare[end - 1], *around, *whole] if OFF.search(r)), None)
    return f"names a test that is switched off: {off[:60]}" if off else None


CI = re.compile(r"(^|/)(\.github/workflows/.*\.ya?ml|\.gitlab-ci\.yml|azure-pipelines.*\.yml|bitbucket-pipelines\.yml|\.circleci/config\.yml|Jenkinsfile|\.travis\.yml|cloudbuild\.ya?ml|buildkite/.*\.yml|\.woodpecker.*\.yml)$")


CHECKS = re.compile(r"(?i)assert|expect|should|verify|check|equal|raises|throws|snapshot|\bt\.(?:error|fatal|fail|is|true|deep)|\bmust|match|contain|[!=]=")


def coloured(elements, colour):
    """[(title, dashed?)] of the cards in this colour."""
    boxes = s.boxes(elements)
    return [(s.title(e), boxes[g]["strokeStyle"] == "dashed") for e in elements if e["type"] == "text" and e["fontSize"] == 18 for g in e["groupIds"] if g in boxes and boxes[g]["strokeColor"] == colour]


def green(elements):
    """Titles of the solid green cards."""
    return [t for t, dashed in coloured(elements, GREEN) if not dashed]


def unsettled(elements, proof, proof_text, book):
    """Red cards that nobody will remember: neither a saved finding, nor said to be normal. What isn't confirmed yet is neither."""
    said, red = s.red_cards(proof_text), [t for t, _ in coloured(elements, kit.C["red"][0]) if not s.OPEN.match(proof.get(t, ""))]
    wrong = []
    if lost := [t for t in dict.fromkeys(red) if t not in said]:
        wrong.append("a red card is a problem somebody must hear about, or a normal way to fail. Which one are these: " + ", ".join(f"'{t}'" for t in lost)
                     + "? Save a problem with findings.py add, then write below the proof, under '## Red cards': - Card title | ID of the finding. Else: - Card title | normal: why nobody has to act")
    for t, what in said.items():
        if t not in red:
            wrong.append(f"'{t}' stands under '## Red cards', and no red card that needs it has that title" + (f". Is it '{near[0]}'?" if (near := s.close(t, set(red) - set(said))) else ""))
        elif m := re.match(r"normal\s*:\s*(.*)", what, re.I):
            wrong += [f"'{t}': say in a few words why it is normal"] if len(m.group(1).split()) < 3 else []
        elif what not in book:
            wrong.append(f"'{t}': there is no finding called '{what}'" + (f". Is it {near[0]}?" if (near := s.close(what, book)) else ". findings.py lists them"))
        elif book[what]["status"] == "fixed":
            wrong.append(f"'{t}': {what} is marked fixed. Take the card out, or save the finding again if it came back")
    return wrong


def not_protected(elements, proof, root):
    """tests: green cards without a line inside a test that really runs."""
    out, titles = [], green(elements)
    if titles and not any(CI.search(n) for n in s.git("-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", cwd=root).splitlines()):
        return ["green means that CI runs the test, and this project has no CI file. Draw those cards yellow, and say they run only by hand"]
    for title in titles:
        line, good, why = proof.get(title, ""), False, "names no line of a test"
        for path in s.cited(line, root)[0]:
            rows = s.rows((root / path).read_bytes())
            for a, _ in s.spans(line, path):
                bad = test_around(rows, a)
                good, why = good or not bad, bad or why
        if not good:
            out.append(f"'{title}' is green, but its proof {why}. Name the line that compares, or draw the card yellow")
    return out


def left_out(proof, root):
    """product: ways in that no proof line names. For the reader to judge. In a file with many, a line proves the one it belongs to."""
    whole, lines, folders = set(), {}, ("\0",)
    for p in proof.values():
        files, ds, _ = s.cited(p, root)
        folders += tuple(ds)
        for f in files:
            lines.setdefault(f, []).extend(s.spans(p, f))
            whole |= set() if s.spans(p, f) else {f}
    found, out = leads.collect(facts.Project(root, links=False))["in"], []
    starts = {}
    for _, n, at in found:
        starts.setdefault(n, set()).add(at)
    for what, n, at in found:
        end = min((x for x in starts[n] if x > at), default=10**9)
        if not (n in whole or n.startswith(folders) or n in lines and (len(starts[n]) == 1 or any(at <= b and a < end for a, b in lines[n]))):
            out.append(f"{what} ({n}:{at})")
    return list(dict.fromkeys(out))


def stale(code, number, diagram, root, proof_text, elements):
    """Cards and arrows that say what the saved version said, though the lines behind them are not what they were."""
    folder = s.NOTES / f"{code} proof"
    was_shape = folder / f"{code}-{number}.shape.json"
    if not diagram or not was_shape.is_file():
        return []
    now = s.read_proof(proof_text)
    words = {flat(v[1]) for v in s.kept_shape(was_shape).values() if v[1]}
    said, boxes = {}, s.boxes(elements)
    for e in elements:
        if e["type"] == "text" and (g := next((g for g in e["groupIds"] if g in boxes), None)):
            said.setdefault(g, []).append(e)
    new_words = {s.title(next(e for e in es if e["fontSize"] == 18)) for es in said.values() if any(e["fontSize"] == 18 for e in es) and any(flat(e["text"]) not in words for e in es)}
    out = []
    for title, places in s.follow(root, s.kept_lines(code, number, diagram, root)).items():
        if title in now:  # new words answer a changed line. They don't correct a line number
            out += [(title, f"{path}:{a}", to) for path, (a, _), to in s.left(places, now[title]) if to or title not in new_words]
    return out


def main():
    ap = argparse.ArgumentParser()
    for a in ("code", "number", "purpose", "mode"):
        ap.add_argument(a)
    ap.add_argument("script", type=pathlib.Path)
    ap.add_argument("proof", type=pathlib.Path)
    ap.add_argument("--over-my-edits", action="store_true")
    ap.add_argument("--allow", action="append", default=[])
    ap.add_argument("--read-again", action="store_true")
    ap.add_argument("--replace", action="store_true")
    a = ap.parse_args()
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    if a.code not in known:
        sys.exit(f"NOT SAVED: {a.code} is not registered. Run project.py new first.")
    if s.find(known, root, repo) != a.code:
        sys.exit(f"NOT SAVED: {a.code} is another project. Run this from inside {known[a.code]['folder']}.")
    note = known[a.code]
    if a.mode in ("tickets", "next"):
        sys.exit(f"NOT SAVED: {a.mode} draws nothing. Use {a.mode}.py")
    if a.mode not in s.MODES:
        sys.exit(f"NOT SAVED: '{a.mode}' is not a mode." + (f" Did you mean {near[0]}?" if (near := s.close(a.mode, s.MODES)) else "") + " The modes are: " + ", ".join(s.MODES))
    if not re.fullmatch(r"\d{2,}", a.number):
        sys.exit("NOT SAVED: write the number with two digits, such as 05.")
    for what, name in (("purpose", a.purpose), ("project name", note["name"])):
        if why := s.bad_name(name):
            sys.exit(f"NOT SAVED: the {what} is '{name}': {why}." + (' Change it with: project.py rename "New Name"' if what != "purpose" else ""))
    if flat(a.purpose).startswith(flat(note["name"])):
        sys.exit("NOT SAVED: give only the purpose, such as Big Picture. The project name is added for you.")
    label = f"{a.code}-{a.number}"
    old_files = [f for f in s.files(a.code) if s.FILE.match(f.name).group(2) == a.number]
    recorded, following = note["diagrams"].get(a.number), s.next_number(a.code, note)
    if not old_files and not recorded and int(a.number) != following and not (a.mode in s.PLANS and a.number in s.decisions(a.code)):
        sys.exit(f"NOT SAVED: the next free number is {a.code}-{following:02d}.")

    if recorded and recorded["mode"] != a.mode and flat(recorded["name"]) != flat(a.purpose) and not a.replace:
        sys.exit(f"NOT SAVED: {label} is '{recorded['name']}' ({recorded['mode']}). A new diagram gets {a.code}-{following:02d}. Only if this one takes its place, add --replace.")
    try:
        proof_text = a.proof.read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as e:
        sys.exit(f"NOT SAVED: can't read the proof file {a.proof}: {e}")

    a.allow = list(dict.fromkeys([*(recorded or {}).get("allow", []), *a.allow]))  # what the user agreed to for this diagram stays agreed
    if recorded and flat(recorded["name"]) != flat(a.purpose):
        print(f"LOOK: {label} was called '{recorded['name']}' until now. Not meant? project.py back {a.number}")
    if recorded and not old_files:
        print(f"LOOK: the drawing of {label} is gone, so nobody can see if the user had changed it by hand. project.py back {a.number} may bring it back.")
    hold = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    drawing = draw.make(a.script.resolve(), pathlib.Path(hold.name))
    elements = json.loads(drawing.read_text(encoding="utf-8"))["elements"]
    text = "\n".join([e["text"] for e in elements if e["type"] == "text"] + [e["link"] for e in elements if e.get("link")])
    script_text = a.script.read_text(encoding="utf-8-sig")
    wrong = []
    if not any(e["type"] == "text" and e["fontSize"] == 32 and flat(e["text"]).startswith(flat(f"{label}: {note['name']}, ")) for e in elements):
        wrong.append(f"the 32px title must read '{label}: {note['name']}, {a.purpose.lower()}'. Only the part after the comma is free")
    if any(e["type"] in ("image", "frame", "embeddable") for e in elements):
        wrong.append("it contains an image. Draw it with shapes so it stays editable")
    names = s.people(root, note["name"])
    shown = s.private(text, names, a.allow)
    wrong += [f"the drawing shows {x}" for x in shown] + [f"the proof shows {x}" for x in s.private(proof_text, names, a.allow)]
    wrong += [f"the drawing script holds {x}" for x in s.private(script_text, names, a.allow) if x not in shown]
    if HOME.search(script_text + proof_text):
        wrong.append("the script or proof names a folder of this computer. Use paths inside the project")
    proof = s.read_proof(proof_text)
    cards, arrows, _, loose = parts(elements)
    if not cards and not any((e.get("customData") or {}).get("bar") for e in elements):
        wrong.append("no cards found. Draw them with the kit's card()")
    wrong += unproved(elements, proof, root, a.mode)
    missing, ask = no_command(elements, root) if a.mode == "start" else ([], [])
    wrong += forgotten(proof, root) if a.mode == "impact" else missing if a.mode == "start" else not_protected(elements, proof, root) if a.mode == "tests" else []
    plan = s.blueprint(a.code)
    if a.mode == "blueprint":
        if any("Dashed: missing" in e.get("text", "") for e in elements):
            wrong.append('the colour key says dashed is missing. Here it is a suggestion: d.key(y, "Dashed: suggested, not agreed yet")')
        wrong += s.unsaid(proof, plan) if plan else ["the plan behind this blueprint is not saved yet. Save it with blueprint.py first"]
    elif a.mode == "design" and plan.get("decision") == a.number:  # the architecture side of the same plan
        wrong += s.unsaid(proof, plan)
    if a.mode in PROBLEMS:
        wrong += unsettled(elements, proof, proof_text, s.findings(a.code)["findings"])
    old = stale(a.code, a.number, recorded, root, proof_text, elements)
    if (moved := [f"'{t}': {at} is at line {to[0]} now" for t, at, to in old if to]) and not a.read_again:
        wrong.append("the code moved under this proof. Run proof.py on your copy with --move, then look at each line again: " + "; ".join(moved[:6]) + (f" and {len(moved) - 6} more" if len(moved) > 6 else "")
                     + ". Only if you mean the line that is there now, add --read-again")
    if changed := [f"'{t}' ({at})" for t, at, to in old if not to]:
        if not a.read_again:
            wrong.append("these lines say something else than when the picture was drawn, and their cards are still the same: " + ", ".join(changed[:8]) + (f" and {len(changed) - 8} more" if len(changed) > 8 else "")
                         + ". Correct the cards. Only if you read the lines and the cards are still right, add --read-again")
    fine, said = draw.check(drawing)
    if not fine:
        wrong.append("the layout check fails:\n" + said[-1500:])
    if wrong:
        sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:30]) + (f"\n- and {len(wrong) - 30} more" if len(wrong) > 30 else ""))

    finish = s.my_turn()  # from here on another session waits
    note = s.notes()[a.code]
    if note["diagrams"].get(a.number) != recorded:
        sys.exit(f"NOT SAVED: another session just saved {label}. Run project.py and look at it first.")
    linked = links(elements, proof, root)
    ours = {e["link"] for e in elements if e.get("link")}
    baseline, plain, kept_edits = s.NOTES / f"{a.code} proof" / f"{label}.shape.json", {e["id"]: carry.seen(e) for e in elements}, []
    extra_files = {}
    for f in old_files:
        if a.over_my_edits:
            break
        if not baseline.is_file():
            sys.exit(f"NOT SAVED: {f.name} was not made by Cerebro, or its record is gone. Ask the user before replacing it.")
        s.load(baseline, {})  # stops when it is damaged
        base, theirs = s.kept_shape(baseline), s.load(f, {})
        if not s.edits(base, s.shape(f)):
            continue
        elements, n, stuck = carry.carry(base, theirs["elements"], elements)
        if stuck:
            sys.exit(f"NOT SAVED: the user edited {f.name}, and these edits touch what your new version changes too. Put them into the drawing script, or ask:\n" + "\n".join(f"- {c}" for c in stuck[:15]) + (f"\n- and {len(stuck) - 15} more" if len(stuck) > 15 else ""))
        kept_edits += n
        extra_files |= theirs.get("files") or {}
    whole = json.loads(drawing.read_text(encoding="utf-8")) | {"elements": elements}
    whole["files"] = {e["fileId"]: extra_files[e["fileId"]] for e in elements if e.get("fileId") in extra_files}
    drawing.write_text(json.dumps(whole, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.mode == "impact" and (names_it := by_name(proof, root)):
        print(f"LOOK: {len(names_it)} more file{'s' * (len(names_it) != 1)} name the table, and no proof line does: {', '.join(names_it[:12])}{' ...' if len(names_it) > 12 else ''}. Does it break there? Draw it, or write a 'Not affected' line.")
    if late := old_places(elements, proof, root):
        print(f"LOOK: the picture says {', '.join(late[:8])}, and the proof gives those files other lines. Correct the picture.")
    if a.mode == "tests" and (soft := [t for t in green(elements) if not any(CHECKS.search(" ".join(s.rows((root / f).read_bytes())[x - 1:y])) for f in s.cited(proof.get(t, ""), root)[0] for x, y in s.spans(proof[t], f))]):
        print(f"LOOK: these green cards name a line that seems to compare nothing: {', '.join(soft[:8])}. Name the line that would fail.")
    if kept_edits:
        if shown := s.private("\n".join([e["text"] for e in elements if e["type"] == "text"] + [e["link"] for e in elements if e.get("link") and e["link"] not in ours]), names, a.allow):
            sys.exit("NOT SAVED: what the user wrote by hand shows something private. Ask them:\n" + "\n".join(f"- {x}" for x in shown))
        fine, said = draw.check(drawing)
        if not fine:
            print("LOOK: with the user's edits the layout check finds the points below. Their edits stay. Tell them.\n" + said[-800:])

    before = s.NOTES / f"{a.code} proof" / f"{label}.before.json"
    was = before.read_bytes() if before.is_file() else None
    s.remember(a.code, a.number, note)  # first, so a crash in the middle can be undone
    now = datetime.datetime.now()
    target = s.DIAGRAMS / s.file_name(a.code, a.number, note["name"], a.purpose)
    tmp = target.with_name(target.name + ".tmp")
    shutil.copyfile(drawing, tmp)
    moved = []
    try:
        for f in old_files:
            moved.append((f, s.put_away(f)))
        os.replace(tmp, target)
    except OSError as e:  # Windows doesn't move a file that another program holds
        for f, kept in moved:
            os.replace(kept, f)
        tmp.unlink(missing_ok=True)
        s.write(before, was) if was is not None else before.unlink(missing_ok=True)
        sys.exit(f"NOT SAVED: can't replace {target.name}. Is it open in another program? Close it and try again. ({e.strerror})")
    for _, kept in moved:
        print("Old version kept:", kept)
    baseline.parent.mkdir(parents=True, exist_ok=True)
    s.keep_shape(baseline, plain)  # without their edits, so the next update finds them again
    s.write(baseline.with_name(f"{label}.md"), proof_text)
    s.write(baseline.with_name(f"{label}.py"), script_text)
    s.write(baseline.with_name(f"{label}.lines.json"), json.dumps(s.quotes(root, proof_text), ensure_ascii=False))
    commit = s.git("rev-parse", "HEAD", cwd=root)
    rests = s.sources(root, proof_text, a.mode)
    note["diagrams"][a.number] = {"name": a.purpose, "mode": a.mode, "date": f"{now:%Y-%m-%d}", "commit": commit, "saved": time.time_ns()} | rests
    if a.allow:
        note["diagrams"][a.number]["allow"] = a.allow
    note["repo"] = note.get("repo") or repo
    if plan and a.mode in s.PLANS:
        note["diagrams"][a.number]["blueprint"] = s.plan_mark(plan, s.decisions(a.code).get(a.number))
    s.save_note(a.code, note)
    finish()
    if loose:
        print(f"LOOK: {loose} arrows don't join two cards, so nobody checked their proof. Join them with d.link, or give d.arrow both ids.")
    whole = [f for t, p in proof.items() if t in cards for f in s.cited(p, root)[0] if not s.spans(p, f) and (recorded or {}).get("marks", {}).get(f, m := s.meaning(f, (root / f).read_bytes())) != m]
    if whole:
        print("LOOK: these files changed, and their cards name no line, so nobody knows if the card is still right: " + ", ".join(dict.fromkeys(whole)))
    docs = [t for t, p in proof.items() if t in cards and not s.OPEN.match(p) and not s.DATE.search(p) and (c := s.cited(p, root))[0] and not c[1] and all(s.DOC.search(f) for f in c[0])]
    if docs:
        print("LOOK: only a document says this, no code: " + ", ".join(docs[:8]))
    if ask:
        print("LOOK: nobody could check these commands. Do they work? " + ", ".join(ask))
    if a.mode == "product" and (rest := left_out(proof, root)):
        print(f"LOOK: {len(rest)} ways in that no proof line names. A helper, or something people can do that is missing here? " + "; ".join(rest[:40]) + (" ..." if len(rest) > 40 else ""))
    if a.mode == "design" and a.number not in s.decisions(a.code):
        print("LOOK: the decision is not saved yet, so nobody can resume it or check the build against it. See decisions.py.")
    if kept_edits:
        print(f"Kept: what the user did by hand ({len(kept_edits)}): " + "; ".join(kept_edits[:12]) + (" ..." if len(kept_edits) > 12 else "") + ". Look at the picture in _Share once more.")
    print(f"Saved: {target}\nProof: {len(cards)} cards, {len(arrows)} arrows, {len(rests['sources'])} project files")
    print("Links: " + (f"{linked} cards open their code on GitHub" if linked else "none, " + ("the project is not on GitHub" if linked is None else "the files are not on GitHub in this form")))
    page, no = share.update(a.code, note, [target])
    print(f"To share: {page}" if page and not no else "To share: no picture. " + "; ".join(no))
    print(f"Script for the next update: {baseline.with_name(label + '.py')}")


if __name__ == "__main__":
    main()
