"""What is worth doing now, in all projects at once: findings, decisions and tickets in one order. It changes no project.

python -I next.py                                  the shortlist, from any folder
python -I next.py ABC XYZ                          only these projects
python -I next.py later "ABC finding:ID" 2027-02-01 "why"   the user said "not now": hide it until that day
python -I next.py now "ABC finding:ID"             show it again

The order is a start, not a verdict: what is being lost, what is broken, the rest of "fix now", what waits for the user
or is urgent, then what is planned. Small things are only counted. Check the top ones today before you name them.
"""
import concurrent.futures
import datetime
import json
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

RANK = ("LOSING", "BROKEN", "FIX NOW", "WAITS", "PLANNED", "NOT BUILT")
LOST = ("no-history", "one-copy")  # each day it stays, there is more to lose
MOST, EACH = 8, 2  # on the shortlist, and from one project
QUIET, FEW = 2, 3  # days without a change before work counts as left behind, and changed files that are worth a line


def things(code, book, decided, tickets):
    """Everything open in one project, as {id, rank, title, ...}, and how many small ones are left out."""
    out, small, has = [], 0, {}
    sent = {t: x for t, x in tickets.items() if x["status"] == "sent"}
    for t, x in sent.items():
        for r in x.get("from", []):
            has[r] = x["id"]
    for i, f in book["findings"].items():
        if f["status"] != "open":
            continue
        level = f["level"][0]
        if level in "34":
            small += 1
            continue
        rank = 4 if level == "2" else 0 if f["kind"] in LOST or f.get("loses_data") else 1 if f["kind"] == "broken-now" else 2
        out.append({"id": f"{code} finding:{i}", "rank": rank, "title": f["title"], "since": f["first"], "proof": f["evidence"], "fix": f["fix"], "against": f["objection"],
                    "kind": f["kind"], "loses": f.get("loses_data"), "parts": {s.flat(p) for p in f["parts"]}, "key": i, "ticket": has.get(f"finding:{i}")})
    for n, d in decided.items():
        if d["status"] == "open" or d.get("waiting"):
            out.append({"id": f"{code} decision:{n}", "rank": 3, "title": d["question"], "fix": "Answer: " + "; ".join(d.get("waiting") or ["which option?"])})
        elif left := [c for k, c in enumerate(d.get("checks", []), 1) if not any(str(r["check"]) == str(k) and r["state"] == "done" for r in (d.get("checked") or {}).get("results", []))]:
            out.append({"id": f"{code} decision:{n}", "rank": 5, "title": d["question"], "fix": f"{len(left)} of {len(d['checks'])} checks are not shown to be done. First: {left[0]}",
                        "ticket": next((has[r] for r in has if r.startswith(f"decision:{n}#")), None)})
    for t, x in sent.items():
        if any(r.startswith(("finding:", "decision:")) for r in x.get("from", [])):
            continue  # it stands beside its finding or decision
        if x.get("priority") in ("low", "medium"):
            small += 1
            continue
        out.append({"id": f"{code} ticket:{x['id']}", "rank": 3 if x.get("priority") in ("urgent", "high") else 4, "title": x["title"], "since": x.get("date"),
                    "fix": x.get("goal", ""), "waits": x.get("blocked_by"), "ticket": x["id"]})
    return out, small


def only_here(root, in_git):
    """Work that one broken disk would take, or None. Only what nobody touched for some days: the rest is somebody working."""
    if not in_git:
        return "it isn't in Git"
    if not s.git("remote", cwd=root):
        return "Git is there, but no server has a copy"
    now, say = datetime.datetime.now().timestamp(), []
    rows = s.git_bytes("--no-optional-locks", "status", "--porcelain", "-z", "--no-renames", cwd=root).decode("utf-8", "replace")  # not git(): it strips, and the first line can start with a space
    files = [r[3:] for r in rows.split("\0") if r]
    times, count = [f.stat().st_mtime for name in files if (f := root / name).exists()], len(files)
    if count >= FEW and (not times or now - max(times) > QUIET * 86400):
        say.append(f"{count} changed files" + (f", the newest from {datetime.date.fromtimestamp(max(times)):%Y-%m-%d}" if times else ""))
    days = s.git("log", "--branches", "--not", "--remotes", "--format=%ct %cs", cwd=root).split("\n")
    old = [d.split()[1] for d in days if d and now - int(d.split()[0]) > QUIET * 86400]
    if old:
        say.append(f"{len(old)} commits that no server branch holds, the newest from {max(old)}")
    return "; ".join(say) or None


