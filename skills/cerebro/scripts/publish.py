"""Draw, check and save a diagram as CODE-NN - Project - Purpose.excalidraw. The only way Cerebro writes to the diagrams folder.

python -I publish.py ABC 05 "Login Journey" lifecycle ABC-05.py ABC-05.md

It runs the drawing script itself, so the script kept for the next update always makes the saved picture.
A new number makes a new diagram. A used number updates that diagram and keeps the old one in _Archive.
Refuses when the layout check fails, a card or arrow has no real proof, something private shows, or the saved
diagram was edited by hand since. Only after the user agreed: --over-my-edits to lose their edits,
--allow "exact text" to show one phone number, address or name.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import draw  # noqa: E402
import shared as s  # noqa: E402

flat = s.flat
HOME = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/home/\w|/Users/\w")


def parts(elements, mode=""):
    """The cards {title: dashed?}, the arrows between two things [(from, to, dashed?)], titles used twice, and arrows with a loose end."""
    boxes = {g: e for e in elements if e["type"] == "rectangle" for g in e["groupIds"] if e["width"] > 60}
    cards, name, twice = {}, {}, []
    for e in elements:
        if e["type"] != "text":
            continue
        if e.get("containerId"):
            name[e["containerId"]] = flat(e["text"])
        elif e["fontSize"] == 18 and (hit := [boxes[g] for g in e["groupIds"] if g in boxes]):
            title = flat(e["text"])
            twice += [title] if title in cards else []
            # a design may argue on a solid red card: a weakness is a reason, not a part
            cards[title] = hit[0]["strokeStyle"] == "dashed" or mode == "design" and hit[0]["backgroundColor"] == "#ffc9c9"
            name[hit[0]["id"]] = title
    arrows, loose = [], 0
    for e in (e for e in elements if e["type"] == "arrow"):
        a, b = (name.get((e.get(k) or {}).get("elementId")) for k in ("startBinding", "endBinding"))
        loose += not (a and b)
        arrows += [(a, b, e["strokeStyle"] == "dashed")] if a and b else []
    return cards, arrows, twice, loose


def unproved(elements, proof, root, mode):
    """What the proof file does not cover, and proof lines that match nothing."""
    cards, arrows, twice, _ = parts(elements, mode)
    bad = {title: why for title, p in proof.items() if (why := s.weak(p, root, {t for t, q in proof.items() if not q.lower().startswith("same as")}))}
    wrong = [f"two cards are called '{t}'. Proof is found by title, so rename one" for t in twice]
    wrong += [f"no proof for the card '{t}'" for t in cards if t not in proof]
    wrong += [f"weak proof for '{t}': {why}" for t, why in bad.items()]
    wrong += [f"'{t}' is {m.group(1).lower()}, so draw it dashed with gap=True" for t, dashed in cards.items() if not dashed and (m := s.OPEN.match(proof.get(t, "")))]
    steps = {}  # "a -> b -> c" proves both arrows
    for title, p in proof.items():
        chain = [title] if title in cards else re.split(r"\s*->\s*", title)
        steps |= {pair: p for pair in zip(chain, chain[1:])}
    for a, b, dashed in dict.fromkeys(arrows):
        if (a, b) not in steps:
            wrong.append(f"no proof for the arrow '{a} -> {b}'" + (". The proof has it the other way round" if (b, a) in steps else ""))
        elif s.OPEN.match(steps[a, b]) and not dashed and not cards.get(a) and not cards.get(b):
            wrong.append(f"the arrow '{a} -> {b}' is not a fact yet, so draw it dashed")
    known = set(cards) | {t for t in proof if t.startswith("bar:")}
    drawn = {(a, b) for a, b, _ in arrows}
    spare = [t for t in proof if t not in known and "->" not in t] + [f"{a} -> {b}" for a, b in steps if (a, b) not in drawn]
    return wrong, spare


def main():
    ap = argparse.ArgumentParser()
    for a in ("code", "number", "purpose", "mode"):
        ap.add_argument(a)
    ap.add_argument("script", type=pathlib.Path)
    ap.add_argument("proof", type=pathlib.Path)
    ap.add_argument("--over-my-edits", action="store_true")
    ap.add_argument("--allow", action="append", default=[])
    a = ap.parse_args()
    s.need_folder()
    root, repo = s.here()
    known = s.notes()
    if a.code not in known:
        sys.exit(f"NOT SAVED: {a.code} is not registered. Run project.py new first.")
    if s.find(known, root, repo) != a.code:
        sys.exit(f"NOT SAVED: {a.code} is another project. Run this from inside {known[a.code]['folder']}.")
    note = known[a.code]
    if not re.fullmatch(r"\d{2,}", a.number):
        sys.exit("NOT SAVED: write the number with two digits, such as 05.")
    for what, name in (("purpose", a.purpose), ("project name", note["name"])):
        if why := s.bad_name(name):
            sys.exit(f"NOT SAVED: the {what} is '{name}': {why}." + (' Change it with: project.py rename "New Name"' if what != "purpose" else ""))
    if flat(a.purpose).startswith(flat(note["name"])):
        sys.exit("NOT SAVED: give only the purpose, such as Big Picture. The project name is added for you.")
    label = f"{a.code}-{a.number}"
    old_files = [f for f in s.files(a.code) if s.FILE.match(f.name).group(2) == a.number]
    recorded, following = note["diagrams"].get(a.number), s.next_number(a.code, note)
    if not old_files and not recorded and int(a.number) != following:
        sys.exit(f"NOT SAVED: the next free number is {a.code}-{following:02d}.")

    hold = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    drawing = draw.make(a.script.resolve(), pathlib.Path(hold.name))
    elements = json.loads(drawing.read_text(encoding="utf-8"))["elements"]
    text = "\n".join([e["text"] for e in elements if e["type"] == "text"] + [e["link"] for e in elements if e.get("link")])
    script_text = a.script.read_text(encoding="utf-8-sig")
    wrong = []
    if not any(e["type"] == "text" and e["fontSize"] == 32 and flat(e["text"]).startswith(flat(f"{label}: {note['name']}, ")) for e in elements):
        wrong.append(f"the 32px title must read '{label}: {note['name']}, {a.purpose.lower()}'. Only the part after the comma is free")
    if any(e["type"] in ("image", "frame", "embeddable") for e in elements):
        wrong.append("it contains an image. Draw it with shapes so it stays editable")
    proof_text = a.proof.read_text(encoding="utf-8")
    names = s.people(root, note["name"])
    shown = s.private(text, names, a.allow)
    wrong += [f"the drawing shows {x}" for x in shown] + [f"the proof shows {x}" for x in s.private(proof_text, names, a.allow)]
    wrong += [f"the drawing script holds {x}" for x in s.private(script_text, names, a.allow) if x not in shown]
    if HOME.search(script_text + proof_text):
        wrong.append("the script or proof names a folder of this computer. Use paths inside the project")
    proof = s.read_proof(proof_text)
    cards, arrows, _, loose = parts(elements)
    if not cards:
        wrong.append("no cards found. Draw them with the kit's card()")
    missing, spare = unproved(elements, proof, root, a.mode)
    wrong += missing
    fine, said = draw.check(drawing)
    if not fine:
        wrong.append("the layout check fails:\n" + said[-1500:])
    if wrong:
        sys.exit("NOT SAVED:\n" + "\n".join(f"- {w}" for w in wrong[:30]) + (f"\n- and {len(wrong) - 30} more" if len(wrong) > 30 else ""))

    baseline = s.NOTES / f"{a.code} proof" / f"{label}.shape.json"
    for f in old_files:
        if a.over_my_edits:
            break
        if not baseline.is_file():
            sys.exit(f"NOT SAVED: {f.name} was not made by Cerebro, or its record is gone. Ask the user before replacing it.")
        changed = s.edits(json.loads(baseline.read_text(encoding="utf-8")), s.shape(f))
        if changed:
            sys.exit(f"NOT SAVED: the user edited {f.name}. Bring these edits into the new drawing or ask:\n" + "\n".join(f"- {c}" for c in changed[:15]) + (f"\n- and {len(changed) - 15} more" if len(changed) > 15 else ""))

    now = datetime.datetime.now()
    target = s.DIAGRAMS / s.file_name(a.code, a.number, note["name"], a.purpose)
    tmp = target.with_name(target.name + ".tmp")
    shutil.copyfile(drawing, tmp)
    for f in old_files:
        s.ARCHIVE.mkdir(exist_ok=True)
        kept = s.ARCHIVE / f"{f.stem} ({now:%Y-%m-%d %H%M%S}).excalidraw"
        again = 2
        while kept.exists():  # two saves in one second
            kept = s.ARCHIVE / f"{f.stem} ({now:%Y-%m-%d %H%M%S}, {again}).excalidraw"
            again += 1
        os.rename(f, kept)
        print("Old version kept:", kept)
    os.replace(tmp, target)
    baseline.parent.mkdir(parents=True, exist_ok=True)
    s.write(baseline, json.dumps(s.shape(target), ensure_ascii=False))
    s.write(baseline.with_name(f"{label}.md"), proof_text)
    s.write(baseline.with_name(f"{label}.py"), script_text)
    commit = s.git("rev-parse", "HEAD", cwd=root)
    rests = s.sources(root, proof_text)
    note["diagrams"][a.number] = {"name": a.purpose, "mode": a.mode, "date": f"{now:%Y-%m-%d}", "commit": commit} | rests
    s.save_note(a.code, note)
    if loose:
        print(f"LOOK: {loose} arrows don't join two cards, so nobody checked their proof. Join them with d.link, or give d.arrow both ids.")
    if spare:
        print("LOOK: these proof lines match nothing in the drawing: " + ", ".join(spare[:8]))
    print(f"Saved: {target}\nProof: {len(cards)} cards, {len(arrows)} arrows, {len(rests['sources'])} project files\nScript for the next update: {baseline.with_name(label + '.py')}")


main()
