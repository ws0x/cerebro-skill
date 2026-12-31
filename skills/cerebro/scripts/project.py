"""Show what Cerebro knows about this project, or register it.

python -I project.py                      the code, the diagrams so far, which may be out of date, and the next number
python -I project.py new ABC "Project Name"
python -I project.py new ABC "Project Name" --adopt    ABC files exist already and they are this project's
python -I project.py right 05             you compared diagram 05 with the code and it is still right, so it isn't marked again. --read-again when lines it cites changed
python -I project.py back 05                          the version before the last save takes its place again. Once more undoes that
python -I project.py relink ABC                       this project's server or folder changed, so it wasn't recognised any more
python -I project.py rename "New Name"                 changes the name here and in the file names, and says which pictures still show the old one
"""
import os
import pathlib
import re
import sys
import tempfile
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import share  # noqa: E402
import shared as s  # noqa: E402


def changed_by_hand(record, drawing):
    try:
        return s.edits(s.kept_shape(record), s.shape(drawing))
    except (ValueError, KeyError, TypeError):
        return ["it can't be read. The drive's version history or _Archive may have a good copy"]


def freshness(root):
    """Is this copy the project people work on today? Asks the remote, and leaves this copy untouched."""
    url = s.git("remote", "get-url", "origin", cwd=root)
    mine = s.git("rev-list", "HEAD", cwd=root).split()
    if not mine:
        return "no commits, so nothing shows how old this is"
    days = int((time.time() - int(s.git("log", "-1", "--format=%ct", cwd=root) or time.time())) / 86400)
    age = f" Its last commit is {days} days old." if days > 90 else ""
    if not url:
        return "not on a server, so there is no newer copy to compare with." + age
    head = s.git("ls-remote", "origin", "HEAD", cwd=root, timeout=12).split()
    if not head:
        return "NOT COMPARED: the server gave no answer, so this copy may be old." + age
    if head[0] == mine[0]:
        return "same as the server"
    theirs = s.git("rev-list", head[0], cwd=root).split()
    if not theirs:  # commits this copy never fetched: read only their history, in a temporary place
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            s.git("init", "-q", "--bare", t)
            s.git("fetch", "-q", "--no-tags", "--filter=tree:0", url if "://" in url or "@" in url else str((root / url).resolve()), "HEAD:refs/heads/x", cwd=t, timeout=40)
            theirs = s.git("rev-list", "refs/heads/x", cwd=t).split()
    if not theirs:
        return "NOT COMPARED: the server has commits this copy doesn't, and they could not be read." + age
    if not set(theirs) & set(mine):
        if s.git("rev-parse", "--is-shallow-repository", cwd=root) == "true":
            return "NOT COMPARED: this copy holds only part of the history." + age
        return "ASK FIRST: the server now holds a different project with no shared history. This copy may be abandoned." + age
    if s.git("rev-parse", "--is-shallow-repository", cwd=root) == "true":
        return "BEHIND, or a short copy: this copy holds only part of the history, so nobody can count." + age
    newer = len(set(theirs) - set(mine))
    return (f"BEHIND: the server's main branch has {newer} commits this copy doesn't." if newer else "has everything on the server's main branch") + age


s.need_folder()
root, repo = s.here()
finish = s.my_turn() if sys.argv[1:] else lambda: None
known = s.notes()
code = s.find(known, root, repo)
away = {c for c, _ in s.archived()}
taken = sorted({m.group(1) for f in s.DIAGRAMS.glob("*.excalidraw") if (m := s.FILE.match(f.name))} | set(known) | s.DAMAGED | away)

if sys.argv[1:2] == ["new"]:
    adopt = "--adopt" in sys.argv
    if adopt:
        sys.argv.remove("--adopt")
    if len(sys.argv) != 4:
        sys.exit('Use: project.py new ABC "Project name"')
    new, name = sys.argv[2], sys.argv[3]
    if code:
        sys.exit(f"STOP: this project already has the code {code}.")
    if why := s.bad_name(name):
        sys.exit(f"STOP: the project name: {why}.")
    if len(new) != 3 or not (new.isascii() and new.isalpha() and new.isupper()):
        sys.exit("STOP: a code is 3 capital letters.")
    if new in s.DAMAGED:
        sys.exit(f"STOP: {new} has notes that can't be read. Get a good copy back first, or choose another code.")
    if new in away and new not in known:
        sys.exit(f"STOP: {new} belongs to an archived project. Choose another code, or restore that project in the Cerebro app. Taken: {', '.join(taken)}")
    if new in taken and new not in known and not adopt:
        sys.exit(f"STOP: {new} files exist but have no notes. If they are this project's, add --adopt. If not, choose another code.")
    if new in known:
        sys.exit(f"STOP: {new} belongs to another project. Taken: {', '.join(taken)}")
    s.save_note(new, {"name": name, "repo": repo, "folder": str(root), "diagrams": {}})
    code, known = new, s.notes()

