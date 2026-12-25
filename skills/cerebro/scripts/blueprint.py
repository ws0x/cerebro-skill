"""The plan behind a blueprint: one list of names and promises that all its diagrams and the task list share.

python -I blueprint.py                    the plan, and what its diagrams don't show yet
python -I blueprint.py save plan.json     check it and keep it
python -I blueprint.py tasks FILE.md      write it as numbered tasks for whoever builds it. Never over an existing file
python -I blueprint.py tasks NEW.md OLD.md   the same after the plan changed: done work stays ticked, unless something it rests on changed

plan.json, where every list may be left out when the project has none, except people, features and steps:
{"status": "open" or "agreed", "goal": "what is better once this exists", "success": ["a number to look at later"],
 "fixed":    ["ready by 1 May", "no budget", "built by one person at weekends"],
 "people":   [{"name": "Patient", "wants": "a visit without phoning"}],
 "features": [{"id": "F1", "who": "Patient", "does": "Book a visit", "when": "first", "check": "something that can fail"},
              {"id": "F7", "who": "Patient", "does": "Pay online", "when": "later" or "never", "why": "..."}],
 "promises": [{"text": "A time is never booked twice", "check": "...", "step": "Booking works", "for": ["F1"]}],
 "screens":  [{"name": "Pick a time", "for": ["F1"], "shows": "what is on it, and the main action", "says": "what it says when empty or failing",
               "seen_by": "who can open it, and what keeps others out"}],
 "records":  [{"name": "Visit", "for": ["F1"], "holds": "patient, time, reason", "owner": "the clinic", "seen_by": "the patient and the clinic", "kept": "5 years",
               "made_by": "F1", "changed_by": "F4, or a sentence: how a mistake is corrected or it is called off"}],
 "outside":  [{"name": "SMS service", "for": ["F3"], "if_down": "what the person sees, and what happens to the work"}],
 "steps":    [{"name": "Booking works", "features": ["F1"], "result": "what someone can do after it"}],
 "risks":    [{"risk": "...", "test": "the cheapest way to find out", "step": "Booking works", "when": "before" or "after"}],
 "instead":  [{"name": "a shared calendar", "why_not": "patients would see each other"}],
 "live_from": "Booking works", "care": "who fixes it when it breaks, and what it costs each month",
 "decision": "05", "answers": {"question": "answer"}, "agreed_in": 9, "waiting": ["still to be answered"], "assumed": ["..."],
 "size": ["40 visits a day, all in the morning"], "still_right": ["a dropped word that is right where it stands"], "heard": {"3": "F2"}}

"agreed" needs "agreed_in", the number of the answer in which they say yes to the whole plan, nothing left in waiting, and a chosen decision if there is one.
It also needs, for each record, "made_by" and "changed_by": feature ids, or a sentence when it happens another way. And "instead" (what exists already, also
doing nothing, and why that is not enough), "care", and with more than one step "live_from": the step after which real people use it.
Their yes counts for the plan as it was then: after a change, a newer answer must say yes.
"heard" says for an answer that no card names where the plan follows it: a feature id, a name in the plan, a key such as "goal", or "left out: " and the reason.
May be left out: "fixed", "size", a promise's "for", and "shows", "says", "holds" and "seen_by", but whoever builds it needs the last four.
A feature may have "helps": ["Patient without a phone"] when someone else does it for them, and "by_hand": true when it
happens outside the software, such as paying cash. A step that builds nothing, such as a trial with 5 people, has
"features": [] and its own "check". A risk is tested before its step is built, or "after" when the test needs what the step builds.
"""
import datetime
import difflib
import hashlib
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
MAY = {"features": ("check", "why"), "screens": ("shows", "says", "seen_by"), "records": ("holds", "seen_by", "made_by", "changed_by"), "steps": ("check",), "risks": ("when",)}
LISTS = {"features": ("helps",), "promises": ("for",)}  # may be left out
WORDS = ("success", "fixed", "size", "waiting", "assumed", "still_right")
MUST = ("people", "features", "steps")
EMPTY = set("it this that they the a an all is are be works work working well good great fine ok okay nice always everything correctly properly right done finished ready as expected should must will yes no and or very fast easy page pages load loads now so".split())
LAYERS = set("backend frontend back front end database databases table tables db server infrastructure build create make work the a and".split())
INSIDE = set("data database table tables row rows record records saved save stored store written created api endpoint returns return response status code server backend frontend deployed called runs run in".split())  # only the builder sees this
LIKED = set("people users customers they like likes love loves use uses using happy happier satisfied better easier faster more less often lot popular successful success of with by to".split())
SMALL = set("the and for its his her our own out off per from with without into over who what when that this these has have can not all one two new".split())
NOBODY = set("everyone everybody anyone anybody people person public user users all kinds of the".split())
UNSURE = set("to be decided defined determined tbd tba n na none unknown unclear not sure yet later somehow someone somebody something we i you will see don t know it is that open nothing".split())
JUDGED = re.compile(r"\b(looks?|seems?|feels?|satisfied|happy|glad|pleased|likes?|loves?)\b|\b(no|without|any|zero)\s+(bugs?|errors?|problems?|issues?|mistakes?)\b", re.I)
OPINION = set("look looks seem seems feel feels satisfied happy glad pleased like likes love loves bug bugs error errors problem problems issue issues mistake mistakes find finds found see sees she he i we any zero without wrong user users person people tester test tests".split())
DELAYS = set("delay delays delayed late too not no enough time budget bugs running run out of money it is we are the may might could can there be".split())


