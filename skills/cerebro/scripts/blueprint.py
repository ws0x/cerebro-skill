"""The plan behind a blueprint: one list of names and promises that all its diagrams and the task list share.

python -I blueprint.py                    the plan, and what its diagrams don't show yet
python -I blueprint.py save plan.json     check it and keep it
python -I blueprint.py tasks FILE.md      write it as numbered tasks for whoever builds it. Never over an existing file
python -I blueprint.py tasks NEW.md OLD.md   the same after the plan changed: what was done and didn't change stays ticked

plan.json, where every list may be left out when the project has none, except people, features and steps:
{"status": "open" or "agreed", "goal": "what is better once this exists", "success": ["a number to look at later"],
 "fixed":    ["ready by 1 May", "no budget", "built by one person at weekends"],
 "people":   [{"name": "Patient", "wants": "a visit without phoning"}],
 "features": [{"id": "F1", "who": "Patient", "does": "Book a visit", "when": "first", "check": "something that can fail"},
              {"id": "F7", "who": "Patient", "does": "Pay online", "when": "later" or "never", "why": "..."}],
 "promises": [{"text": "A time is never booked twice", "check": "...", "step": "Booking works", "for": ["F1"]}],
 "screens":  [{"name": "Pick a time", "for": ["F1"], "shows": "what is on it, and the main action"}],
 "records":  [{"name": "Visit", "for": ["F1"], "holds": "patient, time, reason", "owner": "the clinic", "seen_by": "the patient and the clinic", "kept": "5 years",
               "made_by": "F1", "changed_by": "F4, or a sentence: how a mistake is corrected or it is called off"}],
 "outside":  [{"name": "SMS service", "for": ["F3"], "if_down": "what the person sees, and what happens to the work"}],
 "steps":    [{"name": "Booking works", "features": ["F1"], "result": "what someone can do after it"}],
 "risks":    [{"risk": "...", "test": "the cheapest way to find out", "step": "Booking works", "when": "before" or "after"}],
 "instead":  [{"name": "a shared calendar", "why_not": "patients would see each other"}],
 "live_from": "Booking works", "care": "who fixes it when it breaks, and what it costs each month",
 "decision": "05", "answers": {"question": "answer"}, "agreed_in": 9, "waiting": ["still to be answered"], "assumed": ["..."],
 "size": ["40 visits a day, all in the morning"], "still_right": ["a dropped word that is right where it stands"], "heard": [3]}

"agreed" needs "agreed_in", the number of the answer in which they say yes to the whole plan, nothing left in waiting, and a chosen decision if there is one.
It also needs, for each record, "made_by" and "changed_by": feature ids, or a sentence when it happens another way. And "instead" (what exists already, also
doing nothing, and why that is not enough), "care", and with more than one step "live_from": the step after which real people use it.
"heard" holds the numbers of answers that no card names although the plan follows them.
Screens may have "says", for when they are empty or fail. May be left out: "fixed", "size", a promise's "for", and "shows", "holds" and "seen_by", but whoever builds it needs the last three.
A feature may have "helps": ["Patient without a phone"] when someone else does it for them, and "by_hand": true when it
happens outside the software, such as paying cash. A step that builds nothing, such as a trial with 5 people, has
"features": [] and its own "check". A risk is tested before its step is built, or "after" when the test needs what the step builds.
"""
import datetime
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

# what each entry of a list needs: its texts, then its list of feature ids
SHAPE = {
    "people": (("name", "wants"), None), "features": (("id", "who", "does", "when"), None), "promises": (("text", "check", "step"), None),
    "screens": (("name",), "for"), "records": (("name", "owner", "kept"), "for"), "outside": (("name", "if_down"), "for"),
    "steps": (("name", "result"), "features"), "risks": (("risk", "test", "step"), None), "instead": (("name", "why_not"), None),
}
MAY = {"features": ("check", "why"), "screens": ("shows", "says"), "records": ("holds", "seen_by", "made_by", "changed_by"), "steps": ("check",), "risks": ("when",)}
LISTS = {"features": ("helps",), "promises": ("for",)}  # may be left out
WORDS = ("success", "fixed", "size", "waiting", "assumed", "still_right")
MUST = ("people", "features", "steps")
EMPTY = set("it this that they the a an all is are be works work working well good great fine ok okay nice always everything correctly properly right done finished ready as expected should must will yes no and or very fast easy page pages load loads now so".split())
LAYERS = set("backend frontend back front end database databases table tables db server infrastructure build create make work the a and".split())
INSIDE = set("data database table tables row rows record records saved save stored store written created api endpoint returns return response status code server backend frontend deployed called runs run in".split())  # only the builder sees this
LIKED = set("people users customers they like likes love loves use uses using happy happier satisfied better easier faster more less often lot popular successful success of with by to".split())
SMALL = set("the and for its his her our own out off per from with without into over who what when that this these has have can not all one two new".split())
NOBODY = set("everyone everybody anyone anybody people person public user users all kinds of the".split())
DELAYS = set("delay delays delayed late too not no enough time budget bugs running run out of money it is we are the may might could can there be".split())


