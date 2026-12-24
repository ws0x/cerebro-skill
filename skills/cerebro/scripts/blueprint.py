"""The plan behind a blueprint: one list of names and promises that all its diagrams and the task list share.

python -I blueprint.py                    the plan, and what its diagrams don't show yet
python -I blueprint.py save plan.json     check it and keep it
python -I blueprint.py tasks FILE.md      write it as numbered tasks for whoever builds it. Never over an existing file

plan.json, where every list may be left out when the project has none, except people, features and steps:
{"status": "open" or "agreed", "goal": "what is better once this exists", "success": ["a number to look at later"],
 "people":   [{"name": "Patient", "wants": "a visit without phoning"}],
 "features": [{"id": "F1", "who": "Patient", "does": "Book a visit", "when": "first", "check": "something that can fail"},
              {"id": "F7", "who": "Patient", "does": "Pay online", "when": "later" or "never", "why": "..."}],
 "promises": [{"text": "A time is never booked twice", "check": "...", "step": "Booking works"}],
 "screens":  [{"name": "Pick a time", "for": ["F1"]}],
 "records":  [{"name": "Visit", "for": ["F1"], "owner": "the clinic", "kept": "5 years"}],
 "outside":  [{"name": "SMS service", "for": ["F3"], "if_down": "what the person sees, and what happens to the work"}],
 "steps":    [{"name": "Booking works", "features": ["F1"], "result": "what someone can do after it"}],
 "risks":    [{"risk": "...", "test": "the cheapest way to find out", "step": "Booking works"}],
 "decision": "05", "answers": {"question": "answer"}, "waiting": ["still to be answered"], "assumed": ["..."]}

"agreed" needs the user's word, and nothing left in waiting.
"""
import datetime
import json
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

# what each entry of a list needs: its texts, then its list of feature ids
SHAPE = {
    "people": (("name", "wants"), None), "features": (("id", "who", "does", "when"), None), "promises": (("text", "check", "step"), None),
    "screens": (("name",), "for"), "records": (("name", "owner", "kept"), "for"), "outside": (("name", "if_down"), "for"),
    "steps": (("name", "result"), "features"), "risks": (("risk", "test", "step"), None),
}
MAY = {"features": ("check", "why")}
WORDS = ("success", "waiting", "assumed")
MUST = ("people", "features", "steps")


def full(x):
    return isinstance(x, str) and bool(x.strip())


def form(p):
    """Wrong types and missing fields. Everything after this may trust the form."""
    if not isinstance(p, dict):
        return ["the file must hold one object"]
    wrong = [f"unknown: {', '.join(sorted(extra))}"] if (extra := set(p) - set(SHAPE) - set(WORDS) - {"status", "goal", "decision", "answers"}) else []
    wrong += ["'status' is open or agreed"] * (p.get("status") not in ("open", "agreed")) + ["'goal' is empty"] * (not full(p.get("goal")))
    wrong += [f"'{k}' must be a list of sentences" for k in WORDS if not isinstance(p.get(k, []), list) or not all(map(full, p.get(k, [])))]
    wrong += ["'answers' must be an object"] * (not isinstance(p.get("answers", {}), dict)) + ["'decision' is a diagram number, such as 05"] * (not isinstance(p.get("decision", ""), str))
    wrong += [f"'{k}' is empty" for k in MUST if not p.get(k)]
    for k, (texts, ids) in SHAPE.items():
        rows = p.get(k, [])
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            wrong.append(f"'{k}' must be a list of objects")
            continue
        for n, r in enumerate(rows, 1):
            wrong += [f"{k} {n}: '{t}' is empty" for t in texts if not full(r.get(t))]
            wrong += [f"{k} {n}: '{t}' must be text" for t in MAY.get(k, ()) if not isinstance(r.get(t, ""), str)]
            wrong += [f"{k} {n}: unknown '{x}'" for x in sorted(set(r) - set(texts) - set(MAY.get(k, ())) - {ids})]
            if ids and (not isinstance(r.get(ids), list) or not r[ids] or not all(map(full, r[ids]))):
                wrong.append(f"{k} {n}: '{ids}' must list feature ids, such as F1")
    return wrong


