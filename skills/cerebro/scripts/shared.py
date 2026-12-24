"""Where things live, and the project notes. The notes sit beside the diagrams so a skill update can't wipe them."""
import json
import os
import pathlib
import re
import subprocess
import sys

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8", errors="replace")

# In the user's home, because a skill update replaces the skill's own folder
SETTINGS = pathlib.Path(os.environ.get("CEREBRO_HOME") or pathlib.Path.home() / ".cerebro-skill") / "settings.json"
KIT = pathlib.Path(os.environ.get("CEREBRO_KIT") or pathlib.Path(__file__).resolve().parent.parent / "kit")


def settings():
    try:
        found = json.loads(SETTINGS.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        sys.exit(f"STOP: can't read {SETTINGS}: {e}")
    return found if isinstance(found, dict) else {}


def diagrams_folder():
    chosen = os.environ.get("CEREBRO_DIAGRAMS") or settings().get("diagrams")
    return pathlib.Path(chosen) if chosen else None


DIAGRAMS = diagrams_folder()
NOTES, ARCHIVE = (DIAGRAMS / "_Cerebro", DIAGRAMS / "_Archive") if DIAGRAMS else (None, None)
FILE = re.compile(r"([A-Z]{3})-(\d{2,})\b.*\.excalidraw$")


def git(*args, cwd=None):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def here(folder="."):
    """The project's folder and its GitHub name, if it has one. Any login inside the remote address is dropped."""
    folder = pathlib.Path(folder).resolve()
    root = pathlib.Path(git("rev-parse", "--show-toplevel", cwd=folder) or folder)
    hit = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", git("remote", "get-url", "origin", cwd=root))
    return root, hit.group(1).lower() if hit else ""


def need_folder():
    if not DIAGRAMS:
        sys.exit("STOP: first run. Ask the user where to save diagrams, then run: setup.py folder \"PATH\"")
    if not DIAGRAMS.is_dir():
        sys.exit(f"STOP: {DIAGRAMS} is not there. Is the drive connected? To use another folder: setup.py folder \"PATH\"")


def bad_name(name):
    """Why this can't be part of a file name on every system, or None."""
    if not 1 <= len(name.split()) <= 5 or len(name) > 60 or name != " ".join(name.split()):
        return "use 1 to 5 plain words"
    if re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or name.endswith("."):
        return 'it can\'t hold < > : " / \\ | ? * or end with a dot'


def file_name(code, number, project, purpose):
    """ABC-01 - Project Name - Purpose.excalidraw. Windows allows no colon in a file name."""
    return f"{code}-{number} - {project} - {purpose}.excalidraw"


def notes():
    found = {}
    for f in sorted(NOTES.glob("???.json")):
        found[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    return found


def write(path, text):
    """Through a temporary file, so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def save_note(code, note):
    write(NOTES / f"{code}.json", json.dumps(note, ensure_ascii=False, indent=1) + "\n")


def same_folder(a, b):
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def find(all_notes, root, repo):
    """By GitHub name first, because worktrees and other computers use other folders."""
    for code, n in all_notes.items():
        if (repo and n.get("repo") == repo) or (not (repo and n.get("repo")) and same_folder(n["folder"], root)):
            return code
    return None


def files(code):
    return sorted(f for f in DIAGRAMS.glob(f"{code}-*.excalidraw") if FILE.match(f.name))


def next_number(code, note):
    """Never reuses a number, also when its diagram was deleted."""
    used = [int(n) for n in note.get("diagrams", {})]
    for folder in (DIAGRAMS, ARCHIVE):
        used += [int(m.group(2)) for f in folder.glob(f"{code}-*.excalidraw") if (m := FILE.match(f.name))]
    return max(used, default=0) + 1


def outdated(root, diagram):
    """Did a file behind this diagram change since it was drawn? A changed file is a reason to look, not proof of an error."""
    if diagram.get("mode") == "change":
        return "a snapshot of one change"
    sources, commit = diagram.get("sources") or [], diagram.get("commit")
    if not sources or not commit or not git("rev-parse", "--verify", "--quiet", commit + "^{commit}", cwd=root):
        return "can't tell if it is current"
    changed = git("-c", "core.quotepath=false", "diff", "--name-only", "--relative", commit, "--", *sources, cwd=root).splitlines()
    if not changed:
        return "its files are unchanged"
    return f"LOOK AGAIN: {len(changed)} of {len(sources)} files changed: " + ", ".join(changed[:4]) + (" ..." if len(changed) > 4 else "")


def shape(path):
    """What a person can see in a drawing. Excalidraw rewrites a file when it is only opened, so bytes prove nothing."""
    keep = ("type", "text", "x", "y", "width", "height", "strokeColor", "backgroundColor", "strokeStyle")
    return {e["id"]: [e.get(k) for k in keep] for e in json.loads(path.read_text(encoding="utf-8"))["elements"] if not e.get("isDeleted")}


def edits(old, new):
    out = [f"added {new[i][0]} {(new[i][1] or '')[:40]!r}" for i in new.keys() - old.keys()]
    out += [f"removed {old[i][0]} {(old[i][1] or '')[:40]!r}" for i in old.keys() - new.keys()]
    for i in old.keys() & new.keys():
        a, b = old[i], new[i]
        if a[:2] != b[:2] or a[6:] != b[6:] or any(abs(p - q) > 2 for p, q in zip(a[2:6], b[2:6])):
            out.append(f"changed {b[0]} {(b[1] or a[1] or '')[:40]!r}")
    return out


PRIVATE = {
    "an email address": r"[\w.+-]+@[\w-]+\.[a-z]{2,}",
    "an IP address": r"(?<![\d.])(?!127\.0\.0\.1|0\.0\.0\.0)(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}(?![\d.])",
    "a key or token": r"\b(?:sk|pk|rk)[-_][\w-]{16,}|\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[A-Z0-9]{16}|\bAIza[\w-]{30,}|\beyJ[\w-]{10,}\.[\w-]{10,}|-----BEGIN",
    "a login inside an address": r"\w+://[^/\s:@]+:[^/\s@]+@",
}


def private(text):
    return [f"{what}: {m.group()[:4]}..." for what, rx in PRIVATE.items() for m in re.finditer(rx, text)]
