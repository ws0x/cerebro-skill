"""The list of weak points in a project's design. It lives beside the diagrams and remembers what the user decided.

python -I findings.py                              the open findings, worst first
python -I findings.py add audit.json               save one audit, or what you noticed while drawing
python -I findings.py accept ID "why it is fine"   only after the user said so
python -I findings.py fixed ID "src/pay.ts:40 checks it now"      or "commit 1a2b3c4", or what you tried and the day

audit.json: {"checked": ["ownership", ...], "unknown": ["what could not be checked, and why"], "findings": [
  {"kind": "two-writers", "parts": ["Orders API", "Import job"], "title": "...", "evidence": "file:line, file:line",
   "breaks": "the promise it breaks, or empty", "main_path": true, "loses_data": false, "objection": "best argument against it", "fix": "..."}]}

While drawing 05, write "diagram": "05" instead of "checked" and "unknown": nobody looked at a whole group.

The level is looked up, never chosen. Data lost for good is always "fix now", and so is work that exists only once. The same kind on the same parts is the same finding in every audit.
Evidence is checked like proof in a diagram. When its lines change later, the finding is marked, so you look whether it is fixed.
"""
import datetime
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

LEVEL = {(True, True): "1 fix now", (True, False): "2 plan it", (False, True): "3 fix while you are there", (False, False): "4 just note it"}
ONCE = ("no-history", "one-copy")  # one bad day and it is gone
GUIDE = pathlib.Path(__file__).resolve().parent.parent / "reference" / "debt.md"


def kinds():
    """The groups and kinds in debt.md, so the list is written down once."""
    out, group = {}, None
    for line in GUIDE.read_text(encoding="utf-8").splitlines():
        if m := re.match(r"### (\w+)", line):
            group = m.group(1)
        elif group and (m := re.match(r"\| `([\w-]+)` \|", line)):
            out[m.group(1)] = group
    return out


def identity(kind, parts):
    slug = lambda t: re.sub(r"[^\w]+", "-", t.lower()).strip("-")  # noqa: E731
    return kind + "--" + "+".join(sorted({slug(p) for p in parts}))


def level(f):
    lost = f.get("loses_data", False) or f["kind"] in ONCE
    return LEVEL[bool(f["breaks"].strip()) or lost, f["main_path"] or lost]


def places(evidence, root):
    files, folders, _ = s.cited(evidence, root)
    return {*files, *folders}


def check(audit, known, old, root, names):
    if not isinstance(audit, dict) or not isinstance(audit.get("findings"), list):
        return ["the file must hold an object with a list called findings"]
    wrong, groups, seen = [], set(known.values()), set()
    checked = audit.get("checked")
    if "diagram" in audit:
        if not re.fullmatch(r"\d{2,}", str(audit["diagram"])) or checked is not None:
            wrong.append("'diagram' is the number of the drawing, such as \"05\", and stands instead of 'checked'")
        checked = []
    elif not isinstance(checked, list) or not checked or not all(isinstance(c, str) for c in checked) or set(checked) - groups:
        wrong.append(f"'checked' must name the groups you looked at: {', '.join(sorted(groups))}")
        checked = []
    if not isinstance(audit.get("unknown", []), list):
        wrong.append("'unknown' must be a list")
    for n, f in enumerate(audit["findings"], 1):
        if not isinstance(f, dict):
            wrong.append(f"finding {n} is not an object")
            continue
        for key in ("kind", "title", "evidence", "objection", "fix"):
            if not isinstance(f.get(key), str) or not f[key].strip():
                wrong.append(f"finding {n} has no {key}")
        if not isinstance(f.get("parts"), list) or not f["parts"] or not all(isinstance(p, str) and p.strip() for p in f["parts"]):
            wrong.append(f"finding {n} names no parts")
        if not isinstance(f.get("main_path"), bool) or not isinstance(f.get("breaks"), str):
            wrong.append(f"finding {n} needs main_path (true or false) and breaks (a promise, or empty)")
        if not isinstance(f.get("loses_data", False), bool) or not isinstance(f.get("new", False), bool):
            wrong.append(f"finding {n}: loses_data and new are true or false")
        if isinstance(f.get("evidence"), str) and f["evidence"].strip():
            if s.OPEN.match(f["evidence"]):
                wrong.append(f"finding {n} is not confirmed, so it is not a finding. Write it in 'unknown'")
            elif why := s.weak(f["evidence"], root):
                wrong.append(f"finding {n}, evidence: {why}")
        if isinstance(f.get("kind"), str) and f["kind"]:
            if f["kind"] not in known:
                wrong.append(f"finding {n}: '{f['kind']}' is not a kind in debt.md")
            elif checked and known[f["kind"]] not in checked:
                wrong.append(f"finding {n} is about {known[f['kind']]}, which 'checked' does not name")
    if not wrong:
        for f in audit["findings"]:
            i = identity(f["kind"], f["parts"])
            if i in seen:
                wrong.append(f"{i} is there twice. Merge them")
            seen.add(i)
        for n, f in enumerate(audit["findings"], 1):
            i = identity(f["kind"], f["parts"])
            same = [j for j, g in old.items() if j not in seen and g["kind"] == f["kind"] and places(g["evidence"], root) & places(f["evidence"], root)] if i not in old and not f.get("new") else []
            if same:
                wrong.append(f"finding {n} looks like {same[0]} ({old[same[0]]['status']}): same kind, same file. Is it that one? Then name its parts: {', '.join(old[same[0]]['parts'])}. Is it another one? Add \"new\": true")
    return wrong + [f"the file shows {x}" for x in s.private(json.dumps(audit, ensure_ascii=False), names)]