def only(text, words):
    """Nothing in this text but these words, so it says nothing."""
    return set(re.findall(r"\w+", text.lower())) <= words


def vague(text):
    return len(text) < 6 or text.isascii() and len(text.split()) < 2 or only(text, EMPTY)


def repeats(check, *said):
    """The check only says the feature again: 'Book a visit' is not proved by 'the patient can book a visit'."""
    told = {w for x in said for w in re.findall(r"\w+", x.lower())}
    return check.isascii() and only(check, near(told) | EMPTY | SMALL | set("in of to on at by do does able person".split()))


def empty_check(check, *said):
    """Why this check proves nothing, or None."""
    if vague(check):
        return "needs a check that can fail"
    if repeats(check, *said):
        return "has a check that only says it again. What do you do, and what do you see when it is broken?"
    if check.isascii() and only(check, EMPTY | SMALL | INSIDE):
        return "has a check only the builder can see. What does the person see?"


def full(x):
    return isinstance(x, str) and bool(x.strip())


def form(p):
    """Wrong types and missing fields. Everything after this may trust the form."""
    if not isinstance(p, dict):
        return ["the file must hold one object"]
    wrong = [f"unknown: {', '.join(sorted(extra))}"] if (extra := set(p) - set(SHAPE) - set(WORDS) - {"status", "goal", "decision", "answers", "agreed_in", "live_from", "care", "heard"}) else []
    wrong += ["'status' is open or agreed"] * (p.get("status") not in ("open", "agreed")) + ["'goal' is empty"] * (not full(p.get("goal")))
    wrong += [f"'{k}' must be a list of sentences" for k in WORDS if not isinstance(p.get(k, []), list) or not all(map(full, p.get(k, [])))]
    wrong += ["'answers' must hold a text for each question"] * (not isinstance(p.get("answers", {}), dict) or not all(map(full, p.get("answers", {}).values()))) + ["'decision' is a diagram number, such as 05"] * (not isinstance(p.get("decision", ""), str))
    wrong += [f"'{k}' is empty" for k in MUST if not p.get(k)]
    wrong += [f"'{k}' must be text" for k in ("live_from", "care") if not isinstance(p.get(k, ""), str)]
    wrong += ["'heard' must be a list of answer numbers"] * (not isinstance(p.get("heard", []), list) or any(type(n) is not int for n in p.get("heard", [])))
    for k, (texts, ids) in SHAPE.items():
        lists = LISTS.get(k, ())
        rows = p.get(k, [])
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            wrong.append(f"'{k}' must be a list of objects")
            continue
        for n, r in enumerate(rows, 1):
            wrong += [f"{k} {n}: '{t}' is empty" for t in texts if not full(r.get(t))]
            wrong += [f"{k} {n}: '{t}' must be text" for t in MAY.get(k, ()) if not isinstance(r.get(t, ""), str)]
            wrong += [f"{k} {n}: '{t}' must be a list of texts" for t in lists if not isinstance(r.get(t, []), list) or not all(map(full, r.get(t, [])))]
            wrong += [f"{k} {n}: 'by_hand' is true or false"] * (k == "features" and not isinstance(r.get("by_hand", False), bool))
            wrong += [f"{k} {n}: 'when' is before or after"] * (k == "risks" and r.get("when", "before") not in ("before", "after"))
            wrong += [f"{k} {n}: unknown '{x}'" for x in sorted(set(r) - set(texts) - set(MAY.get(k, ())) - set(lists) - {ids} - ({"by_hand"} if k == "features" else set()))]
            if k == "steps" and r.get(ids) == []:
                if not full(r.get("check")):
                    wrong.append(f"{k} {n}: it builds no feature, so give it a 'check'")
            elif ids and (not isinstance(r.get(ids), list) or not r[ids] or not all(map(full, r[ids]))):
                wrong.append(f"{k} {n}: '{ids}' must list feature ids, such as F1")
    return wrong


