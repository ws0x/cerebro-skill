"""Bring the user's hand edits into a new version of a drawing. Used by publish.py.

An edit is kept only when the thing it touches is still the same in the new version, or a text that only moved.
Everything else is handed back, because guessing would lose somebody's work without a word.
"""
import collections
import copy

from shared import alike as same, look as seen

DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def pairs(base, new):
    """Which element of the new drawing is which of the old one. Ids can't tell: they count up, so one new card shifts them."""
    left, found = collections.defaultdict(list), {}
    for e in new:
        left[repr(seen(e)[:9])].append(e["id"])
    for i, v in base.items():
        if left[repr(v[:9])]:
            found[i] = left[repr(v[:9])].pop(0)
    taken = set(found.values())
    words = lambda rows: {k: ids[0] for k, ids in rows.items() if len(ids) == 1}  # noqa: E731
    was, now = collections.defaultdict(list), collections.defaultdict(list)
    for i, v in base.items():
        if i not in found and v[0] == "text":
            was[v[1], v[6]].append(i)
    for e in new:
        if e["id"] not in taken and e["type"] == "text":
            now[e["text"], e["strokeColor"]].append(e["id"])
    now = words(now)
    found |= {i: now[k] for k, i in words(was).items() if k in now}
    # the same shapes in the same order, only elsewhere: a newer kit puts a tag or an icon in another place
    was, now, taken = collections.defaultdict(list), collections.defaultdict(list), set(found.values())
    for i, v in base.items():
        if i not in found and v[0] not in ("text", "arrow"):
            was[repr([v[0], *v[4:9]])].append(i)
    for e in new:
        if e["id"] not in taken and e["type"] not in ("text", "arrow"):
            v = seen(e)
            now[repr([v[0], *v[4:9]])].append(e["id"])
    return found | {i: n for k, ids in was.items() if len(ids) == len(now[k]) for i, n in zip(ids, now[k])}


def carry(base, user, new):
    """base: what was saved {id: seen}. user and new: lists of elements. Returns (elements, edits kept in words, edits that don't fit)."""
    user = [e for e in user if not e.get("isDeleted")]
    mine, ids = {e["id"]: e for e in user}, pairs(base, new)
    out, kept, stuck = [copy.deepcopy(e) for e in new], [], []
    at = {e["id"]: k for k, e in enumerate(out)}
    say = lambda what, v: f"{what} {v[0]} {(v[1] or '')[:40]!r}"  # noqa: E731
    groups = {}
    for i, n in ids.items():
        if i in mine:
            groups.update(zip(mine[i].get("groupIds") or [], out[at[n]].get("groupIds") or []))
    gone, extra = set(), [e for e in user if e["id"] not in base]
    for i, v in base.items():
        n = ids.get(i)
        if i not in mine:
            if n:
                gone.add(n)
                kept.append(say("removed", v))
            elif any(e["type"] == v[0] and (v[1] and e.get("text") == v[1] or abs(e["x"] - v[2]) <= 2 and abs(e["y"] - v[3]) <= 2) for e in new):
                stuck.append(say("removed", v))
        elif not same(v, now := seen(mine[i])):
            if n:
                fresh, old = copy.deepcopy(mine[i]), out[at[n]]
                fresh |= {"id": n, "x": old["x"] + now[2] - v[2], "y": old["y"] + now[3] - v[3], "groupIds": old["groupIds"]}
                if "/blob/" in (fresh.get("link") or "/blob/"):
                    fresh["link"] = old.get("link")
                out[at[n]] = fresh
                kept.append(say("changed", [v[0], now[1] or v[1]]))
            elif not any(same(now, seen(e)) for e in new):  # otherwise the script has this edit already
                stuck.append(say("changed", [v[0], now[1] or v[1]]))
    # what the user added goes in front of the same neighbour as before, so a background stays a background
    order = [e["id"] for e in user]
    for e in extra:
        if any(same(seen(e), seen(o)) for o in new):
            continue
        fresh = copy.deepcopy(e) | {"id": "u-" + e["id"], "groupIds": [groups.get(g, g) for g in e.get("groupIds") or []]}
        ids[e["id"]] = fresh["id"]
        after = next((ids[i] for i in order[order.index(e["id"]) + 1:] if i in base and i in ids), None)
        spot = next((k for k, o in enumerate(out) if o["id"] == after), len(out))
        out.insert(spot, fresh)
        kept.append(say("added", seen(e)))
    changed = {ids[i] for i in mine if i in ids and (i not in base or not same(base[i], seen(mine[i])))}
    out = [e for e in out if e["id"] not in gone]
    there = {e["id"]: e for e in out}
    for e in out:  # ids inside the user's elements still point into the old drawing
        if e["id"] in changed:
            if e.get("containerId"):
                e["containerId"] = ids.get(e["containerId"])
            for end in ("startBinding", "endBinding"):
                if e.get(end):
                    e[end]["elementId"] = ids.get(e[end]["elementId"])
        if e.get("containerId") not in there:
            e["containerId"] = None
        for end in ("startBinding", "endBinding"):
            if e.get(end) and e[end]["elementId"] not in there:
                e[end] = None
        e["boundElements"] = []
    for e in out:
        for kind, target in [("text", e.get("containerId") if e["type"] == "text" else None)] + [("arrow", (e.get(end) or {}).get("elementId")) for end in ("startBinding", "endBinding")]:
            if target and {"type": kind, "id": e["id"]} not in there[target]["boundElements"]:
                there[target]["boundElements"].append({"type": kind, "id": e["id"]})
    for k, e in enumerate(out):
        e["index"] = "a" + "".join(DIGITS[d] for d in (k // 3844, k // 62 % 62, k % 62)) + "V"
    return out, kept, stuck