def gaps(p, decisions):
    """Where the parts of the plan don't fit together. This is what a set of separate drawings would hide."""
    wrong = []
    for k, key in (("people", "name"), ("features", "id"), ("features", "does"), ("screens", "name"), ("records", "name"), ("steps", "name")):
        names = [s.flat(r[key]) for r in p.get(k, [])]
        wrong += [f"{k}: '{n}' is there twice" for n in sorted({n for n in names if names.count(n) > 1})]
    people, steps = {r["name"] for r in p["people"]}, {r["name"] for r in p["steps"]}
    first = {f["id"] for f in p["features"] if f["when"] == "first"}
    known = {f["id"] for f in p["features"]}
    for f in p["features"]:
        label = f"{f['id']} ({f['does']})"
        if f["who"] not in people:
            wrong.append(f"{label}: '{f['who']}' is not one of the people")
        if f["when"] not in ("first", "later", "never"):
            wrong.append(f"{label}: 'when' is first, later or never")
        elif f["when"] != "first" and not full(f.get("why")):
            wrong.append(f"{label}: say why it is {f['when']}")
        elif f["when"] == "first":
            if len(f.get("check", "").split()) < 3:
                wrong.append(f"{label}: needs a check that can fail")
            if (n := sum(f["id"] in r["features"] for r in p["steps"])) != 1:
                wrong.append(f"{label}: belongs to {'no step' if not n else f'{n} steps'}. It must be built in exactly one")
            if p.get("screens") and p.get("status") == "agreed" and not any(f["id"] in r["for"] for k in ("screens", "outside") for r in p.get(k, [])):
                wrong.append(f"{label}: no screen or outside service lets anyone do it")
    for k, key, name in (("screens", "for", "name"), ("records", "for", "name"), ("outside", "for", "name"), ("steps", "features", "name")):
        for r in p.get(k, []):
            wrong += [f"{k}: '{r[name]}' names {i}, which is not a feature" for i in r[key] if i not in known]
            if not first & set(r[key]) and set(r[key]) <= known:
                wrong.append(f"{k}: '{r[name]}' serves nothing in the first version. Take it out, or move a feature")
    for r in p["steps"]:
        wrong += [f"steps: '{r['name']}' builds {i}, which is not in the first version" for i in r["features"] if i in known - first]
    for k, name in (("promises", "text"), ("risks", "risk")):
        wrong += [f"{k}: '{r[name]}' points to '{r['step']}', which is not a step" for r in p.get(k, []) if r["step"] not in steps]
    if p.get("decision") and p["decision"] not in decisions:
        wrong.append(f"there is no saved decision {p['decision']}. Save it with decisions.py first")
    if p["status"] == "agreed" and p.get("waiting"):
        wrong.append("it can't be agreed while something is still to be answered")
    return wrong


def advice(p):
    first = [f for f in p["features"] if f["when"] == "first"]
    if len(first) > 8:
        yield f"{len(first)} features in the first version. What is the smallest one worth using?"
    if len(first) == len(p["features"]):
        yield "nothing is left for later or never. A scope that leaves nothing out hasn't been decided"
    for r in p["steps"]:
        if len(r["features"]) > 4:
            yield f"the step '{r['name']}' builds {len(r['features'])} features. Smaller steps show mistakes earlier"
    if not p.get("risks"):
        yield "no risks. What could make this project pointless or impossible?"
    if not p.get("success"):
        yield "nothing says how anyone will know that it worked"


def undrawn(code, note, p):
    """Names in the plan that no diagram of the blueprint shows, for example after a rename."""
    numbers = {n for n, d in note["diagrams"].items() if d["mode"] in s.PLANS}
    text = ""
    for f in s.files(code):
        if s.FILE.match(f.name).group(2) in numbers:
            text += " " + " ".join(s.flat(e["text"]) for e in json.loads(f.read_text(encoding="utf-8"))["elements"] if e["type"] == "text" and not e.get("isDeleted"))
    if not text:
        return None
    names = [r["name"] for k in ("people", "screens", "records", "outside", "steps") for r in p.get(k, [])] + [f["does"] for f in p["features"]]
    return [n for n in dict.fromkeys(names) if s.flat(n) not in text]


def show(code, note, p):
    print(f"{code} blueprint, {p['status']} since {p['date']}\n  Goal: {p['goal']}")
    for x in p.get("success", []):
        print(f"  Worked if: {x}")
    for r in p["people"]:
        print(f"  Person: {r['name']}, wants {r['wants']}")
    names = {f["id"]: f"{f['id']} {f['who']}: {f['does']}" for f in p["features"]}
    for n, r in enumerate(p["steps"], 1):
        print(f"  Step {n}: {r['name']}. After it: {r['result']}")
        for i in r["features"]:
            print(f"    {names[i]}")
    for f in p["features"]:
        if f["when"] != "first":
            print(f"  {f['when'].capitalize()}: {names[f['id']]}, because {f['why']}")
    for r in p.get("promises", []):
        print(f"  Promise: {r['text']}")
    for k, word in (("screens", "Screen"), ("records", "Record"), ("outside", "Outside")):
        for r in p.get(k, []):
            print(f"  {word}: {r['name']} ({', '.join(r['for'])})")
    for r in p.get("risks", []):
        print(f"  Risk: {r['risk']} Find out by: {r['test']}")
    for q, a in p.get("answers", {}).items():
        print(f"  Answered: {q} {a}")
    for word, k in (("Assumed", "assumed"), ("Still to answer", "waiting")):
        for x in p.get(k, []):
            print(f"  {word}: {x}")
    if p.get("decision"):
        print(f"  Built the way of decision {code}-{p['decision']} (decisions.py {p['decision']} shows it)")
    for x in advice(p):
        print(f"LOOK: {x}")
    missing = undrawn(code, note, p)
    if missing:
        print("LOOK: no blueprint diagram shows: " + ", ".join(missing))
    elif missing is None:
        print("Diagrams: none yet")