def only(text, words):
    """Nothing in this text but these words, so it says nothing."""
    return set(re.findall(r"\w+", text.lower())) <= words


def vague(text):
    return len(text) < 6 or text.isascii() and len(text.split()) < 2 or only(text, EMPTY | UNSURE)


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
    if check.isascii() and JUDGED.search(check) and only(check, EMPTY | SMALL | OPINION | near({w for x in said for w in re.findall(r"\w+", x.lower())})):
        return "has a check that is an opinion. What do you do, and what do you see when it is broken?"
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
    wrong += ["'heard' must say for each answer number where the plan follows it, such as {\"3\": \"F2\"}"] * (not isinstance(p.get("heard", {}), dict) or not all(n.isdigit() and full(x) for n, x in p.get("heard", {}).items()))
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
            if why := empty_check(f.get("check", ""), f["does"], *people):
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
        if why := empty_check(r["check"], r["text"], *people):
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
    wrong += lost_answers(p)
    if p["status"] == "agreed":
        wrong += [f"it can't be agreed yet: {x}" for x in owed(p)]
        wrong += ["it can't be agreed while something is still to be answered"] * bool(p.get("waiting"))
        told, at = list(p.get("answers", {}).values()), p.get("agreed_in")
        if type(at) is not int or not 1 <= at <= len(told):
            wrong.append(f"it can't be agreed without the user's yes. Put their words in 'answers', and its number in 'agreed_in' (now 1 to {len(told)})" if told else "it can't be agreed without the user's word in 'answers'")
        elif is_yes(told[at - 1]) is False:
            wrong.append(f"answer {at} is not a yes: \"{told[at - 1]}\"")
        wrong += [f"it can't be agreed while decision {p.get('decision')} is open. Save that as chosen first"] * (decisions.get(p.get("decision"), {}).get("status") == "open")
    return wrong


YES = re.compile(r"\b(yes|yeah|yep|agreed?|approved?|go ahead|go for it|build it|do it|make the|start|ja|oui|s[ií]|sim|da|evet)\b|да|نعم|是|はい", re.I)
FINE = re.compile(r"\b(ok|okay|good|great|fine|perfect|sure|that'?s it|right|all of it)\b|好|تمام", re.I)
HOLD = re.compile(r"\b(stop|wait|hold on|not yet|not what|show me|first show|again|but|except|only)\b", re.I)