def gaps(p, decisions):
    """Where the parts of the plan don't fit together. This is what a set of separate drawings would hide."""
    wrong = []
    for k, key in (("people", "name"), ("features", "id"), ("screens", "name"), ("records", "name"), ("steps", "name")):
        names = [s.flat(r[key]) for r in p.get(k, [])]
        wrong += [f"{k}: '{n}' is there twice" for n in sorted({n for n in names if names.count(n) > 1})]
    done = [(f["who"], s.flat(f["does"])) for f in p["features"]]
    wrong += [f"features: '{who}: {does}' is there twice" for who, does in sorted({x for x in done if done.count(x) > 1})]
    people, steps = {r["name"] for r in p["people"]}, [r["name"] for r in p["steps"]]
    wrong += [f"people: '{n}' is not a user you can ask. Say who" for n in sorted(people) if only(n, NOBODY)]
    first = {f["id"] for f in p["features"] if f["when"] == "first"}
    known = {f["id"] for f in p["features"]}
    if (n := sum(f["when"] == "first" and not f.get("by_hand") for f in p["features"])) > 8:
        wrong.append(f"{n} features to build in the first version, and 8 is the most. Move the rest to later, with 'after the first version works' as the reason")
    for f in p["features"]:
        label = f"{f['id']} ({f['does']})"
        wrong += [f"{label}: write its id as a letter and a number, such as F1. A bare number looks like a step in a picture"] * (not re.fullmatch(r"[A-Za-z]+\d+", f["id"]))
        wrong += [f"{label}: helps '{x}', who is not one of the people" for x in f.get("helps", []) if x not in people]
        if f["who"] not in people:
            wrong.append(f"{label}: '{f['who']}' is not one of the people")
        if f["when"] not in ("first", "later", "never"):
            wrong.append(f"{label}: 'when' is first, later or never")
        elif f["when"] != "first" and not full(f.get("why")):
            wrong.append(f"{label}: say why it is {f['when']}")
        elif f["when"] == "first":
            if why := empty_check(f.get("check", ""), f["does"], f["who"], *f.get("helps", [])):
                wrong.append(f"{label}: {why}")
            if (n := sum(f["id"] in r["features"] for r in p["steps"])) != 1:
                wrong.append(f"{label}: belongs to {'no step' if not n else f'{n} steps'}. It must be built in exactly one" + (". Does it grow? Make it two features with their own checks" if n > 1 else ""))
            if p["status"] == "agreed" and nowhere(p, f):
                wrong.append(f"{label}: no screen or outside service lets anyone do it. If it happens outside the software, add 'by_hand': true")
    for k, key, name in (("screens", "for", "name"), ("records", "for", "name"), ("outside", "for", "name"), ("steps", "features", "name")):
        for r in p.get(k, []):
            wrong += [f"{k}: '{r[name]}' names {i}, which is not a feature" for i in r[key] if i not in known]
            if r[key] and not first & set(r[key]) and set(r[key]) <= known:
                wrong.append(f"{k}: '{r[name]}' serves nothing in the first version. Take it out, or move a feature")
    for r in p["steps"]:
        wrong += [f"steps: '{r['name']}' builds {i}, which is not in the first version" for i in r["features"] if i in known - first]
    for k, name in (("promises", "text"), ("risks", "risk")):
        wrong += [f"{k}: '{r[name]}' points to '{r['step']}', which is not a step" for r in p.get(k, []) if r["step"] not in steps]
    built = {i: n for n, r in enumerate(p["steps"]) for i in r["features"]}
    for r in p["steps"]:
        wrong += [f"steps: '{r['name']}' is a layer, not something a person can use"] * only(r["name"], LAYERS)
        wrong += [f"steps: '{r['name']}' needs a result somebody can see"] * vague(r["result"])
        wrong += [f"steps: '{r['name']}' needs a check that can fail"] * (not r["features"] and vague(r["check"]))
    for r in p.get("promises", []):
        if why := empty_check(r["check"], r["text"]):
            wrong.append(f"promises: '{r['text']}' {why}")
        for i in r.get("for", []):
            if i not in first:
                wrong.append(f"promises: '{r['text']}' names {i}, which is not a feature of the first version")
            elif r["step"] in steps and built.get(i, 0) > steps.index(r["step"]):
                wrong.append(f"promises: '{r['text']}' is proved in '{r['step']}', but {i} is built later")
    for r in p.get("risks", []):
        wrong += [f"risks: '{r['risk']}' is true for every project. What would make this one pointless or impossible?"] * only(r["risk"], DELAYS)
        wrong += [f"risks: '{r['risk']}' needs a test somebody can do"] * vague(r["test"])
    for x in p.get("success", []):
        wrong += [f"success: nobody can count '{x}'. What do you look at, and when?"] * (vague(x) or x.isascii() and only(x, EMPTY | LIKED))
    wrong += life(p, first, built)
    wrong += [f"instead: '{r['name']}' needs the reason why it is not enough" for r in p.get("instead", []) if vague(r["why_not"])]
    if live := p.get("live_from"):
        if live not in steps:
            wrong.append(f"live_from: '{live}' is not a step")
        for r in p.get("promises", []) if live in steps else []:
            if r["step"] in steps and steps.index(r["step"]) > steps.index(live) and r.get("for") and all(built.get(i, 99) <= steps.index(live) for i in r["for"]):
                wrong.append(f"promises: real people use it after '{live}', but '{r['text']}' is proved later, in '{r['step']}'")
    if p.get("decision") and p["decision"] not in decisions:
        wrong.append(f"there is no saved decision {p['decision']}. Save it with decisions.py first, or leave 'decision' out until then")
    if p["status"] == "agreed":
        wrong += [f"it can't be agreed yet: {x}" for x in owed(p)]
        wrong += ["it can't be agreed while something is still to be answered"] * bool(p.get("waiting"))
        told, at = list(p.get("answers", {}).values()), p.get("agreed_in")
        if type(at) is not int or not 1 <= at <= len(told):
            wrong.append(f"it can't be agreed without the user's yes. Put their words in 'answers', and its number in 'agreed_in' (now 1 to {len(told)})" if told else "it can't be agreed without the user's word in 'answers'")
        elif re.match(r"\W*(no|not|nope|never|nein)\b", told[at - 1], re.I):
            wrong.append(f"answer {at} is not a yes: \"{told[at - 1]}\"")
        wrong += [f"it can't be agreed while decision {p.get('decision')} is open. Save that as chosen first"] * (decisions.get(p.get("decision"), {}).get("status") == "open")
    return wrong