def look(code, note):
    """All that is known about one project. A damaged file stops this project, not the others."""
    try:
        book, decided = s.findings(code), s.decisions(code)
        out, small = things(code, book, decided, s.load(s.NOTES / f"{code} tickets.json", {"tickets": {}})["tickets"])
        folder = pathlib.Path(note["folder"]) if note["folder"] else None
        if not folder or not folder.is_dir():
            return out, small, "gone", None
        top = s.git("rev-parse", "--show-toplevel", cwd=folder)
        moved = s.moved_findings(pathlib.Path(top or folder), code, book)
        for x in out:
            x["moved"] = moved.get(x.get("key"))
        known = any(f["kind"] == "no-history" and f["status"] != "fixed" for f in book["findings"].values())
        return out, small, "", None if known else only_here(pathlib.Path(top or folder), bool(top))
    except SystemExit as e:
        return [], 0, f"LOOK: {e}", None
    except (KeyError, TypeError, AttributeError, ValueError, OSError) as e:
        return [], 0, f"LOOK: the notes of {code} can't be read: {type(e).__name__} {e}", None


def together(rows):
    """One act may repair the same thing in several projects: same kind, and a part with the same name. The first one carries the rest."""
    out = []
    for x in rows:
        first = next((y for y in out if x.get("kind") and y.get("kind") == x["kind"] and y["id"][:3] != x["id"][:3] and y["parts"] & x["parts"]), None)
        if first:
            first.setdefault("also", []).append(x)
        else:
            out.append(x)
    return out


def tell(n, x, known):
    code = x["id"][:3]
    print(f"\n{n}. [{RANK[x['rank']]}] {known[code]['name']}: {x['title']}\n   {x['id']}")
    for name, key in (("Proof", "proof"), ("Do", "fix"), ("Against it", "against")):
        if x.get(key):
            print(f"   {name}: {x[key]}")
    more = [f"since {x['since']}" if x.get("since") else "", f"ticket {x['ticket']}" if x.get("ticket") else "", f"waits for {', '.join(x['waits'])}" if x.get("waits") else "",
            f"state {known[code]['state']}" if known[code].get("state") else ""]
    if any(more):
        print("   " + " | ".join(m for m in more if m))
    if x.get("moved"):
        print(f"   LOOK AGAIN: {', '.join(x['moved'])} says something else now. It may be fixed")
    for y in x.get("also", []):
        print(f"   ONE CAUSE? {known[y['id'][:3]]['name']}: {y['title']} ({y['id']}). Both name: {', '.join(sorted(x['parts'] & y['parts']))}")
    print(f"   Folder: {known[code]['folder'] or 'not known'}")