def is_yes(words):
    """True, False, or None when a person has to judge it. 'No changes, go ahead' is a yes, and 'Show me again first' isn't."""
    x = re.sub(r"\bno\W+(?:\w+\W+)?(?:changes?|objections?|questions?|problems?|issues?|remarks?|worries)\b|\b(?:not bad|never mind|don'?t change (?:anything|a thing))\b", " fine ", words.replace("\u2019", "'"), flags=re.I)
    x = re.sub(r"\b(?:not|never|no|\w+n't|cannot)\b\W+(?:\w+\W+)?(?:agreed?|approved?|yes|ok|okay|good|great|fine|perfect|sure|right|go ahead|build it|do it|start)\b", " no ", x, flags=re.I)
    refused, held = re.match(r"\W*(no|not|nope|never|nein)\b", x, re.I), HOLD.search(x)
    if YES.search(x):
        return None if refused or held else True
    return False if refused or held else True if FINE.search(x) else None


def signature(p, chosen):
    """What a yes is about, part by part, so a later change can be named. Assumptions may be cleared up without asking again."""
    parts = {k: p.get(k) for k in [*SHAPE, "goal", "success", "fixed", "size", "care", "live_from"]} | {"the decision": {k: chosen.get(k) for k in ("choice", "checks")} if chosen else None}
    return {k: hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()[:12] for k, v in parts.items() if v}


def signed(p, decisions):
    """Their yes: which answer, its words, and what the plan was then."""
    at = p["agreed_in"]
    return {"answer": at, "words": list(p["answers"].values())[at - 1], "to": signature(p, decisions.get(p.get("decision"), {}))}


def outrun(p, yes, decisions):
    """An old yes doesn't cover a new plan."""
    now = signed(p, decisions)
    if not yes or now["answer"] > yes["answer"] or now["answer"] == yes["answer"] and now["words"] != yes["words"]:
        return []
    changed = [k for k in now["to"] | yes["to"] if now["to"].get(k) != yes["to"].get(k)]
    return [f"the plan changed after their yes in answer {yes['answer']}: {', '.join(changed)}. Save it as open, show them what changed, and add their new yes to 'answers'"] if changed else []


def lost_answers(p):
    """Where 'heard' points to something that isn't there, for example to a feature that was dropped."""
    here = {s.flat(f["id"]) for f in p["features"]} | {s.flat(r[k]) for part, k in (("people", "name"), ("screens", "name"), ("records", "name"), ("outside", "name"), ("steps", "name"), ("instead", "name"), ("promises", "text"), ("risks", "risk"), ("features", "does")) for r in p.get(part, [])}
    here |= {k for k in [*SHAPE, *WORDS, "goal", "care", "live_from", "decision"] if p.get(k)} - {"waiting", "still_right"}
    for n, x in p.get("heard", {}).items():
        if not 1 <= int(n) <= len(p.get("answers", {})):
            yield f"heard: there is no answer {n}"
        elif m := re.match(r"left out\W*(.*)", x, re.I):
            if len(m.group(1).split()) < 2:
                yield f"heard: say why answer {n} is left out"
        elif not s.flat(x) in here and not all(s.flat(y) in here for y in x.split(",")):
            yield f"heard: answer {n} should be in '{x}', which is not in the plan. Name a feature id, a name, a key such as goal, or write 'left out: ' and why"


def ids_in(p, text):
    kinds = "|".join(sorted({re.escape(re.sub(r"\d+$", "", f["id"])) for f in p["features"]}))
    return re.findall(rf"\b(?:{kinds})\d+\b", text)


def by_itself(p, text):
    """It says more than which features do it, so somebody has to build that too."""
    for i in ids_in(p, text):
        text = re.sub(rf"\b{i}\b", "", text)
    return bool(re.sub(r"\b(and|or)\b|\W", "", text))


