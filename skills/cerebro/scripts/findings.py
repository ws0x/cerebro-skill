"""The list of weak points in a project's design. It lives beside the diagrams and remembers what the user decided.

python -I findings.py                              the open findings, worst first
python -I findings.py add audit.json               save one audit
python -I findings.py accept ID "why it is fine"   only after the user said so
python -I findings.py fixed ID "proof that it is"

audit.json: {"checked": ["ownership", ...], "unknown": ["what could not be checked, and why"], "findings": [
  {"kind": "two-writers", "parts": ["Orders API", "Import job"], "title": "...", "evidence": "file:line, file:line",
   "breaks": "the promise it breaks, or empty", "main_path": true, "objection": "best argument against it", "fix": "..."}]}

The level is looked up, never chosen. The same kind on the same parts is the same finding in every audit.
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


def check(audit, known):
    if not isinstance(audit, dict) or not isinstance(audit.get("findings"), list):
        return ["the file must hold an object with a list called findings"]
    wrong, groups, seen = [], set(known.values()), set()
    checked = audit.get("checked")
    if not isinstance(checked, list) or not checked or not all(isinstance(c, str) for c in checked) or set(checked) - groups:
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
    return wrong + [f"the file shows {x}" for x in s.private(json.dumps(audit, ensure_ascii=False))]


def main():
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    path = s.NOTES / f"{code} findings.json"
    book = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"findings": {}, "audits": []}
    old, today = book["findings"], f"{datetime.date.today():%Y-%m-%d}"
    args = sys.argv[1:]

    if args[:1] == ["add"] and len(args) == 2:
        try:
            audit = json.loads(pathlib.Path(args[1]).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            sys.exit(f"NOT SAVED: can't read {args[1]}: {e}")
        if wrong := check(audit, kinds()):
            sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:20]))
        found = set()
        for f in audit["findings"]:
            i = identity(f["kind"], f["parts"])
            found.add(i)
            was = old.get(i, {})
            keep = {k: f[k] for k in ("kind", "parts", "title", "evidence", "breaks", "main_path", "objection", "fix")}
            old[i] = keep | {"level": LEVEL[bool(f["breaks"].strip()), f["main_path"]], "first": was.get("first", today), "last": today,
                             "status": was.get("status", "open"), "why": was.get("why", "")}
            if was.get("status") == "fixed":
                old[i] |= {"status": "open", "why": f"came back. It was marked fixed: {was['why']}"}
        for i, f in old.items():
            if i not in found and f["status"] == "open" and kinds().get(f["kind"]) in audit["checked"]:
                print(f"Not seen this time, still open: {i}. Look at it before you call it fixed.")
        book["audits"].append({"date": today, "commit": s.git("rev-parse", "HEAD", cwd=root), "checked": audit["checked"], "unknown": audit.get("unknown", [])})
        s.write(path, json.dumps(book, ensure_ascii=False, indent=1) + "\n")
    elif args[:1] in (["accept"], ["fixed"]) and len(args) == 3 and args[2].strip():
        if args[1] not in old:
            sys.exit(f"STOP: no finding called {args[1]}")
        if leak := s.private(args[2]):
            sys.exit(f"NOT SAVED: the text shows {leak[0]}")
        old[args[1]] |= {"status": "accepted" if args[0] == "accept" else "fixed", "why": args[2], "last": today}
        s.write(path, json.dumps(book, ensure_ascii=False, indent=1) + "\n")
    elif args:
        sys.exit('Use: findings.py | add FILE | accept ID "reason" | fixed ID "proof"')

    print(f"{code} findings")
    for i, f in sorted(old.items(), key=lambda p: (p[1]["level"], p[0])):
        if f["status"] == "open":
            print(f"  [{f['level'][2:]}] {f['title']}\n      {i} | since {f['first']}" + (f" | {f['why']}" if f["why"] else ""))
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


main()