def life(p, first, built):
    """What makes a record, and what corrects it. The order of the steps follows from that."""
    wrong, known = [], {f["id"] for f in p["features"]}
    kinds = "|".join(sorted({re.escape(re.sub(r"\d+$", "", i)) for i in known}))
    for r in p.get("records", []):
        for k in ("made_by", "changed_by"):
            if not full(text := r.get(k)):
                continue
            ids = re.findall(rf"\b(?:{kinds})\d+\b", text)
            wrong += [f"records: '{r['name']}' has {k} {i}, which is not a feature of the first version" for i in ids if i not in first]
            if not ids and vague(text):
                wrong.append(f"records: '{r['name']}' needs a feature or a sentence in '{k}'")
            if k == "made_by" and ids and not re.sub(rf"\b(?:{kinds})\d+\b|\band\b|\bor\b|\W", "", text) and all(i in built for i in ids):
                start = min(built[i] for i in ids)
                for i in r["for"]:
                    if built.get(i, start) < start:
                        wrong.append(f"steps: {i} needs '{r['name']}' in '{p['steps'][built[i]]['name']}', but {' and '.join(ids)} makes it only in '{p['steps'][start]['name']}'. Change the order, or say in 'made_by' where it comes from until then")
    return wrong


def owed(p):
    """What may be open while they think, and must be answered before anyone builds."""
    for k, ask in (("made_by", "where does it come from"), ("changed_by", "how is a mistake corrected, or the thing called off")):
        if bare := [r["name"] for r in p.get("records", []) if not full(r.get(k))]:
            yield f"{ask}? Add '{k}' to: {', '.join(bare)}"
    if not p.get("instead"):
        yield "what exists already, and why is it not enough? Add 'instead'"
    if not full(p.get("care")):
        yield "who fixes it when it breaks, and what does it cost each month? Add 'care'"
    if len(p["steps"]) > 1 and not full(p.get("live_from")):
        yield "after which step do real people use it? Add 'live_from'"


def nowhere(p, f):
    """A feature nobody can reach."""
    return p.get("screens") and not f.get("by_hand") and not any(f["id"] in r["for"] for k in ("screens", "outside") for r in p.get(k, []))


def advice(p):
    first = [f for f in p["features"] if f["when"] == "first"]
    served = {x for f in first for x in [f["who"], *f.get("helps", [])]}
    if left := [r["name"] for r in p["people"] if r["name"] not in served]:
        yield f"the first version has nothing for: {', '.join(left)}. Give them a feature, name them in 'helps', or take them out"
    if p["status"] == "open":
        yield from owed(p)
        for f in first:
            if nowhere(p, f):
                yield f"no screen or outside service lets anyone do {f['id']} ({f['does']}). It can't be agreed like this"
    if bare := [r["name"] for k, x in (("screens", "shows"), ("records", "holds"), ("records", "seen_by")) for r in p.get(k, []) if not full(r.get(x))]:
        yield f"whoever builds it can't tell what these show or hold, or who may see them: {', '.join(dict.fromkeys(bare))}"
    if bare := [r["name"] for r in p.get("screens", []) if not full(r.get("says"))]:
        yield f"what do these screens say when they are empty or something fails? Add 'says' to: {', '.join(bare)}"
    if names := sorted(set(re.findall(r"\b(?:Mr|Mrs|Ms|Miss|Dr)\.? [A-Z]\w+", json.dumps(p, ensure_ascii=False)))):
        yield f"a person's name: {', '.join(names)}. Write their role, because the plan and its task list get shared"
    if bare := [f["does"] for f in p["features"] if f["does"].isascii() and len(f["does"].split()) < 2]:
        yield f"what does the person do here? Start with a verb: {', '.join(bare)}"
    if len(first) == len(p["features"]):
        yield "nothing is left for later or never. A scope that leaves nothing out hasn't been decided"
    for r in p["steps"]:
        if len(r["features"]) > 4:
            yield f"the step '{r['name']}' builds {len(r['features'])} features. Smaller steps show mistakes earlier"
    if loose := [r["text"] for r in p.get("promises", []) if not r.get("for")]:
        yield f"these promises don't name their features in 'for', so nobody checks that they are built in time: {'; '.join(loose)}"
    if not p.get("promises"):
        yield "no promises. What must never happen?"
    if not p.get("risks"):
        yield "no risks. What could make this project pointless or impossible?"
    if not p.get("success"):
        yield "nothing says how anyone will know that it worked"