elif sys.argv[1:2] == ["relink"]:
    if len(sys.argv) != 3 or sys.argv[2] not in known:
        sys.exit(f"Use: project.py relink ABC. Known: {', '.join(sorted(known))}")
    if code:
        sys.exit(f"STOP: this project already has the code {code}.")
    code, note = sys.argv[2], known[sys.argv[2]]
    drawn = [d["commit"] for d in note["diagrams"].values() if d.get("commit")]
    if not s.same_folder(note["folder"], root) and not any(s.git("rev-parse", "--verify", "--quiet", c + "^{commit}", cwd=root) for c in drawn):
        sys.exit(f"STOP: {code} was drawn in {note['folder']}, and none of its commits is in this project. It looks like another project.")
    print(f"Joined: {code} was {note['repo'] or 'not on a server'} in {note['folder']}")
    note |= {"repo": repo, "folder": str(root)}
    s.save_note(code, note)

elif sys.argv[1:2] == ["back"]:
    number = sys.argv[2] if len(sys.argv) == 3 and code else ""
    held = s.load(s.NOTES / f"{code} proof" / f"{code}-{number}.before.json", None) if number else None
    if not held:
        sys.exit(f"STOP: there is no version before the last save of {code}-{number}. Older ones are in _Archive." if number else "Use, inside a project that has this diagram: project.py back 05")
    note = known[code]
    now = s.snapshot(code, number, note)
    target, moved = s.DIAGRAMS / s.file_name(code, number, note["name"], held["record"]["name"]), []
    try:
        for f in [f for f in s.files(code) if s.FILE.match(f.name).group(2) == number]:
            moved.append((f, s.put_away(f)))
        s.write(target, held["drawing"])
    except OSError as e:  # Windows doesn't move a file that another program holds
        for f, kept in moved:
            os.replace(kept, f)
        sys.exit(f"STOP: nothing changed. Can't replace the drawing of {code}-{number}. Is it open in another program? Close it and try again. ({e.strerror})")
    for _, kept in moved:
        print("Put away:", kept)
    if now:  # only once the older version is in place, or a failure here would lose it
        s.write(s.NOTES / f"{code} proof" / f"{code}-{number}.before.json", s.json.dumps(now, ensure_ascii=False))
    note["diagrams"][number] = held["record"]
    for x in s.BEFORE:
        kept = s.NOTES / f"{code} proof" / f"{code}-{number}{x}"
        s.write(kept, held["kept"][x]) if x in held["kept"] else kept.unlink(missing_ok=True)
    s.save_note(code, note)
    finish()  # pictures take long
    print("Back again:", target.name)
    share.update(code, note, [target])
elif sys.argv[1:2] == ["rename"]:
    if len(sys.argv) != 3 or not code:
        sys.exit('Use, inside a project that has a code: project.py rename "New Name"')
    if why := s.bad_name(sys.argv[2]):
        sys.exit(f"STOP: the project name: {why}.")
    note, moves = known[code], []
    for f in s.files(code):
        number = s.FILE.match(f.name).group(2)
        if number in note["diagrams"]:  # a file Cerebro did not make keeps its name
            to = f.with_name(s.file_name(code, number, sys.argv[2], note["diagrams"][number]["name"]))
            if to.name != f.name:
                moves.append((f, to))
    if clash := [to.name for f, to in moves if to.exists() and not to.samefile(f)] or (len({to for _, to in moves}) < len(moves) and ["two files with one number"]):
        sys.exit(f"STOP: nothing renamed. In the way: {', '.join(clash)}")
    for n, (f, to) in enumerate(moves):
        try:
            os.rename(f, to)
        except OSError as e:
            for was_there, now_there in moves[:n]:
                os.rename(now_there, was_there)
            sys.exit(f"STOP: nothing renamed. Can't rename {f.name}. Is it open in another program? Close it and try again. ({e.strerror})")
    for f, to in moves:
        print(f"Renamed: {f.name}  ->  {to.name}")
    was, note["name"] = note["name"], sys.argv[2]
    s.save_note(code, note)
    finish()
    if any((s.DIAGRAMS / "_Share").glob(f"{code}*")):
        share.update(code, note)

    def says(f):
        try:
            return s.flat(" ".join(e["text"] for e in s.json.loads(f.read_text(encoding="utf-8"))["elements"] if e["type"] == "text" and not e.get("isDeleted")))
        except (ValueError, KeyError):
            return ""  # a damaged one is named by project.py
    if old := [f"{code}-{n}" for f in s.files(code) if (n := s.FILE.match(f.name).group(2)) in note["diagrams"] and s.flat(f": {was}, ") in says(f)]:
        print(f"LOOK: inside the picture the title still says '{was}': {', '.join(old)}. Change it in their scripts, and save them again under the same numbers.")