def main():
    s.need_folder()
    known, args, path = s.notes(), sys.argv[1:], s.NOTES / "next.json"
    today = f"{datetime.date.today():%Y-%m-%d}"
    if args[:1] in (["later"], ["now"]):
        s.my_turn()
        hidden = s.load(path, {})
        if args[0] == "now" and len(args) == 2:
            if args[1] not in hidden:
                sys.exit(f"STOP: {args[1]} isn't hidden")
            del hidden[args[1]]
            s.write(path, json.dumps(hidden, ensure_ascii=False, indent=1) + "\n")
            sys.exit(print(f"Back on the list: {args[1]}"))
        if args[0] == "now" or len(args) != 4:
            sys.exit(__doc__)
        _, ident, day, why = args
        code = ident[:3]
        if code not in known or ident not in [x["id"] for x in look(code, known[code])[0]]:
            sys.exit(f"STOP: nothing open is called {ident}. Copy the name from the list")
        try:
            fine = datetime.date.fromisoformat(day) > datetime.date.today() and len(day) == 10
        except ValueError:
            fine = False
        if not fine:
            sys.exit("STOP: the day must come after today, such as 2027-02-01. For never: findings.py accept, with the reason")
        if not why.strip():
            sys.exit("STOP: say why, in the user's words")
        if leak := s.private(why, s.people(pathlib.Path(known[code]["folder"] or "."), known[code]["name"])):
            sys.exit(f"NOT SAVED: the text shows {leak[0]}")
        hidden[ident] = {"until": day, "why": " ".join(why.split()), "said": today}
        s.write(path, json.dumps(hidden, ensure_ascii=False, indent=1) + "\n")
        sys.exit(print(f"Hidden until {day}: {ident}"))
    if wrong := [a for a in args if a not in known]:
        sys.exit(f"STOP: no project {', '.join(wrong)}. There are: {', '.join(sorted(known)) or 'none yet'}")

    codes = sorted(args or known)
    done = [c for c in codes if known[c].get("state") == "done" and not args]
    codes = [c for c in codes if c not in done]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        seen = dict(zip(codes, pool.map(lambda c: look(c, known[c]), codes)))
    hidden = {i: h for i, h in s.load(path, {}).items() if h["until"] > today}
    rows, later, asleep = [], [], 0
    for c in codes:
        for x in seen[c][0]:
            if x["id"] in hidden:
                later.append(x)
            elif known[c].get("state") == "paused" and x["rank"] and not args:
                asleep += 1  # a pause stops the work, not the loss
            else:
                rows.append(x)
    def order(x):
        return x["rank"], known[x["id"][:3]].get("state") != "active", bool(x.get("waits")), -len(x.get("also", [])), not x.get("loses"), x.get("since") or "9", x["id"]
    rows = sorted(together(sorted(rows, key=order)), key=order)  # again, because one act that helps three projects goes first
    shown, full = [], {}
    for x in rows:
        c = x["id"][:3]
        if len(shown) < MOST and (args or full.get(c, 0) < EACH):
            shown.append(x)
            full[c] = full.get(c, 0) + 1
    print(f"Looked at {len(codes)} projects" + (f", {len(done)} finished ones left out" if done else "") + f", {today}")
    if codes and not any(known[c].get("state") for c in known):
        print("No project is marked active or paused, so all of them count the same. Cerebro Desktop can mark them.")
    for n, x in enumerate(shown, 1):
        tell(n, x, known)
    if not rows:
        print("\nNothing open is saved. That is not proof that all is well: `audit` looks for weak points.")
    rest = [f"{len(rows) - len(shown)} more like these" if len(rows) > len(shown) else "", f"{n} small ones" if (n := sum(seen[c][1] for c in codes)) else "", f"{asleep} in paused projects" if asleep else ""]
    if any(rest):
        print("\nNot shown: " + ", ".join(r for r in rest if r))
    for x in later:
        print(f"Not now, until {hidden[x['id']]['until']}: {x['id']} | {hidden[x['id']]['why']}")
    if left := [c for c in codes if seen[c][3]]:
        print("\nONLY ON THIS COMPUTER (counted just now. A merged branch can look unmerged, so look before you say so)")
        for c in left:
            print(f"  {c} {known[c]['name']}: {seen[c][3]} | {known[c]['folder']}")
    for c in codes:
        if seen[c][2]:
            print(f"{c}: its folder isn't on this computer: {known[c]['folder'] or 'none saved'}" if seen[c][2] == "gone" else seen[c][2])
    if bare := [c for c in codes if not (s.NOTES / f"{c} findings.json").is_file()]:
        print(f"\nNo findings were ever saved for: {', '.join(bare)}")


if __name__ == "__main__":
    main()