def pictures(code, note, p):
    """The saved diagrams of this plan, {number: elements}. Other designs of the project don't count."""
    ours = {n for n, d in note["diagrams"].items() if d["mode"] == "blueprint" or n == p.get("decision")}
    return {n: [e for e in json.loads(f.read_text(encoding="utf-8"))["elements"] if not e.get("isDeleted")]
            for f in s.files(code) if (n := s.FILE.match(f.name).group(2)) in ours}


def absent(drawn, names):
    """Names that none of these pictures show. Whole words with the same capitals, so 'homes' does not show 'Home'."""
    text = " ".join(" ".join(e["text"].split()) for els in drawn.values() for e in els if e["type"] == "text")
    return [n for n in dict.fromkeys(names) if not re.search(rf"(?<!\w){re.escape(' '.join(n.split()))}(?!\w)", text)]


def undrawn(drawn, p):
    names = [r["name"] for k in ("people", "screens", "records", "outside", "steps") for r in p.get(k, [])]
    return absent(drawn, names + [f["does"] for f in p["features"]] + [r["text"] for r in p.get("promises", [])])


def behind(code, note, p, drawn):
    """What the pictures still show and the plan doesn't say any more. Each picture on its own."""
    out = []
    ids, names = {f["id"]: f["does"] for f in p["features"]}, {s.flat(r["name"]) for k in ("people", "screens", "records", "outside", "steps") for r in p.get(k, [])}
    names |= {s.flat(x) for x in ids.values()}
    kinds = "|".join(sorted({re.escape(re.sub(r"\d+$", "", i)) for i in ids}))
    old = [n for n in drawn if note["diagrams"][n].get("blueprint") != s.plan_mark(p, s.decisions(code).get(n))]
    if old:
        out.append(f"the plan or its decision changed after these were saved: {', '.join(f'{code}-{n}' for n in sorted(old))}. Bring them up to date and save them again, also when nothing needed changing")
    for n, els in sorted(drawn.items()):
        box = s.boxes(els)
        titles, tags = {}, {}
        for e in els:
            for g in (e["groupIds"] if e["type"] == "text" else []):
                if g in box and e["fontSize"] == 18:
                    titles[g] = " ".join(((e.get("customData") or {}).get("title") or e["text"]).split())
                elif g in box and e["fontSize"] == 14:
                    tags[g] = re.findall(rf"\b(?:{kinds})\d+\b", e["text"])
        for g, found in tags.items():
            if gone := [i for i in found if i not in ids]:
                out.append(f"{code}-{n} still shows '{titles.get(g)}' ({', '.join(gone)}), which is not in the plan")
            elif found and g in titles and s.flat(titles[g]) not in names:
                out.append(f"{code}-{n} calls {', '.join(found)} '{titles[g]}', and the plan says '{ids[found[0]]}'")
    return out


def words(rows):
    """The telling words in these names. A feature starts with a verb, which says little."""
    names = [r["name"] if "name" in r else r["does"].partition(" ")[2] for r in rows]
    return {w for n in names for w in re.findall(r"\w+", n.lower()) if len(w) > (2 if w.isascii() else 1) and w not in SMALL and not w.isdigit()}


def near(found):
    """These words, and the same ones for one or for many."""
    return found | {w + "s" for w in found} | {w[:-1] for w in found if w.endswith("s")}


def gone(was, p):
    """Words from names that were dropped or renamed, now or since an earlier save. A person who left is remembered even if a feature still has the word."""
    before = was.get("gone") if isinstance(was.get("gone"), dict) else {}
    other = lambda plan: words([r for k in ("features", "screens", "records", "outside", "steps") for r in plan.get(k, [])])  # noqa: E731
    people = (words(was.get("people", [])) | set(before.get("people", []))) - near(words(p["people"]))
    rest = (other(was) | set(before.get("other", []))) - near(other(p) | words(p["people"])) - people
    return {"people": sorted(people), "other": sorted(rest)}


def lines(x, at=""):
    """Every text in the plan or a decision, with its place."""
    if isinstance(x, str):
        yield at, x
    for k, v in x.items() if isinstance(x, dict) else enumerate(x, 1) if isinstance(x, list) else ():
        yield from lines(v, f"{at} {k}".strip())