def tasks(code, note, p):
    names = {f["id"]: f for f in p["features"]}
    drawn = [f"{code}-{n} {d['name']}" for n, d in sorted(note["diagrams"].items()) if d["mode"] in s.PLANS]
    choice = s.decisions(code).get(p.get("decision", ""), {})
    out = [f"# {note['name']}: first version", "", f"Written {datetime.date.today():%Y-%m-%d} from the Cerebro blueprint {code}, agreed {p['date']}. Diagrams: {', '.join(drawn) or 'none'}", "",
           f"**Goal:** {p['goal']}", *(f"**Worked if:** {x}" for x in p.get("success", [])),
           "**Now:** " + "nothing is built yet, only what this folder holds"]
    if choice.get("choice"):
        out += [f"**Approach:** {choice['choice']}, because {choice['because']}"]
        out += [f"**Must be built so that:** {x}" for x in choice.get("checks", [])]
    out += [f"**Assumed:** {x}" for x in p.get("assumed", [])]
    out += [f"**Not in this version:** {f['does']} ({f['when']}): {f['why']}" for f in p["features"] if f["when"] != "first"]
    n = 0
    for at, r in enumerate(p["steps"], 1):
        out += ["", f"## Step {at}: {r['name']}", "", f"After it: {r['result']}", ""]
        lines = [f"Find out first: {x['risk']} → check: {x['test']}" for x in p.get("risks", []) if x["step"] == r["name"]]
        lines += [f"{names[i]['who']}: {names[i]['does']} ({i}) → check: {names[i]['check']}" for i in r["features"]]
        for x in p.get("outside", []):  # built with the first step that needs it
            if next((y["name"] for y in p["steps"] if set(y["features"]) & set(x["for"])), None) == r["name"]:
                lines.append(f"{x['name']} is down → check: {x['if_down']}")
        lines += [f"Always true: {x['text']} → check: {x['check']}" for x in p.get("promises", []) if x["step"] == r["name"]]
        if at == len(p["steps"]):
            lines += ["The approach was kept → check: for each 'Must be built so that' above, name the file and line that does it"] * bool(choice.get("checks"))
        for x in lines:
            n += 1
            out.append(f"- [ ] R{n}. {' '.join(x.split())}")
    return "\n".join(out + ["", "**Next:** R1. Finish and check one step before starting the next.", ""]), n


def main():
    s.need_folder()
    root, repo = s.here()
    known, args = s.notes(), sys.argv[1:]
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    note, was = known[code], s.blueprint(code)
    if len(args) == 2 and args[0] == "save":
        try:
            p = json.loads(pathlib.Path(args[1]).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            sys.exit(f"NOT SAVED: can't read {args[1]}: {e}")
        wrong = form(p) or gaps(p, s.decisions(code))
        wrong += [f"the file shows {x}" for x in s.private(json.dumps(p, ensure_ascii=False), s.people(root, note["name"]))]
        if wrong:
            sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:25]) + (f"\n- and {len(wrong) - 25} more" if len(wrong) > 25 else ""))
        was = p | {"date": f"{datetime.date.today():%Y-%m-%d}"}
        s.write(s.NOTES / f"{code} blueprint.json", json.dumps(was, ensure_ascii=False, indent=1) + "\n")
    elif args and not (len(args) == 2 and args[0] == "tasks"):
        sys.exit("Use: blueprint.py | save FILE.json | tasks FILE.md")
    if not was:
        sys.exit(print("No blueprint saved."))
    if args[:1] == ["tasks"]:
        to = pathlib.Path(args[1])
        if was["status"] != "agreed":
            sys.exit("NOT WRITTEN: the user hasn't agreed to this plan yet.")
        if to.exists():
            sys.exit(f"NOT WRITTEN: {to} is there already, maybe with finished tasks. Choose another name, or ask.")
        text, n = tasks(code, note, was)
        s.write(to, text)
        sys.exit(print(f"Written: {to}, {n} tasks in {len(was['steps'])} steps"))
    show(code, note, was)


main()