def life(p, first, built):
    """What makes a record, and what corrects it. The order of the steps follows from that."""
    wrong, known = [], {f["id"] for f in p["features"]}
    for r in p.get("records", []):
        for k in ("made_by", "changed_by"):
            if not full(text := r.get(k)):
                continue
            ids, more = ids_in(p, text), by_itself(p, text)
            wrong += [f"records: '{r['name']}' has {k} {i}, which is not a feature of the first version" for i in ids if i not in (known if more else first)]
            if not ids and vague(text):
                wrong.append(f"records: '{r['name']}' needs a feature or a sentence in '{k}'")
            if k == "made_by" and ids and not more and all(i in built for i in ids):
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
    if bare := [r["name"] for k, x in (("screens", "shows"), ("records", "holds"), ("records", "seen_by"), ("screens", "seen_by")) for r in p.get(k, []) if not full(r.get(x))]:
        yield f"whoever builds it can't tell what these show or hold, or who may see them: {', '.join(dict.fromkeys(bare))}"
    if bare := [r["name"] for r in p.get("screens", []) if not full(r.get("says"))]:
        yield f"what do these screens say when they are empty or something fails? Add 'says' to: {', '.join(bare)}"
    if p["status"] == "agreed" and is_yes(yes := list(p["answers"].values())[p["agreed_in"] - 1]) is None:
        yield f"is answer {p['agreed_in']} a yes to the whole plan? \"{yes}\""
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
    return {n: [e for e in s.load(f, {})["elements"] if not e.get("isDeleted")]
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
            elif found and (same := [r["for"] for k in ("screens", "records", "outside") for r in p.get(k, []) if s.flat(r["name"]) == s.flat(titles.get(g, ""))]):
                if missing := [i for i in min(same, key=lambda x: len(set(x) - set(found))) if i not in found]:
                    out.append(f"{code}-{n} shows '{titles[g]}' for {', '.join(found)}, and the plan also has {', '.join(missing)} there")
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
    return {"people": sorted(people), "other": sorted(rest), "longer": longer(was, p, before.get("longer", {}))}


def alone(w, more):
    """This word, for one or for many, where the word that now belongs to it is missing."""
    return re.compile(rf"\b{re.escape(w)}s?\b(?![\s-]+{re.escape(more)}s?\b)", re.I)


def longer(was, p, before):
    """'voice' became 'voice group': the old word is still in the names, so a search for dropped words misses it."""
    say = lambda plan: [r["name"] for k in ("people", "screens", "records", "outside", "steps") for r in plan.get(k, [])] + [f["does"] for f in plan["features"]]  # noqa: E731
    old, new, out = say(was), say(p), dict(before)
    for w in {w[:-1] if w.endswith("s") and len(w) > 4 else w for w in words([r for k in ("people", "screens", "records", "outside", "steps", "features") for r in was.get(k, [])]) if w.isascii()}:
        after = {m.group(1).lower() for x in new for m in re.finditer(rf"\b{re.escape(w)}s?\b(?:[\s-]+(\w+)|)", x, re.I) if m.group(1)}
        if len(after) == 1 and not after & SMALL:
            rx = alone(w, more := after.pop())
            if not any(rx.search(x) for x in new) and (sum(bool(rx.search(x)) for x in old) > 1 or any(s.flat(x) in near({w}) for x in old)):
                out[w] = more
    return {w: more for w, more in out.items() if any(re.search(rf"\b{re.escape(w)}s?[\s-]+{re.escape(more)}", x, re.I) for x in new) and not any(alone(w, more).search(x) for x in new)}


def lines(x, at=""):
    """Every text in the plan or a decision, with its place."""
    if isinstance(x, str):
        yield at, x
    for k, v in x.items() if isinstance(x, dict) else enumerate(x, 1) if isinstance(x, list) else ():
        yield from lines(v, f"{at} {k}".strip())


def leftover(code, p, drawn):
    """Where dropped or renamed words still stand: in the plan, its decision and every card and table."""
    before = p["gone"] if isinstance(p.get("gone"), dict) else {}
    right, more = {w.lower() for w in p.get("still_right", [])}, before.get("longer", {})
    old = ({w for k in ("people", "other") for w in before.get(k, [])} | set(more)) - right
    chosen = s.decisions(code).get(p.get("decision"), {})
    texts = [("the plan, " + at, x) for at, x in lines({k: v for k, v in p.items() if k not in ("answers", "gone", "still_right", "status", "date", "decision", "heard", "yes")})]
    texts += [(f"decision {p.get('decision')}, {at}", x) for at, x in lines({k: chosen[k] for k in ("question", "choice", "because", "checks") if chosen.get(k)})]
    texts += [(f"{code}-{n}", " ".join(e["text"].split())) for n, els in sorted(drawn.items()) for e in els if e["type"] == "text"]
    out = []
    for w in sorted(old):
        rx = alone(w, more[w]) if w in more else re.compile(rf"\b{re.escape(w[:-1] if w.endswith('s') and len(w) > 4 else w)}s?\b" if w.isascii() else re.escape(w), re.I)
        places = {}
        for at, x in texts:
            if m := rx.search(x):
                places.setdefault(at, []).append(("..." if m.start() > 25 else "") + x[max(0, m.start() - 25):m.end() + 25].strip() + ("..." if m.end() + 25 < len(x) else ""))
        if places:
            out.append((f"'{w}' is now '{w} {more[w]}', and the old word still stands in " if w in more else f"'{w}' was in a name you dropped or changed, and still stands in ") + "; ".join(f"{at}: \"{xs[0]}\"" + (f" and {len(xs) - 1} more" if len(xs) > 1 else "") for at, xs in places.items())
                       + f". Change it there. If every one is right, add \"{w}\" to 'still_right' in the plan")
    return out


def unheard(code, p, drawn):
    """Answers that no card names. What the user said and nobody drew is what gets forgotten."""
    named = {p.get("agreed_in"), p.get("yes", {}).get("answer"), *p.get("yes", {}).get("all", [])} | {int(n) for n in p.get("heard", {})}
    for n in drawn:
        proof = s.NOTES / f"{code} proof" / f"{code}-{n}.md"
        named |= {x for line in s.read_proof(proof.read_text(encoding="utf-8")).values() for x in s.answers(line)} if proof.is_file() else set()
    left = [(n, " ".join(a.split())) for n, a in enumerate(p.get("answers", {}).values(), 1) if n not in named]
    return ["no card names these answers of the user: " + "; ".join(f"{n} \"{a[:70]}{'...' if len(a) > 70 else ''}\"" for n, a in left)
            + ". Is each one in the plan? Then say in 'heard' where, such as {\"3\": \"F2\"}"] if drawn and left else []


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
    for n, x in p.get("heard", {}).items():
        if re.match("left out", x, re.I):
            print(f"  Answer {n} changed nothing, {x}. Tell them")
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


JOB = re.compile(r"^\s*[-*] \[([ xX])\] R(\d+)\. (.+?)(?: \u2190 (done before .+))?$", re.M)
PART = re.compile(r"^\*\*(Screen|Record|Outside service):\*\* (.+?) \(([A-Za-z]+\d+(?:, [A-Za-z]+\d+)*)\)(.*)$", re.M)
OUT = "Take out what is not in the plan any more: "


def read_list(text):
    """A task list as data: its tasks, and what they rest on."""
    head = lambda k: tuple(" ".join(x.split()) for x in re.findall(rf"^\*\*{k}:\*\* (.+)$", text, re.M))  # noqa: E731
    return {"jobs": [{"done": m.group(1) != " ", "n": m.group(2), "text": " ".join(m.group(3).split()), "note": m.group(4)} for m in JOB.finditer(text)],
            "parts": [(f"{m.group(1)} '{m.group(2)}'", set(m.group(3).split(", ")), " ".join(m.group(4).split())) for m in PART.finditer(text)],
            "way": [x.partition(", because")[0] for x in head("Approach")], "facts": {k: head(k) for k in ("Must be built so that", "Assumed", "Size", "Fixed")}}


def feature_of(text):
    """(its id, by hand) of a task that builds a feature."""
    m = re.search(r" \(([A-Za-z]+\d+)(, by hand[^)]*)?\) \u2192 check: ", text)
    return (m.group(1), bool(m.group(2))) if m else (None, False)


def rests_on(text, doc):
    """What has to stay the same for a finished task to stay finished, {what: how it was}."""
    i, by_hand = feature_of(text)
    way, facts, parts = {"the approach": doc["way"]}, doc["facts"], lambda fits: {what: said for what, ids, said in doc["parts"] if fits(what, ids)}
    if text.startswith(OUT) or by_hand or text.startswith(("Write down how it is today", "Find out first: ")):
        return {}
    if text.startswith("What is assumed is true"):
        return {"what is assumed": facts["Assumed"]}
    if text.startswith("The approach was kept"):
        return way | facts | {"Assumed": ()}
    if text.startswith("Always true: "):  # anything new can break it
        return way | parts(lambda *_: True) | {f"feature {x}": True for x in (feature_of(j["text"])[0] for j in doc["jobs"] if not j["text"].startswith(OUT)) if x}
    if i:
        return way | parts(lambda what, ids: i in ids)
    if text.startswith(("Before real people use it", "Nothing is kept too long", "A new ", "A wrong ")):
        return way | parts(lambda what, ids: what.startswith("Record"))
    return way


def carry(text, old_text):
    """The new list with what the old one says is done. Returns it with lines about what has to be checked again."""
    new, old, say = read_list(text), read_list(old_text), []
    was = [j for j in old["jobs"] if j["done"] and not j["text"].startswith(OUT) or not j["done"] and (j["note"] or j["text"].startswith(OUT))]
    kind = lambda x: feature_of(x)[0] or (x.partition(": ")[0] if x.startswith(("Always true", "Find out")) else " ".join(x.split()[:2]) if x.startswith(("What is", "Write down", "The approach", "Nothing is", "Before real", "A new", "A wrong")) else "")  # noqa: E731
    own = lambda theirs, ours: theirs[len(ours):] if theirs.startswith(ours) and re.match(r"$|\s*[(\[\u2013\u2014\u2705-]", theirs[len(ours):]) else None  # noqa: E731
    pairs = {}
    for exact in (True, False):
        for k, j in enumerate(new["jobs"]):
            if k in pairs:
                continue
            fits = [x for x in was if x not in pairs.values() and (own(x["text"], j["text"]) is not None if exact else kind(x["text"]) == kind(j["text"]))]
            close = lambda x: 1 if exact or feature_of(j["text"])[0] else difflib.SequenceMatcher(None, x["text"], j["text"], autojunk=False).ratio()  # noqa: E731
            if fits and close(best := max(fits, key=close)) > .6:
                pairs[k] = best
    out = []
    for k, j in enumerate(new["jobs"]):
        x, line = pairs.get(k), j["text"]
        if not x:
            out.append((" ", line))
            continue
        extra, a, b = own(x["text"], line), rests_on(line, old), rests_on(line, new)
        why = [w for w in (b | a) if a.get(w) != b.get(w)] + ["its own words"] * (extra is None)
        if x["done"] and not why:
            out.append(("x", line + extra))
            continue
        first = x["note"] if x["note"] and not x["done"] else f"done before as R{x['n']}. Check it again"
        why = [w for w in why if w not in first]
        out.append((" ", f"{line} \u2190 {first}" + (("; " if ": " in first else ": ") + ", ".join(why) if why else "")))
        say.append((line, out[-1][1].partition(" \u2190 ")[2]))
    left = [x for x in was if not any(x is y for y in pairs.values())]
    removed = [x["text"] if x["text"].startswith(OUT) else OUT + x["text"].partition(" \u2192 check: ")[0] + " \u2192 check: nobody can reach it any more, and every ticked task still passes its check" for x in left if feature_of(x["text"])[0] and not feature_of(x["text"])[1]]
    say += [(x["text"], f"done before as R{x['n']}, and not in the plan any more") for x in left]
    found = iter(out)
    text = JOB.sub(lambda m: (lambda y: f"- [{y[0]}] R0. {y[1]}")(next(found)), text)
    if removed:
        text = text.replace("## Step 1:", "\n".join(["## First: taken out of the plan", "", *(f"- [ ] R0. {x}" for x in removed), "", "## Step 1:"]), 1)
    count = iter(range(1, 999))
    return re.sub(r"^(- \[[ x]\] )R\d+\.", lambda m: f"{m.group(1)}R{next(count)}.", text, flags=re.M), say


def finish(text):
    first = re.search(r"^- \[ \] (R\d+)", text, re.M)
    return text + "\n\n" + (f"**Next:** {first.group(1)}. Finish and check one step before starting the next." if first else "**Next:** every task is done.") + "\n"


def tasks(code, note, p, again=False):
    names = {f["id"]: f for f in p["features"]}
    drawn = [f"{code}-{n} {note['diagrams'][n]['name']}" for n in sorted(pictures(code, note, p))]
    choice = s.decisions(code).get(p.get("decision", ""), {})
    out = [f"# {note['name']}: first version", "", f"Written {datetime.date.today():%Y-%m-%d} from the Cerebro blueprint {code}, agreed {p['date']}. Diagrams: {', '.join(drawn) or 'none'}" + (f". No Excalidraw needed: ask the owner for the page '{page.name}'" if drawn and (page := s.share_page(code, note)).is_file() else ""), "",
           f"**Goal:** {p['goal']}", *(f"**Worked if:** {x}" for x in p.get("success", [])), *(f"**Fixed:** {x}" for x in p.get("fixed", [])), *(f"**Size:** {x}" for x in p.get("size", [])),
           "**Now:** " + ("a part is built: the ticked tasks, and what says 'done before'. That one was built, then the plan changed what it rests on: make it fit and do its check again" if again else "nothing is built yet, only what this folder holds"),
           *(f"**Why not {r['name']}:** {r['why_not']}" for r in p.get("instead", [])), *([f"**Looked after by:** {p['care']}"] if full(p.get("care")) else []),
           "**How to use this list:** One step at a time, in this order. Tick a task only after you did its check. When a check can't pass or something is missing here, ask the owner. Build nothing from 'Not in this version'"]
    if choice.get("choice"):
        out += [f"**Approach:** {choice['choice']}, because {choice['because']}"]
        out += [f"**Must be built so that:** {x}" for x in choice.get("checks", [])]
    out += [f"**Assumed:** {x}" for x in p.get("assumed", [])]
    out += [f"**Not in this version:** {f['does']} ({f['when']}): {f['why']}" for f in p["features"] if f["when"] != "first"]
    ends = lambda x: x.strip().rstrip(".")  # noqa: E731
    parts = [f"**Person:** {r['name']}, wants {r['wants']}" for r in p["people"]]
    parts += [f"**Screen:** {r['name']} ({', '.join(r['for'])})" + (f": {ends(r['shows'])}" if full(r.get("shows")) else "") + (f". When empty or failing it says: {ends(r['says'])}" if full(r.get("says")) else "") + (f". Who can open it: {ends(r['seen_by'])}" if full(r.get("seen_by")) else "") for r in p.get("screens", [])]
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
        for x in p.get("records", []):  # what no feature does, somebody still has to build
            steps = [k for k, y in enumerate(p["steps"], 1) if set(y["features"]) & set(x["for"])]
            if full(x.get("made_by")) and by_itself(p, x["made_by"]) and at == steps[0]:
                lines.append(f"A new {x['name']}: {ends(x['made_by'])} → check: one came about in just this way, with everything it should hold")
            fixed_in = max([k for k, y in enumerate(p["steps"], 1) if set(y["features"]) & set(ids_in(p, x.get("changed_by", "")))], default=steps[0])
            if full(x.get("changed_by")) and by_itself(p, x["changed_by"]) and at == fixed_in:
                lines.append(f"A wrong {x['name']}, or one that is called off: {ends(x['changed_by'])} → check: put a mistake in, correct it in just this way, and no page or list shows the mistake any more")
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
        out += [f"- [ ] R{k}. {' '.join(x.split())}" for k, x in enumerate(lines, n + 1)]
        n += len(lines)
    out += ["", "## Once it is in use", "", f"Did it work? Compare with what was written down at the start: {'; '.join(map(ends, p['success']))}"] if p.get("success") else []
    return "\n".join(out)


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
            p = {k: v for k, v in p.items() if k not in ("date", "gone", "yes")}
        yes = was.get("yes") or (signed(was, s.decisions(code)) if was.get("status") == "agreed" else None)
        wrong = form(p) or gaps(p, s.decisions(code)) or (outrun(p, yes, s.decisions(code)) if p["status"] == "agreed" else [])
        wrong += [f"the file shows {x}" for x in s.private(json.dumps(p, ensure_ascii=False), s.people(root, note["name"]), allow)]
        if wrong:
            sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:25]) + (f"\n- and {len(wrong) - 25} more" if len(wrong) > 25 else ""))
        was = p | {"date": f"{datetime.date.today():%Y-%m-%d}"} | ({"gone": gone(was, p)} if was else {})
        if p["status"] == "agreed":
            yes = signed(p, s.decisions(code)) | {"all": sorted({*(yes or {}).get("all", []), *([yes["answer"]] if yes else []), p["agreed_in"]})}
        was |= {"yes": yes} if yes else {}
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
        if not drawn:
            sys.exit("NOT WRITTEN: this plan has no picture yet. Draw Scope and Roadmap first, or one diagram with both when it is small.")
        wrong = gaps(was, s.decisions(code)) + outrun(was, was.get("yes"), s.decisions(code)) + behind(code, note, was, drawn) + sides(code, note, was, drawn) + leftover(code, was, drawn) + unheard(code, was, drawn)
        lost = {f["does"] for f in was["features"] if f["when"] == "first"} & set(undrawn(drawn, was))
        wrong += [f"no diagram shows '{x}', which is in the first version" for x in sorted(lost)]
        if wrong:
            sys.exit("NOT WRITTEN: the plan and its pictures don't say the same yet.\n" + "\n".join(f"- {w}" for w in wrong[:25]))
        try:
            old = pathlib.Path(args[2]).read_text(encoding="utf-8-sig") if len(args) == 3 else ""
        except (OSError, ValueError) as e:
            sys.exit(f"NOT WRITTEN: can't read {args[2]}: {e}")
        text, say = carry(tasks(code, note, was, "- [x]" in old.lower()), old) if old else (tasks(code, note, was), [])
        s.write(to, finish(text))
        jobs = read_list(text)["jobs"]
        print(f"Written: {to}, {len(jobs)} tasks in {len(was['steps'])} steps")
        if len(args) == 3:
            print(f"{sum(j['done'] for j in jobs)} stay ticked")
            for x, why in say:
                print(f"LOOK: {x.partition(' → check: ')[0]}: {why}")
            if any(j["done"] and feature_of(j["text"])[0] for j in read_list(old)["jobs"]):
                for n, els in sorted(drawn.items()):
                    if any(re.search(r"nothing is built yet", " ".join(e["text"].split()), re.I) for e in els if e["type"] == "text"):
                        print(f"LOOK: {code}-{n} still says 'Nothing is built yet'. Say in its subtitle what is built")
        sys.exit()
    show(code, note, was)


if __name__ == "__main__":
    main()