def leftover(code, p, drawn):
    """Where dropped or renamed words still stand: in the plan, its decision and every card and table."""
    before = p["gone"] if isinstance(p.get("gone"), dict) else {}
    old = {w for ws in before.values() for w in ws} - {w.lower() for w in p.get("still_right", [])}
    chosen = s.decisions(code).get(p.get("decision"), {})
    texts = [("the plan, " + at, x) for at, x in lines({k: v for k, v in p.items() if k not in ("answers", "gone", "still_right", "status", "date", "decision")})]
    texts += [(f"decision {p.get('decision')}, {at}", x) for at, x in lines({k: chosen[k] for k in ("question", "choice", "because", "checks") if chosen.get(k)})]
    texts += [(f"{code}-{n}", " ".join(e["text"].split())) for n, els in sorted(drawn.items()) for e in els if e["type"] == "text"]
    out = []
    for w in sorted(old):
        rx = re.compile(rf"\b{re.escape(w[:-1] if w.endswith('s') and len(w) > 4 else w)}s?\b" if w.isascii() else re.escape(w), re.I)
        places = {}
        for at, x in texts:
            if m := rx.search(x):
                places.setdefault(at, []).append(("..." if m.start() > 25 else "") + x[max(0, m.start() - 25):m.end() + 25].strip() + ("..." if m.end() + 25 < len(x) else ""))
        if places:
            out.append(f"'{w}' was in a name you dropped or changed, and still stands in " + "; ".join(f"{at}: \"{xs[0]}\"" + (f" and {len(xs) - 1} more" if len(xs) > 1 else "") for at, xs in places.items())
                       + f". Change it there. If every one is right, add \"{w}\" to 'still_right' in the plan")
    return out


def unheard(code, p, drawn):
    """Answers that no card names. What the user said and nobody drew is what gets forgotten."""
    named = {p.get("agreed_in")} | set(p.get("heard", []))
    for n in drawn:
        proof = s.NOTES / f"{code} proof" / f"{code}-{n}.md"
        named |= {x for line in s.read_proof(proof.read_text(encoding="utf-8")).values() for x in s.answers(line)} if proof.is_file() else set()
    left = [(n, " ".join(a.split())) for n, a in enumerate(p.get("answers", {}).values(), 1) if n not in named]
    return ["no card names these answers of the user: " + "; ".join(f"{n} \"{a[:70]}{'...' if len(a) > 70 else ''}\"" for n, a in left)
            + ". Is each one in the plan? Then add its number to 'heard'"] if drawn and left else []


def sides(code, note, p, drawn):
    """Scope and Roadmap each have to be complete, because people read only one of them."""
    ours = {n: note["diagrams"][n]["name"] for n in drawn if note["diagrams"][n]["mode"] == "blueprint"}
    first = [f["does"] for f in p["features"] if f["when"] == "first"]
    if len(ours) < 2:
        return []
    out = []
    for word, names in (("Scope", [r["name"] for r in p["people"]] + [f["does"] for f in p["features"]]), ("Roadmap", [r["name"] for r in p["steps"]] + first)):
        if not (mine := {n: drawn[n] for n, name in ours.items() if word.lower() in name.lower()}):
            out.append(f"no picture has {word} in its purpose. Draw it, or save it again under its number with that word")
        elif missing := absent(mine, names):
            out.append(f"{code}-{', '.join(mine)} ({word}) doesn't show: {', '.join(missing)}")
    return out


def show(code, note, p):
    print(f"{code} blueprint, {p['status']} since {p['date']}\n  Goal: {p['goal']}")
    for x in p.get("success", []):
        print(f"  Worked if: {x}")
    for word, k in (("Fixed", "fixed"), ("Size", "size")):
        for x in p.get(k, []):
            print(f"  {word}: {x}")
    for r in p.get("instead", []):
        print(f"  Instead: {r['name']}. Not enough: {r['why_not']}")
    for word, k in (("Real people use it after", "live_from"), ("Looked after by", "care")):
        if full(p.get(k)):
            print(f"  {word}: {p[k]}")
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
            print(f"  {word}: {r['name']} ({', '.join(r['for'])})" + "".join(f". {said}: {r[x]}" for x, said in (("made_by", "Made by"), ("changed_by", "Wrong or called off")) if full(r.get(x))))
    for r in p.get("risks", []):
        print(f"  Risk: {r['risk']} Find out {r.get('when', 'before')} building '{r['step']}': {r['test']}")
    for n, (q, a) in enumerate(p.get("answers", {}).items(), 1):
        print(f"  Answer {n}{', their yes' if p['status'] == 'agreed' and n == p.get('agreed_in') else ''}: {q} {a}")
    for word, k in (("Assumed", "assumed"), ("Still to answer", "waiting")):
        for x in p.get(k, []):
            print(f"  {word}: {x}")
    if p.get("decision"):
        print(f"  Built the way of decision {code}-{p['decision']} (decisions.py {p['decision']} shows it)")
    for x in advice(p):
        print(f"LOOK: {x}")
    drawn = pictures(code, note, p)
    if drawn and (missing := undrawn(drawn, p)):
        print("LOOK: no blueprint diagram shows: " + ", ".join(missing))
    for x in behind(code, note, p, drawn) + sides(code, note, p, drawn) + leftover(code, p, drawn) + unheard(code, p, drawn):
        print(f"LOOK: {x}")
    if not drawn:
        print("Diagrams: none yet")


