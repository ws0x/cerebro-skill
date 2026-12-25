"""What was decided with the design mode, so it can be resumed and the build can be checked against it.

python -I decisions.py                       every decision of this project
python -I decisions.py 05                    one in full: read it before you continue, build or check
python -I decisions.py save 05 decision.json
python -I decisions.py check 05 result.json  does the code do what was decided?

decision.json: {"question": "How do approvals survive a lost email?", "status": "open" or "chosen",
  "answers": {"question you asked": "their answer"}, "waiting": ["what is still to be answered"],
  "choice": "...", "because": "a number, a promise or a failure", "closed": [{"option": "...", "why": "..."}],
  "assumed": ["..."], "would_change": "the measurement that would change it",
  "checks": ["one thing the code must do, that a reader can see in it", ...]}
result.json: {"results": [{"check": 1, "state": "done" or "different" or "missing", "proof": "lib/a.ts:12", "note": "..."}]}

An open one needs only its question. "chosen" needs the user's word, choice, because and checks.
"""
import datetime
import json
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

TEXT, LIST = ("question", "choice", "because", "would_change"), ("waiting", "assumed", "checks", "closed")
STATES = ("done", "different", "missing")


def wrong_decision(d):
    if not isinstance(d, dict):
        return ["the file must hold one object"]
    wrong = [f"'{k}' must be text" for k in TEXT if not isinstance(d.get(k, ""), str)]
    wrong += [f"'{k}' must be a list" for k in LIST if not isinstance(d.get(k, []), list)]
    if extra := set(d) - set(TEXT) - set(LIST) - {"status", "answers"}:
        wrong.append(f"unknown: {', '.join(sorted(extra))}")
    if not isinstance(d.get("answers", {}), dict):
        wrong.append("'answers' must be an object")
    if d.get("status") not in ("open", "chosen"):
        wrong.append("'status' is open or chosen")
    if wrong:
        return wrong
    need = ("question",) if d["status"] == "open" else ("question", "choice", "because", "checks")
    wrong += [f"'{k}' is empty" for k in need if not d.get(k)]
    wrong += ["each check is one sentence"] * any(not isinstance(c, str) or len(c.split()) < 3 for c in d.get("checks", []))
    wrong += ["each closed option needs option and why"] * any(not isinstance(c, dict) or not c.get("option") or not c.get("why") for c in d.get("closed", []))
    return wrong


def wrong_result(r, checks, root):
    rows = r.get("results") if isinstance(r, dict) else None
    if not isinstance(rows, list) or not all(isinstance(x, dict) for x in rows):
        return ["the file must hold an object with a list called results"]
    wrong = []
    if sorted(str(x.get("check")) for x in rows) != sorted(str(n) for n in range(1, len(checks) + 1)):
        wrong.append(f"give one result for each check, 1 to {len(checks)}")
    if any(type(x.get("check")) is not int for x in rows):
        return ["check is the number of the check, without quotes: 1"]
    for x in rows:
        if x.get("state") not in STATES:
            wrong.append(f"check {x.get('check')}: state is one of {', '.join(STATES)}")
        elif x["state"] != "missing" and (s.OPEN.match(str(x.get("proof", ""))) or (why := s.weak(str(x.get("proof", "")), root))):
            wrong.append(f"check {x.get('check')}: " + (why if not s.OPEN.match(str(x.get("proof", ""))) else "a plan is not proof that it was built"))
        elif x["state"] != "missing" and not any(s.cited(str(x["proof"]), root)[:2]) and not s.DATE.search(str(x["proof"])):
            wrong.append(f"check {x['check']}: a diagram shows the plan, not the code. Name the line")
        elif x["state"] != "done" and not str(x.get("note", "")).strip():
            wrong.append(f"check {x.get('check')}: say in note what is {x['state']}, and where you looked")
    return wrong