def really(text, root):
    """Why this doesn't show that something is fixed, or None."""
    if s.OPEN.match(text):
        return "that says it is not fixed yet"
    if m := re.search(r"\bcommit ([0-9a-f]{7,40})\b", text):
        return None if s.git("rev-parse", "--verify", "--quiet", m.group(1) + "^{commit}", cwd=root) else f"Git doesn't know commit {m.group(1)}"
    return s.weak(text, root)


def main():
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    path = s.NOTES / f"{code} findings.json"
    if sys.argv[1:]:
        s.my_turn()
    book, names = s.findings(code), s.people(root, known[code]["name"])
    old, today = book["findings"], f"{datetime.date.today():%Y-%m-%d}"
    args = sys.argv[1:]

    if args[:1] == ["add"] and len(args) == 2:
        try:
            audit = json.loads(pathlib.Path(args[1]).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            sys.exit(f"NOT SAVED: can't read {args[1]}: {e}")
        if wrong := check(audit, kinds(), old, root, names):
            sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:20]))
        kept = s.finding_lines(code)
        codes, found = s.load(kept, {}), set()  # before anything is written: a damaged one stops the save
        for f in audit["findings"]:
            i = identity(f["kind"], f["parts"])
            found.add(i)
            was = old.get(i, {})
            keep = {k: f[k] for k in ("kind", "parts", "title", "evidence", "breaks", "main_path", "objection", "fix")} | {"loses_data": f.get("loses_data", False)}
            if seen := f"{code}-{audit['diagram']}" if "diagram" in audit else was.get("diagram"):
                keep["diagram"] = seen
            old[i] = keep | {"level": level(f), "first": was.get("first", today), "last": today,
                             "status": was.get("status", "open"), "why": was.get("why", "")}
            if was.get("status") == "fixed":
                old[i] |= {"status": "open", "why": f"came back. It was marked fixed: {was['why']}"}
        for i, f in old.items() if "checked" in audit else ():
            if i not in found and f["status"] == "open" and kinds().get(f["kind"]) in audit["checked"]:
                print(f"Not seen this time, still open: {i}. Look at it before you call it fixed.")
        s.write(kept, json.dumps(codes | {identity(f["kind"], f["parts"]): s.quotes(root, f"- x => {f['evidence']}") for f in audit["findings"]}))
        if "checked" in audit:
            book["audits"].append({"date": today, "commit": s.git("rev-parse", "HEAD", cwd=root), "checked": audit["checked"], "unknown": audit.get("unknown", [])})
        s.write(path, json.dumps(book, ensure_ascii=False, indent=1) + "\n")
    elif args[:1] in (["accept"], ["fixed"]) and len(args) == 3 and args[2].strip():
        if args[1] not in old:
            sys.exit(f"STOP: no finding called {args[1]}")
        if leak := s.private(args[2], names):
            sys.exit(f"NOT SAVED: the text shows {leak[0]}")
        if args[0] == "fixed" and (why := really(args[2], root)):
            sys.exit(f"NOT SAVED: {why}. Name the line that fixes it, 'commit 1a2b3c4', 'removed: src/old.ts', or what you tried and the day.")
        old[args[1]] |= {"status": "accepted" if args[0] == "accept" else "fixed", "why": args[2], "last": today}
        s.write(path, json.dumps(book, ensure_ascii=False, indent=1) + "\n")
    elif args:
        sys.exit('Use: findings.py | add FILE | accept ID "reason" | fixed ID "proof"')

    moved = s.moved_findings(root, code, book)
    print(f"{code} findings")
    for i, f in sorted(old.items(), key=lambda p: (p[1]["level"], p[0])):
        if f["status"] == "open":
            print(f"  [{f['level'][2:]}] {f['title']}\n      {i} | since {f['first']}" + (f" | {f['why']}" if f["why"] else ""))
            if i in moved:
                print(f"      LOOK AGAIN: {', '.join(moved[i])} says something else now. Fixed? Say so with: findings.py fixed")
    for state in ("accepted", "fixed"):
        for i in sorted(i for i, f in old.items() if f["status"] == state):
            print(f"  {state}: {i} | {old[i]['why']}")
    if not old:
        print("  none")
    if book["audits"]:
        last = book["audits"][-1]
        print(f"Last audit: {last['date']}, looked at {', '.join(last['checked'])}")
        for u in last["unknown"]:
            print("  could not check:", u)


if __name__ == "__main__":
    main()