def ticked(text):
    """The finished tasks of an earlier list, {what it says: its number}. Numbers move when a plan changes, so the text counts."""
    return {" ".join(m.group(2).split()): m.group(1) for m in re.finditer(r"^\s*[-*] \[[xX]\] (R\d+)\. (.+)$", text, re.M)}


def tasks(code, note, p, done=()):
    names = {f["id"]: f for f in p["features"]}
    drawn = [f"{code}-{n} {note['diagrams'][n]['name']}" for n in sorted(pictures(code, note, p))]
    choice = s.decisions(code).get(p.get("decision", ""), {})
    out = [f"# {note['name']}: first version", "", f"Written {datetime.date.today():%Y-%m-%d} from the Cerebro blueprint {code}, agreed {p['date']}. Diagrams: {', '.join(drawn) or 'none'}" + (f". No Excalidraw needed: ask the owner for the page '{page.name}'" if drawn and (page := s.share_page(code, note)).is_file() else ""), "",
           f"**Goal:** {p['goal']}", *(f"**Worked if:** {x}" for x in p.get("success", [])), *(f"**Fixed:** {x}" for x in p.get("fixed", [])), *(f"**Size:** {x}" for x in p.get("size", [])),
           "**Now:** " + ("a part is built: the ticked tasks" if done else "nothing is built yet, only what this folder holds"),
           *(f"**Why not {r['name']}:** {r['why_not']}" for r in p.get("instead", [])), *([f"**Looked after by:** {p['care']}"] if full(p.get("care")) else []),
           "**How to use this list:** One step at a time, in this order. Tick a task only after you did its check. When a check can't pass or something is missing here, ask the owner. Build nothing from 'Not in this version'"]
    if choice.get("choice"):
        out += [f"**Approach:** {choice['choice']}, because {choice['because']}"]
        out += [f"**Must be built so that:** {x}" for x in choice.get("checks", [])]
    out += [f"**Assumed:** {x}" for x in p.get("assumed", [])]
    out += [f"**Not in this version:** {f['does']} ({f['when']}): {f['why']}" for f in p["features"] if f["when"] != "first"]
    ends = lambda x: x.strip().rstrip(".")  # noqa: E731
    parts = [f"**Person:** {r['name']}, wants {r['wants']}" for r in p["people"]]
    parts += [f"**Screen:** {r['name']} ({', '.join(r['for'])})" + (f": {ends(r['shows'])}" if full(r.get("shows")) else "") + (f". When empty or failing it says: {ends(r['says'])}" if full(r.get("says")) else "") for r in p.get("screens", [])]
    parts += [f"**Record:** {r['name']} ({', '.join(r['for'])})" + (f": {ends(r['holds'])}" if full(r.get("holds")) else "") + f". Belongs to {ends(r['owner'])}. Kept {ends(r['kept'])}" + (f". Seen by {ends(r['seen_by'])}" if full(r.get("seen_by")) else "") + "".join(f". {said}: {ends(r[x])}" for x, said in (("made_by", "Made by"), ("changed_by", "Wrong or called off")) if full(r.get(x))) for r in p.get("records", [])]
    parts += [f"**Outside service:** {r['name']} ({', '.join(r['for'])})" for r in p.get("outside", [])]
    out += ["", "## What it is made of", "", *parts]
    n = 0
    for at, r in enumerate(p["steps"], 1):
        out += ["", f"## Step {at}: {r['name']}", "", f"After it: {r['result']}", ""]
        risks = [x for x in p.get("risks", []) if x["step"] == r["name"]]
        lines = []
        if at == 1:
            lines += [f"Write down how it is today, to compare later → check: a number or a sentence with the day, for: {'; '.join(map(ends, p.get('success', [])))}"] * bool(p.get("success"))
            lines += ["What is assumed is true → check: each 'Assumed' above is asked or looked up. A wrong one goes to the owner before anything is built"] * bool(p.get("assumed"))
        lines += [f"Find out first: {x['risk']} → check: {x['test']}" for x in risks if x.get("when") != "after"]
        lines += [f"{names[i]['who']}: {names[i]['does']} ({i}{', by hand, nothing to build' if names[i].get('by_hand') else ''}) → check: {names[i]['check']}" for i in r["features"]]
        lines += [f"{r['name']} → check: {r.get('check')}"] * (not r["features"])
        for x in p.get("outside", []):  # built with the first step that needs it
            if next((y["name"] for y in p["steps"] if set(y["features"]) & set(x["for"])), None) == r["name"]:
                lines.append(f"{x['name']} is down → check: {x['if_down']}")
        lines += [f"Always true: {x['text']} → check: {x['check']}" for x in p.get("promises", []) if x["step"] == r["name"]]
        lines += [f"Find out now that it works: {x['risk']} → check: {x['test']}" for x in risks if x.get("when") == "after"]
        if r["name"] == (p.get("live_from") or p["steps"][-1]["name"]) and p.get("records"):
            lines.append(f"Before real people use it: a lost {p['records'][0]['name']} can be brought back → check: delete a test one, bring it back from a copy, and the rest is unchanged")
        if at == len(p["steps"]):
            ending = [f"{x['name']} ({ends(x['kept'])})" for x in p.get("records", []) if not re.search(r"\b(for ?ever|always|never deleted|no end)\b", x["kept"], re.I)]
            lines += [f"Nothing is kept too long: {', '.join(ending)} → check: a test entry past its time is gone everywhere, also from lists and copies"] * bool(ending)
            lines += ["The approach was kept → check: for each 'Must be built so that' above, name the file and line that does it"] * bool(choice.get("checks"))
        for x in lines:
            n += 1
            x = " ".join(x.split())
            out.append(f"- [{'x' if x in done else ' '}] R{n}. {x}")
    out += ["", "## Once it is in use", "", f"Did it work? Compare with what was written down at the start: {'; '.join(map(ends, p['success']))}"] if p.get("success") else []
    text = "\n".join(out)
    first = re.search(r"^- \[ \] (R\d+)", text, re.M)
    return text + "\n\n" + (f"**Next:** {first.group(1)}. Finish and check one step before starting the next." if first else "**Next:** every task is done.") + "\n", n