def show(label, d):
    print(f"{label}, {d['status']} since {d['date']}\n  Question: {d['question']}")
    for q, a in d.get("answers", {}).items():
        print(f"  Answered: {q} {a}")
    for name, key in (("Still to answer", "waiting"), ("Assumed", "assumed")):
        for x in d.get(key, []):
            print(f"  {name}: {x}")
    for name, key in (("Choice", "choice"), ("Because", "because"), ("Would change it", "would_change")):
        if d.get(key):
            print(f"  {name}: {d[key]}")
    for c in d.get("closed", []):
        print(f"  Closed: {c['option']}, because {c['why']}")
    last = {x["check"]: x for x in (d.get("checked") or {}).get("results", [])}
    for n, c in enumerate(d.get("checks", []), 1):
        x = last.get(n)
        print(f"  Check {n}: {c}" + (f"\n    {x['state']}: {' | '.join(filter(None, (x.get('proof'), x.get('note'))))}" if x else ""))
    if last:
        print(f"  Last checked {d['checked']['date']} at commit {d['checked']['commit'][:7]}")
    for old in d.get("before", []):
        print(f"  Until {old['until']} the choice was: {old['choice']}")


def main():
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    if sys.argv[2:]:
        s.my_turn()
    book, args, today = s.decisions(code), sys.argv[1:], f"{datetime.date.today():%Y-%m-%d}"
    if not args:
        for n, d in sorted(book.items()):
            print(f"{code}-{n} | {d['status']} | {d['question']}" + (f" | {d['choice']}" if d.get("choice") else ""))
        print("" if book else "No decisions saved.")
        return
    if len(args) == 1 and args[0] in book:
        return show(f"{code}-{args[0]}", book[args[0]])
    if len(args) != 3 or args[0] not in ("save", "check") or not (args[1].isdigit() and len(args[1]) >= 2):
        sys.exit("Use: decisions.py | 05 | save 05 FILE | check 05 FILE" + ("" if book else ". Nothing is saved yet"))
    try:
        given = json.loads(pathlib.Path(args[2]).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"NOT SAVED: can't read {args[2]}: {e}")
    n, was = args[1], book.get(args[1])
    if args[0] == "check" and (not was or was["status"] == "open"):
        sys.exit(f"NOT SAVED: nothing was chosen under {code}-{n}.")
    drawn = known[code]["diagrams"].get(n)
    if args[0] == "save" and not was and (drawn["mode"] not in s.PLANS if drawn else int(n) != s.next_number(code, known[code])):
        sys.exit(f"NOT SAVED: {code}-{n} is " + (f"'{drawn['name']}' ({drawn['mode']}), not a design" if drawn else "no diagram") + f". A new decision gets the next free number, {s.next_number(code, known[code]):02d}, and its drawing takes the same one.")
    wrong = wrong_decision(given) if args[0] == "save" else wrong_result(given, was["checks"], root)
    wrong += [f"the file shows {x}" for x in s.private(json.dumps(given, ensure_ascii=False), s.people(root, known[code]["name"]))]
    if wrong:
        sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:20]))
    if args[0] == "save":
        before = (was or {}).get("before", [])
        if was and was.get("choice") and was["choice"] != given.get("choice"):  # changing your mind is fine, forgetting it is not
            before = before + [{"until": today, "choice": was["choice"], "because": was.get("because", "")}]
        book[n] = given | {"date": today} | ({"before": before} if before else {})
        same = was and all(was.get(k) == given.get(k) for k in ("choice", "checks")) and given["status"] == "chosen"
        if was and was.get("checked") and not same:
            print("LOOK: the decision changed, so what the code was checked against is gone. Check the build again.")
        elif was and was.get("checked"):
            book[n] |= {"checked": was["checked"], "status": was["status"]}
    else:
        book[n]["checked"] = {"date": today, "commit": s.git("rev-parse", "HEAD", cwd=root), "results": sorted(given["results"], key=lambda x: x["check"])}
        book[n]["status"] = "built" if all(x["state"] == "done" for x in given["results"]) else "chosen"
    s.write(s.NOTES / f"{code} decisions.json", json.dumps(book, ensure_ascii=False, indent=1) + "\n")
    show(f"{code}-{n}", book[n])


main()