elif sys.argv[1:2] == ["right"]:
    args = [a for a in sys.argv[2:] if a != "--read-again"]
    if len(args) != 1 or not code or args[0] not in known[code]["diagrams"]:
        sys.exit("Use, inside a project that has this diagram: project.py right 05")
    number, d = args[0], known[code]["diagrams"][args[0]]
    kept = s.NOTES / f"{code} proof" / f"{code}-{number}.md"
    if not kept.is_file() or not any(s.FILE.match(f.name).group(2) == number for f in s.files(code)):
        sys.exit(f"STOP: {code}-{number} has no file or no proof any more. Draw it again.")
    text = kept.read_text(encoding="utf-8")
    went = s.follow(root, s.kept_lines(code, number, d, root))
    text = s.renumber(text, went)
    proof = s.read_proof(text)
    if bad := [f"'{t}': {why}" for t, p in proof.items() if (why := s.weak(p, root, {t for t, q in proof.items() if not q.lower().startswith("same as")}))]:
        sys.exit("STOP: it is not right any more:\n" + "\n".join(f"- {b}" for b in bad[:12]))
    whole = {f for p in proof.values() for f in s.cited(p, root)[0] if not s.spans(p, f)}
    lined = {f for f, _, _ in (x for places in went.values() for x in places)} - whole
    changed = [f"'{t}' ({f}:{a})" for t, places in went.items() for f, (a, _), to in places if not to]
    changed += [f for f, m in (d.get("marks") or {}).items() if f not in lined and s.meaning(f, (root / f).read_bytes()) != m]
    state = s.outdated(root, d, text)
    if fresh := re.findall(r"(?:new (?:in a folder it shows|beside them)|gone from a folder it shows): [^;]+|[1-9]\d* files? changed inside [^,;]+", state):
        changed += fresh
    if changed and "--read-again" not in sys.argv:
        sys.exit("STOP: what it shows has changed: " + ", ".join(changed[:10]) + ". Read that. Is a card wrong, or one missing? Draw it again. Is everything still right? Add --read-again")
    for t, places in went.items():
        for f, (a, b), to in places:
            if not to:
                print(f"'{t}' cites {f}:{a}, which now reads: {' / '.join(x.strip() for x in s.rows((root / f).read_bytes())[a - 1:b][:3])[:160]}")
    s.write(kept, text)
    s.write(kept.with_name(f"{code}-{number}.lines.json"), s.json.dumps(s.quotes(root, text), ensure_ascii=False))
    d |= {"commit": s.git("rev-parse", "HEAD", cwd=root), "right": f"{time.strftime('%Y-%m-%d')}", "saved": time.time_ns()} | s.sources(root, text, d.get("mode", ""))
    s.save_note(code, known[code])
    print(f"{code}-{number} is confirmed as still right today.")
elif len(sys.argv) > 1:
    sys.exit(__doc__)

finish()
lost = [c for c, n in known.items() if not code and s.same_folder(n["folder"], root)]
print("Folder:  ", root)
print("Copy:    ", freshness(root))
print("Kit:     ", s.KIT if (s.KIT / "kit.py").is_file() else f"MISSING at {s.KIT}. Install the skill again")
print("Diagrams:", s.DIAGRAMS)
if not code:
    if lost:
        print(f"Code:     none, but {lost[0]} ({known[lost[0]]['name']}) was drawn in this folder, on {known[lost[0]]['repo']}. The same project under a new address? Then: project.py relink {lost[0]}")
        sys.exit()
    print("Code:     none yet. Taken:", ", ".join(taken) or "none")
    print('Next:     when the first diagram is chosen: project.py new ABC "Project Name"')
    sys.exit()
note = known[code]
print(f"Code:     {code} ({note['name']})")
print(f"Next:     {code}-{s.next_number(code, note):02d}")
there = {s.FILE.match(f.name).group(2): f.name for f in s.files(code)}
by_hand = []
for n, d in sorted(note["diagrams"].items()):
    proof = s.NOTES / f"{code} proof" / f"{code}-{n}.md"
    if n in there and (was := proof.with_name(f"{code}-{n}.shape.json")).is_file() and (did := changed_by_hand(was, s.DIAGRAMS / there[n])):
        by_hand.append(f"By hand: the user changed {code}-{n}: {'; '.join(did[:4])}{' ...' if len(did) > 4 else ''}")
    known = proof.read_text(encoding="utf-8") if proof.is_file() else ""
    print(f"  {there.pop(n, d['name'] + '  (file is gone)')} | {d['mode']} | {d['date']}{', still right on ' + d['right'] if d.get('right') else ''} | commit {d['commit'][:7] or 'none'} | {s.outdated(root, d, known, lambda: s.kept_lines(code, n, d, root))}")
for line in by_hand:
    print(line)
for name in there.values():
    print(f"  {name} | not recorded in the notes")
if note["diagrams"]:
    print("Proof and drawing scripts:", s.NOTES / f"{code} proof")
if p := s.blueprint(code):
    print(f"Blueprint: {p['status']} since {p['date']}: {p['goal']} (blueprint.py shows it)")
for n, d in sorted(s.decisions(code).items()):
    print(f"Decision: {code}-{n}, {d['status']}: {d['question']} (decisions.py {n} shows it)")
if (book := s.findings(code))["findings"]:
    still = [f for f in book["findings"].values() if f["status"] == "open"]
    moved = s.moved_findings(root, code, book)
    print(f"Findings: {len(still)} open, {sum(f['level'].startswith('1') for f in still)} to fix now" + (f". LOOK AGAIN at {len(moved)}: the code they name changed" if moved else "") + " (findings.py shows them)")