def main():
    s.need_folder()
    root, repo = s.here()
    known, args = s.notes(), sys.argv[1:]
    code = s.find(known, root, repo)
    if not code:
        sys.exit("STOP: this project has no code yet. Run project.py new first.")
    if args[:1] == ["save"]:
        s.my_turn()
    note, was = known[code], s.blueprint(code)
    allow = []
    while args[:1] == ["save"] and "--allow" in args[:-1]:
        at = args.index("--allow")
        allow.append(args[at + 1])
        del args[at:at + 2]
    if len(args) == 2 and args[0] == "save":
        try:
            p = json.loads(pathlib.Path(args[1]).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            sys.exit(f"NOT SAVED: can't read {args[1]}: {e}")
        if isinstance(p, dict):  # a saved plan that was edited holds these already
            p = {k: v for k, v in p.items() if k not in ("date", "gone")}
        wrong = form(p) or gaps(p, s.decisions(code))
        wrong += [f"the file shows {x}" for x in s.private(json.dumps(p, ensure_ascii=False), s.people(root, note["name"]), allow)]
        if wrong:
            sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:25]) + (f"\n- and {len(wrong) - 25} more" if len(wrong) > 25 else ""))
        was = p | {"date": f"{datetime.date.today():%Y-%m-%d}"} | ({"gone": gone(was, p)} if was else {})
        s.write(s.NOTES / f"{code} blueprint.json", json.dumps(was, ensure_ascii=False, indent=1) + "\n")
    elif args and not (len(args) in (2, 3) and args[0] == "tasks"):
        sys.exit("Use: blueprint.py | save FILE.json | tasks FILE.md | tasks NEW.md OLD.md")
    if not was:
        sys.exit(print("No blueprint saved."))
    if args[:1] == ["tasks"]:
        to = pathlib.Path(args[1])
        if was["status"] != "agreed":
            sys.exit("NOT WRITTEN: the user hasn't agreed to this plan yet.")
        if to.exists():
            sys.exit(f"NOT WRITTEN: {to} is there already, maybe with finished tasks. Choose another name, or ask.")
        drawn = pictures(code, note, was)
        wrong = gaps(was, s.decisions(code)) + behind(code, note, was, drawn) + sides(code, note, was, drawn) + leftover(code, was, drawn) + unheard(code, was, drawn)
        lost = {f["does"] for f in was["features"] if f["when"] == "first"} & set(undrawn(drawn, was)) if drawn else ()
        wrong += [f"no diagram shows '{x}', which is in the first version" for x in sorted(lost)]
        if wrong:
            sys.exit("NOT WRITTEN: the plan and its pictures don't say the same yet.\n" + "\n".join(f"- {w}" for w in wrong[:25]))
        try:
            done = ticked(pathlib.Path(args[2]).read_text(encoding="utf-8-sig")) if len(args) == 3 else {}
        except (OSError, ValueError) as e:
            sys.exit(f"NOT WRITTEN: can't read {args[2]}: {e}")
        text, n = tasks(code, note, was, done)
        s.write(to, text)
        print(f"Written: {to}, {n} tasks in {len(was['steps'])} steps")
        if len(args) == 3:
            kept = ticked(text)
            print(f"{len(kept)} were done and didn't change")
            for x, r in done.items():
                if x not in kept:
                    print(f"LOOK: {r} was done, and the plan changed it or dropped it: {x}")
        sys.exit()
    show(code, note, was)


main()
