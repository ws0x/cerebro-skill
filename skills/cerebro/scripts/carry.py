"""Bring the user's hand edits into a new version of a drawing. Used by publish.py.

An edit is kept only when the thing it touches is still the same in the new version, or a text that only moved.
Everything else is handed back, because guessing would lose somebody's work without a word.
"""
import collections
import copy

from shared import alike as same, look as seen

DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def cards(base, new):
    """Which card each element belongs to: {id: title} for the new drawing, {id: the texts in its card} for the old one, whose record holds no groups."""
    named = {g: e["text"] for e in new if e["type"] == "text" and e.get("fontSize") == 18 for g in e.get("groupIds") or []}
    title = {e["id"]: next((named[g] for g in e.get("groupIds") or [] if g in named), None) for e in new}
    holds = lambda r, v, up=0: r[2] <= v[2] + v[4] / 2 <= r[2] + r[4] and r[3] - up <= v[3] + v[5] / 2 <= r[3] + r[5]  # noqa: E731
    big = [v for v in base.values() if v[0] == "rectangle" and v[4] > 60 and v[5] > 40]
    big = [r for r in big if not any(o is not r and o[4] * o[5] < r[4] * r[5] and holds(r, o) for o in big)]  # a zone is no card
    words = {}
    for i, v in base.items():
        around = next((r for up in (0, 20) for r in big if holds(r, v, up)), None)  # a tag sits on the top edge
        words[i] = {o[1] for o in base.values() if o[0] == "text" and holds(around, o)} if around else set()
    return title, words


def pairs(base, new):
    """Which element of the new drawing is which of the old one. Ids can't tell: they count up, so one new card shifts them."""
    left, found = collections.defaultdict(list), {}
    title, words = cards(base, new)
    titles, before = {t for t in title.values() if t}, set().union(*words.values()) if words else set()

    def other(i, n):
        """The same place, but another card stands there now."""
        t = title[n]
        return bool(t) and t not in words[i] and (t in before or bool(words[i] & titles))
    for e in new:
        left[repr(seen(e)[:9])].append(e["id"])
    for i, v in base.items():
        row = left[repr(v[:9])]
        if n := next((n for n in row if not other(i, n)), None):
            found[i] = n
            row.remove(n)
    taken = set(found.values())
    once = lambda rows: {k: ids[0] for k, ids in rows.items() if len(ids) == 1}  # noqa: E731
    was, now = collections.defaultdict(list), collections.defaultdict(list)
    for i, v in base.items():
        if i not in found and v[0] == "text":
            was[v[1], v[6]].append(i)
    for e in new:
        if e["id"] not in taken and e["type"] == "text":
            now[e["text"], e["strokeColor"]].append(e["id"])
    now = once(now)
    found |= {i: now[k] for k, i in once(was).items() if k in now and not other(i, now[k])}
    # the same card in another place, or with its tag or icon elsewhere, as a newer kit does: its parts, in their order
    was, now, taken = collections.defaultdict(list), collections.defaultdict(list), set(found.values())
    for e in new:
        if e["id"] not in taken and e["type"] != "arrow" and title[e["id"]]:
            v = seen(e)
            now[repr([title[e["id"]], *v[:2], *v[4:9]])].append(e["id"])
    for i, v in base.items():
        mine = words[i] & titles
        if i not in found and v[0] != "arrow" and len(mine) == 1:
            was[repr([*mine, *v[:2], *v[4:9]])].append(i)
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
