"""Where things live, and the project notes. The notes sit beside the diagrams so a skill update can't wipe them."""
import atexit
import collections
import contextlib
import datetime
import difflib
import hashlib
import json
import os
import pathlib
import re
import secrets
import subprocess
import sys
import time
import unicodedata
import urllib.parse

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


def git_bytes(*args, cwd=None, timeout=20):
    """Git's answer, or nothing when it fails. It never stops to ask for a password."""
    quiet = {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "GIT_SSH_COMMAND": os.environ.get("GIT_SSH_COMMAND", "ssh -o BatchMode=yes")}
    try:
        r = subprocess.run(["git", *args], capture_output=True, stdin=subprocess.DEVNULL, cwd=cwd, timeout=timeout, env=os.environ | quiet)
    except (OSError, subprocess.TimeoutExpired):
        return b""
    return r.stdout if r.returncode == 0 else b""


def git(*args, cwd=None, timeout=20):
    return git_bytes(*args, cwd=cwd, timeout=timeout).decode("utf-8", "replace").strip()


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
    if not 1 <= len(name.split()) <= 5 or len(name) > 60 or len(name.encode()) > 100 or name != " ".join(name.split()):
        return "use 1 to 5 plain words, not too long"
    if re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or name.endswith("."):
        return 'it can\'t hold < > : " / \\ | ? * or end with a dot'


def file_name(code, number, project, purpose):
    """ABC-01 - Project Name - Purpose.excalidraw. Windows allows no colon in a file name."""
    return f"{code}-{number} - {project} - {purpose}.excalidraw"


DAMAGED, said = set(), []  # codes whose notes can't be read. They stay taken


def notes():
    found = {}
    for f in sorted(NOTES.glob("???.json")):
        try:
            found[f.stem] = json.loads(f.read_text(encoding="utf-8"))
            found[f.stem]["diagrams"], found[f.stem]["folder"]
        except (ValueError, KeyError, TypeError):
            found.pop(f.stem, None)
            DAMAGED.add(f.stem)
    if DAMAGED and not said:
        said.append(1)
        print(f"LOOK: can't read {', '.join(f'{c}.json' for c in sorted(DAMAGED))} in {NOTES}. Tell the user: the drive's version history may have a good copy.")
    return found


def write(path, text):
    """Through a temporary file, so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    if isinstance(text, bytes):
        tmp.write_bytes(text)
    else:
        tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def load(path, empty):
    """What a file of notes holds. A damaged one is never taken for an empty one, or the next save would wipe it."""
    if not path.is_file():
        return empty
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        sys.exit(f"STOP: can't read {path}. It is damaged. Tell the user: the drive's version history may have a good copy.")


def my_turn(wait=60):
    """One save at a time, so two sessions don't write over each other's notes. Ends with the program, or when you call what it returns."""
    lock = NOTES / "saving.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    until, mine = time.time() + wait, secrets.token_hex(8)
    while True:
        try:
            with os.fdopen(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY), "w") as f:
                f.write(mine)
            break
        except (FileExistsError, PermissionError):
            with contextlib.suppress(OSError):
                if time.time() - lock.stat().st_mtime > 120:  # left behind by a crash
                    lock.unlink()
                    continue
            if time.time() > until:
                sys.exit(f"NOT SAVED: another session is saving. Try again. If none is running, delete {lock}")
            time.sleep(.1)

    def done():
        atexit.unregister(done)
        with contextlib.suppress(OSError, ValueError):
            if lock.read_text(encoding="utf-8") == mine:  # by now it can belong to another session
                lock.unlink()
    atexit.register(done)
    return done


def decisions(code):
    """The choices made with the design mode, by diagram number."""
    return load(NOTES / f"{code} decisions.json", {})


def share_page(code, note):
    """The web page with every picture of the project, for people without Excalidraw."""
    return DIAGRAMS / "_Share" / f"{code} - {note['name']} - All Diagrams.html"


def blueprint(code):
    """The plan of a project before it is built, if there is one."""
    return load(NOTES / f"{code} blueprint.json", {})


def plan_mark(plan, decision=None):
    """A fingerprint of what the pictures of a plan show. Saved with each picture, so an older one is found later."""
    shown = {k: v for k, v in plan.items() if k not in ("date", "gone", "still_right", "agreed_in", "answers", "waiting", "decision", "heard", "yes")}
    chosen = {k: (decision or {}).get(k) for k in ("question", "choice", "because", "closed", "checks", "would_change")}
    return hashlib.sha256(json.dumps([shown, chosen], sort_keys=True).encode()).hexdigest()[:16]


ANSWER = re.compile(r"\banswers?\s+(\d+(?:\s*(?:,|and)\s*\d+)*)", re.I)


def answers(line):
    """The numbers in 'from you: 24 Dec, answer 2 and 5'."""
    return [int(n) for m in ANSWER.finditer(line) for n in re.findall(r"\d+", m.group(1))]


def unsaid(proof, plan):
    """Lines that say 'from you' without an answer in the plan that can show it."""
    out, last = [], len(plan.get("answers") or {})
    for title, line in proof.items():
        if not re.match(r"from you\s*:", line, re.I):
            continue
        named = answers(line)
        if any(not 1 <= n <= last for n in named) or not named and not (plan["status"] == "agreed" and re.search(r"\bagreed\b", line, re.I)):
            out.append(f"'{title}' says it came from the user. Name the answer, such as 'from you: 24 Dec, answer 2'. "
                       + (f"The plan holds answers 1 to {last}" if last else "The plan holds no answers yet") + ("" if plan["status"] == "agreed" else ", and nothing is agreed yet"))
    return out


def put_away(f):
    """Move a drawing to _Archive, under the time it was replaced."""
    ARCHIVE.mkdir(exist_ok=True)
    stamp, again = time.strftime("%Y-%m-%d %H%M%S"), 2
    kept = ARCHIVE / f"{f.stem} ({stamp}).excalidraw"
    while kept.exists():  # two saves in one second
        kept = ARCHIVE / f"{f.stem} ({stamp}, {again}).excalidraw"
        again += 1
    os.rename(f, kept)
    return kept


BEFORE = (".shape.json", ".looks.json", ".md", ".py", ".lines.json")


def snapshot(code, number, note):
    """Everything a diagram is made of, or None when there is no drawing."""
    drawn = [f for f in files(code) if FILE.match(f.name).group(2) == number]
    if not drawn or number not in note["diagrams"]:
        return None
    folder = NOTES / f"{code} proof"
    kept = {x: (folder / f"{code}-{number}{x}").read_text(encoding="utf-8") for x in BEFORE if (folder / f"{code}-{number}{x}").is_file()}
    return {"drawing": drawn[0].read_text(encoding="utf-8"), "record": note["diagrams"][number], "kept": kept}


def remember(code, number, note):
    """Keep the version that is about to be replaced, for project.py back."""
    if held := snapshot(code, number, note):
        write(NOTES / f"{code} proof" / f"{code}-{number}.before.json", json.dumps(held, ensure_ascii=False))


def save_note(code, note):
    write(NOTES / f"{code}.json", json.dumps(note, ensure_ascii=False, indent=1) + "\n")


def same_folder(a, b):
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def find(all_notes, root, repo):
    """By GitHub name first, because worktrees and other computers use other folders. A worktree also belongs to its main folder."""
    shared = pathlib.Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root) or root)
    folders = [root] + ([shared.parent] if shared.name == ".git" else [])
    for code, n in all_notes.items():  # a code of its own comes before the one of its main folder
        if not (repo and n.get("repo")) and same_folder(n["folder"], root):
            return code
    for code, n in all_notes.items():
        if (repo and n.get("repo") == repo) or (not (repo and n.get("repo")) and any(same_folder(n["folder"], f) for f in folders)):
            return code
    return None


def files(code):
    return sorted(f for f in DIAGRAMS.glob(f"{code}-*.excalidraw") if FILE.match(f.name))


def archived():
    """The projects the Cerebro app archived, as (code, folder): _Archive/Projects/ABC-<time>. Their codes and
    numbers stay taken, so an old link never opens another diagram."""
    return [(m.group(1), f) for f in (ARCHIVE / "Projects").glob("*") if (m := re.match(r"([A-Z]{3})-", f.name)) and f.is_dir()]


def next_number(code, note):
    """Never reuses a number, also when its diagram was deleted or its project archived, or when a decision waits for its drawing."""
    away = [folder for c, folder in archived() if c == code]
    used = [int(n) for held in (note, *(load(f / f"{code}.json", {}) for f in away)) for n in held.get("diagrams", {})]
    for folder in (DIAGRAMS, ARCHIVE, *away):
        used += [int(m.group(2)) for f in folder.glob(f"{code}-*.excalidraw") if (m := FILE.match(f.name))]
    waiting = {int(n) for held in (decisions(code), *(load(f / f"{code} decisions.json", {}) for f in away)) for n in held}
    number = max(used, default=0) + 1
    while number in waiting:
        number += 1
    return number


def words(text):
    """What in a proof line could be a path: `quoted parts` whole, and every word."""
    quoted = re.findall(r"`([^`]+)`", text)
    return quoted + re.split(r"[\s,;`]+", re.sub(r"`[^`]*`", " ", text))


def rows(data):
    """The lines of a file as an editor counts them."""
    return (data[:-1] if data.endswith(b"\n") else data).decode("utf-8", "replace").split("\n") if data else []


def tidy(text):
    """The other ways to write a place, turned into 'a/b.ts:3-5'."""
    text = re.sub(r"(?<=[\w)\]])\\(?=[\w(\[.])", "/", text)
    text = re.sub(r"(\.\w+`?)#L(\d+)(?:[-–]L?(\d+))?", lambda m: f"{m.group(1)}:{m.group(2)}" + (f"-{m.group(3)}" if m.group(3) else ""), text)
    text = re.sub(r"(?<=\d)–(?=\d)", "-", text)
    return re.sub(r"(\.\w+`?:\d+):\d+", r"\1", text)  # line:column


RANGE = re.compile(r"(\d+)(?:\s*(?:-|to)\s*(\d+))?")


def place(path):
    """Matches this path and the line numbers after it: a.ts:3-5   a.ts:3, :9   a.ts:3,9   a.ts lines 3, 7 to 9 and 12"""
    more = r"(?:\s*(?:,|-|to|and)\s*)+\d+"
    return re.compile(r"(?<![\w/.-])(" + re.escape(path) + r"`?)(:\d+(?:-\d+)?(?:\s*,\s*:\d+(?:-\d+)?|\s*,\s*\d+(?:-\d+)?(?=\s*(?:[,;)]|$)))*|\s+lines?\s+\d+(?:" + more + ")*)")


def spans(text, path):
    """The line numbers a proof line gives for this path."""
    return [(int(a), int(b or a)) for m in place(path).finditer(tidy(text)) for a, b in RANGE.findall(m.group(2))]


def bare(word):
    """Without the brackets of the sentence around it. Brackets inside a path stay: (shop)/[id]/page.tsx"""
    word = word.strip().rstrip(".:")
    for a, b in ("()", "[]"):
        depth, first = 0, None
        for n, c in enumerate(word):
            depth += (c == a) - (c == b)
            first = n if first is None and c == b and depth == 0 else first
        if word.startswith(a) and (depth > 0 or first == len(word) - 1):
            word = word[1:]
        if word.endswith(b) and word.count(b) > word.count(a):
            word = word[:-1]
    return word.rstrip(".:")


def spelled(path, root):
    """The path as its folders list it. Windows and macOS open SRC/x.ts for src/x.ts, a server doesn't."""
    plain, out, here = lambda n: unicodedata.normalize("NFC", n), [], root  # noqa: E731
    for part in path.strip("/").split("/"):
        with contextlib.suppress(OSError):
            names = os.listdir(here)
            if plain(part) not in map(plain, names):  # macOS can keep an accent as a letter of its own
                part = next((n for n in names if plain(n).lower() == plain(part).lower()), part)
        out.append(part)
        here = here / part
    return "/".join(out)


def cited(text, root):
    """The files, folders and mistakes in a proof line. A path that is not there, an empty line or one past the end is a mistake."""
    files, folders, wrong = [], [], []
    text = tidy(text)
    for word in words(text):
        m = re.fullmatch(r"(.+?)(:\d+(?:-\d+)?)?", bare(word))
        if not m or "://" in word or word.startswith("/"):
            continue
        path = m.group(1)
        if path.startswith("/") or ".." in path.split("/"):
            continue
        inside, here = "/" in path.strip("/") or path.endswith("/"), root / path
        try:
            is_file, is_dir = here.is_file(), here.is_dir()
        except (OSError, ValueError):  # no system has a name this long, so it is a text
            continue
        if is_file and (inside or re.search(r"[.A-Z]", path)):
            if (real := spelled(path, root)) != path.strip("/"):
                wrong.append(f"{path} is written {real}")
                continue
            if path in files:
                continue
            files.append(path)
            said = spans(text, path)
            if said and secret(path):
                wrong.append(f"{path} holds keys and is never opened, so no line of it can be shown. Name the code that uses it")
            elif said:
                lines = rows(here.read_bytes())
                wrong += [f"{path} has no line {b}, it ends at {len(lines)}" for _, b in said if b > len(lines)][:1]
                wrong += [f"{path}: {b} comes before {a}" for a, b in said if b < a]
                wrong += [f"{path} has no line 0, the first one is 1" for a, _ in said if a == 0][:1]
                wrong += [f"line {a} of {path} is empty" for a, b in said if 0 < a <= b <= len(lines) and not any(x.strip() for x in lines[a - 1:b])]
        elif inside and is_dir:
            folders.append(path.rstrip("/") + "/")
        else:
            host = "." in path.split("/")[0].strip(".")  # example.com/page.html is an address
            if inside and not host and (re.search(r"\.[a-zA-Z]\w{0,8}$", path) or re.fullmatch(r"[\w@.()\[\]+-]+(/[\w@.()\[\]+-]+)*/", path)):
                wrong.append(f"no file or folder {path}")
            elif not inside and m.group(2) and pathlib.PurePosixPath(path).suffix.lower() in CODE | {".json", ".yml", ".yaml", ".toml", ".md"}:
                wrong.append(f"no file {path} here. Write its whole path inside the project")
    return files, folders, wrong


KEYS = re.compile(r"(\.env(\..+)?|.+\.env|.*\.(pem|key|p12|pfx|keystore|jks|ppk|kdbx|tfstate(\.backup)?|tfvars(\.json)?)|id_(rsa|dsa|ecdsa|ed25519)|wp-config\.php"
                  r"|\.(npmrc|pypirc|netrc|pgpass|htpasswd|git-credentials)|kubeconfig|local\.properties|.*(service[-_]?account|adminsdk).*\.json)$", re.I)
MAYBE = re.compile(r"(credentials|secrets?)(\..*)?$", re.I)  # src/credentials.ts is code, credentials.json is not
SAMPLE = re.compile(r"[._-](example|sample|template|dist)(?![a-z])", re.I)


def secret(path):
    """A file that holds keys. It is never opened, not even to confirm one harmless value."""
    name = pathlib.PurePosixPath(path).name
    return not SAMPLE.search(name) and bool(KEYS.match(name) or MAYBE.match(name) and pathlib.PurePosixPath(name).suffix.lower() not in CODE)


DOC = re.compile(r"\.(md|mdx|txt|rst|adoc)$", re.I)
MODES = sorted(f.stem for f in (pathlib.Path(__file__).resolve().parent.parent / "modes").glob("*.md"))
SNAPSHOTS = {"change": "a snapshot of one change", "incident": "a snapshot of what happened"}  # never refreshed
PLANS = ("design", "blueprint")  # the modes that draw what is not built yet
DATE = re.compile(r"\b\d{4}-\d\d-\d\d\b|\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b(?: \d{4})?")
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()


def no_day(text):
    """Why none of the days in this text can be the day somebody looked, or None. Without a year only the day itself is checked."""
    why = None
    for m in DATE.finditer(text):
        word = m.group()
        try:
            if word[:4].isdigit():
                day = datetime.date.fromisoformat(word)
            else:
                n, month, *year = word.split()
                day = datetime.date(int(year[0]) if year else 2024, MONTHS.index(month[:3].lower()) + 1, int(n))
        except ValueError:
            why = f"there is no day {word}"
            continue
        if day <= datetime.date.today() + datetime.timedelta(days=1):  # it can be tomorrow already somewhere else
            return None
        why = f"{word} is still to come, so nobody checked it then"
    return why


OPEN = re.compile(r"(planned|assumed|not confirmed)\s*:\s*", re.I)  # not a fact yet, so it is drawn dashed


def weak(proof, root, others=()):
    """Why this line proves nothing, or None. It can only judge the form: whether the file shows it is for a reader."""
    files, folders, wrong = cited(proof, root)
    if m := re.match(r"removed\s*:", proof, re.I):
        gone = [w for w in words(proof[m.end():]) if "/" in w or "." in w]
        return None if any(git("log", "-1", "--format=%h", "--", w, cwd=root) for w in gone) else "'removed:' needs a file that Git remembers"
    if wrong:
        return "; ".join(wrong)
    if m := OPEN.match(proof):
        return None if len(proof[m.end():].split()) >= 3 else f"'{m.group(1).lower()}:' needs its reason"
    if files and not folders and not DATE.search(proof) and all(map(secret, files)):
        return f"{files[0]} holds keys and is never opened, so it can't show this. Name the code that uses it"
    if files or folders:
        return None
    if proof.lower().startswith("same as "):
        return None if any(re.match(re.escape(t) + r"(?!\w)", flat(proof)[8:]) for t in others) else "it points to a card without its own proof"
    if any((n := notes().get(c)) and d in n["diagrams"] for c, d in re.findall(r"\b([A-Z]{3})-(\d{2,})\b", proof)):
        return None
    if DATE.search(proof):
        if why := no_day(proof):
            return why
        rest = DATE.sub(" ", proof)
        return None if re.match(r"from you\s*:", proof, re.I) or len(re.findall(r"\w+", rest)) >= 4 else "say what you checked, not only when"
    return "name a file of this project, or what you checked and the day"


COMMENT = {"//": {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".go", ".rs", ".java", ".kt", ".cs", ".swift", ".dart", ".c", ".cpp", ".jsonc"}, "#": {".py", ".rb", ".sh", ".yml", ".yaml", ".toml"}, "--": {".sql"}}
ORDER = re.compile(r"#!|//go:|// ?@ts|# ?(type|syntax|-\*-)")  # comments that change what the code does


def meaning(name, data):
    """A fingerprint that ignores blank lines, line ends and lines that are only a comment. When unsure it counts the line."""
    kind = pathlib.PurePosixPath(name).suffix.lower()
    mark = next((m for m, kinds in COMMENT.items() if kind in kinds), None)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        mark = None
    if not mark:
        return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()[:16]
    quote = {"//": "`", "#": '"""'}.get(mark)
    keep, block, quoted = [], False, False
    for line in text.splitlines():
        bare = line.strip()
        if block or not quoted and mark != "#" and bare.startswith("/*"):
            head, end, tail = (bare if block else bare[2:]).partition("*/")
            block = not end
            if not tail.strip():
                continue
        elif not quoted and (not bare or bare.startswith(mark) and not ORDER.match(bare)):
            continue
        if quote and line.count(quote) % 2 or quote == '"""' and line.count("'''") % 2:
            quoted = not quoted
        keep.append(line if quoted or mark == "#" else bare)
    return hashlib.sha256("\n".join(keep).encode()).hexdigest()[:16]


def listing(root, folders, beside):
    """The project's files under these folders, and directly in the ones that only hold a named file."""
    if not folders and not beside:
        return []
    names = git("-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", cwd=root).splitlines()
    return sorted({n for n in names if (root / n).is_file() and near(n, folders, beside)})


def near(name, folders, beside):
    return name.startswith(tuple(folders)) or str(pathlib.PurePosixPath(name).parent) in beside


NOISE = re.compile(r"(^|/)(tests?|__tests__|e2e|__mocks__|fixtures)/|[._-](test|spec|stories|snap)\.|\.(png|jpe?g|svg|webp|md|lock|log)$|(^|/)\.")


CODE = {k for kinds in COMMENT.values() for k in kinds} - {".yml", ".yaml", ".toml", ".jsonc"} | {".php", ".vue", ".svelte", ".astro", ".html", ".css", ".scss", ".h", ".hpp", ".m", ".prisma", ".graphql", ".tf"}


def is_code(name):
    return pathlib.PurePosixPath(name).suffix.lower() in CODE and not NOISE.search(name)


def is_plan(proof_text):
    return any((m := OPEN.match(p)) and m.group(1).lower() == "planned" for p in read_proof(proof_text).values())


def since(root, commit):
    """Code files added or changed after this commit, saved in Git or not. Without a commit: all of them."""
    names = git("-c", "core.quotepath=false", "ls-files", "--others", "--exclude-standard", *([] if commit else ["--cached"]), cwd=root).splitlines()
    names += git("-c", "core.quotepath=false", "diff", "--name-only", commit, cwd=root).splitlines() if commit else []
    return [n for n in sorted(set(names)) if is_code(n) and (root / n).is_file()]


def built(root, diagram):
    """A plan rests on no file, so ask what was written after it. A reason to compare them, not proof that it was built."""
    commit, drafts, new = diagram.get("commit"), diagram.get("plan") or {}, []
    if not commit and not git("rev-parse", "--git-dir", cwd=root) and any(p.is_dir() or not NOISE.search(p.name) for p in root.iterdir() if p.name[0] != "."):
        return "a plan. Without Git nobody can tell if code was added since"
    if commit and not git("rev-parse", "--verify", "--quiet", commit + "^{commit}", cwd=root):
        return "can't tell if it is current"
    for name in since(root, commit):
        now = meaning(name, (root / name).read_bytes())
        if now != drafts.get(name) and not (commit and now == meaning(name, git_bytes("show", f"{commit}:{name}", cwd=root))):
            new.append(name)
        if len(new) > 4:  # enough to say so, however large the project
            break
    return "LOOK AGAIN: a plan, and code was added since: " + ", ".join(new[:4]) + (" ..." if len(new) > 4 else "") if new else "a plan, and no code was added since"


def inside(root, folders, files):
    """Marks of the code in folders a proof names, so a change in there can be told. None when that is too much to keep."""
    names = [n for n in listing(root, sorted(folders), []) if n not in files and not NOISE.search(n)] if folders else []
    return {n: meaning(n, (root / n).read_bytes()) for n in names} if len(names) <= 400 else None


def sources(root, proof_text, mode=""):
    """What a diagram rests on, kept so a later run can see what moved."""
    files, folders = set(), set()
    for proof in read_proof(proof_text).values():
        f, d, _ = cited(proof, root)
        files.update(f)
        folders.update(d)
    beside = sorted({str(pathlib.PurePosixPath(f).parent) for f in files} - {"."})
    plan = {}
    if not files and not folders and (mode == "blueprint" or is_plan(proof_text)):
        plan = {"plan": {n: meaning(n, (root / n).read_bytes()) for n in since(root, git("rev-parse", "--verify", "--quiet", "HEAD", cwd=root))}}
    return plan | {"sources": sorted(files), "marks": {f: meaning(f, (root / f).read_bytes()) for f in sorted(files)}, "folders": sorted(folders), "inside": inside(root, folders, files), "beside": beside, "seen": listing(root, sorted(folders), beside)}


def touched(root, proof_text, saved, changed):
    """The cards to read again after these files changed: the lines they name, or the line right beside those, are not what they were.
    A card that names no line of a changed file, or whose lines nobody kept, is always one of them."""
    kept, same, out = {f: c.split(" ") for f, c in saved.get("files", {}).items() if f in changed}, {}, []
    for f, old in kept.items():
        same[f] = aligned(old, list(map(thumb, rows((root / f).read_bytes()))) if (root / f).is_file() else [])
    written = {flat(t): t.strip() for t in (line.lstrip("-* ").partition("=>")[0] for line in proof_text.splitlines() if "=>" in line)}

    def still(f, a, b):
        to = [same[f].get(n) for n in range(max(a - 2, 0), min(b + 1, len(kept[f])))]
        return None not in to and to == list(range(to[0], to[0] + len(to)))
    for title, proof in read_proof(proof_text).items():
        named = {re.sub(r":\d+(?:-\d+)?$", "", bare(w)) for w in words(tidy(proof))}
        held = {(f, a, b) for f, a, b in saved.get("places", {}).get(title, [])}
        if any(not (said := spans(proof, f)) or f not in kept or any((f, a, b) not in held or not still(f, a, b) for a, b in said) for f in named & set(changed)):
            out.append(written.get(title, title))
    return out


def outdated(root, diagram, proof_text="", lines=dict):
    """Did something behind this diagram change since it was drawn? A reason to look, not proof of an error.
    lines() gives what kept_lines() kept. Without it every card of a changed file counts."""
    if diagram.get("mode") in SNAPSHOTS:
        return SNAPSHOTS[diagram["mode"]]
    files, marks, commit = diagram.get("sources") or [], diagram.get("marks"), diagram.get("commit")
    if not files and not diagram.get("folders") and (diagram.get("mode") == "blueprint" or is_plan(proof_text)) and not any(cited(p, root)[0] or cited(p, root)[1] for p in read_proof(proof_text).values()):
        return built(root, diagram)
    if marks is None:  # drawn by an older Cerebro: ask Git what the files looked like
        if not commit or not git("rev-parse", "--verify", "--quiet", commit + "^{commit}", cwd=root):
            return "can't tell if it is current"
        then = set(git("-c", "core.quotepath=false", "ls-tree", "-r", "--name-only", commit, cwd=root).splitlines())
        was = sources(root, proof_text)
        files = sorted(set(files) | then & set(was["sources"]))
        if not files:
            return "can't tell if it is current"
        maybe = git("-c", "core.quotepath=false", "diff", "--name-only", "--relative", commit, "--", *files, cwd=root).splitlines()
        marks = {f: meaning(f, git_bytes("show", f"{commit}:{f}", cwd=root)) for f in maybe}
        diagram = diagram | {"folders": was["folders"], "beside": was["beside"], "seen": [n for n in then if near(n, tuple(was["folders"]), was["beside"])]}
    if not files and not diagram.get("folders"):
        return "can't tell if it is current"
    differ = [f for f, m in marks.items() if not (root / f).is_file() or meaning(f, (root / f).read_bytes()) != m]
    changed = [f + ("" if (root / f).is_file() else " (gone)") for f in differ]
    cards = touched(root, proof_text, lines(), differ) if differ else []
    folders, beside, seen = diagram.get("folders") or [], diagram.get("beside") or [], set(diagram.get("seen") or [])
    kinds = {pathlib.PurePosixPath(f).suffix for f in files}
    new = [n for n in listing(root, folders, beside) if n not in seen and not NOISE.search(n)]
    drawn = [n for n in new if folders and n.startswith(tuple(folders))]
    lost = [n for n in sorted(seen) if folders and n.startswith(tuple(folders)) and not (root / n).is_file() and n not in marks and not NOISE.search(n)]
    some = lambda names: ", ".join(names[:4]) + (" ..." if len(names) > 4 else "")  # noqa: E731
    read = f"cards to read, {len(cards)} of {len(read_proof(proof_text))}: " + ", ".join(cards[:8]).replace(";", ",").replace("|", "/") + (" ..." if len(cards) > 8 else "")
    look = [f"{len(changed)} of {len(files)} files changed: {some(changed)}", read] if cards else []
    look += [f"new in a folder it shows: {some(drawn)}"] if drawn else []
    look += [f"gone from a folder it shows: {some(lost)}"] if lost else []
    if look:
        return "LOOK AGAIN: " + "; ".join(look)
    aside = [n for n in new if n not in drawn and pathlib.PurePosixPath(n).suffix in kinds]
    held = diagram.get("inside") or {}
    other = sum((root / f).is_file() and meaning(f, (root / f).read_bytes()) != m for f, m in held.items())
    state = f"the lines its cards name are unchanged, though {len(changed)} of {len(files)} files changed elsewhere: {some(changed)}" if changed else "its files are unchanged" if files else "it names only folders"
    if folders and not listing(root, folders, []):
        state = "it names only folders, and without Git their contents were not compared" if not files else state
    elif folders:
        state += f", {other} file{'s' * (other != 1)} changed inside {some(sorted(folders))}" if other else "" if held else f". Changes inside {some(sorted(folders))} were not compared"
    return state + (f", but new beside them: {some(aside)}" if aside else "")


def quotes(root, proof_text, read=None):
    """Fingerprints of the cited lines, and of the files around them: {"places": {title: [[path, first, last]]}, "files": {path: one code per line}}.
    No words of the code, because drawings get shared."""
    read = read or (lambda path: (root / path).read_bytes() if (root / path).is_file() else None)
    out, gone = {"places": {}, "files": {}}, set()
    for title, proof in read_proof(proof_text).items():
        for path in cited(proof, root)[0]:
            if not (said := spans(proof, path)) or secret(path) or path in gone:
                continue
            if path not in out["files"]:
                if (data := read(path)) is None:
                    gone.add(path)
                    continue
                out["files"][path] = " ".join(map(thumb, rows(data)))
            last = out["files"][path].count(" ") + 1
            out["places"].setdefault(title, []).extend([path, a, b] for a, b in dict.fromkeys(said) if 0 < a <= b <= last)
    return out


def thumb(line):
    return hashlib.sha256(" ".join(line.split()).encode()).hexdigest()[:8]


def aligned(old, new):
    """{line of the old file: the same line in the new one}, counted from 0, as a comparison of the two shows it."""
    head = 0
    while head < min(len(old), len(new)) and old[head] == new[head]:
        head += 1
    tail = 0
    while tail < min(len(old), len(new)) - head and old[-1 - tail] == new[-1 - tail]:
        tail += 1
    out = {n: n for n in range(head)} | {len(old) - 1 - n: len(new) - 1 - n for n in range(tail)}
    a, b = old[head:len(old) - tail], new[head:len(new) - tail]
    often = {x for x, n in collections.Counter(b).items() if n > 100}  # a line such as } says nothing about where we are, and there are many
    for block in difflib.SequenceMatcher(often.__contains__, a, b, len(a) + len(b) > 4000).get_matching_blocks() if a and b else []:
        out |= {head + block.a + n: head + block.b + n for n in range(block.size)}
    return out


def follow(root, saved):
    """Where the cited lines are now: {title: [(path, (first, last), (first, last) or None)]}. None: they are gone or say something else."""
    now, same, out = {}, {}, {}
    for path, codes in saved.get("files", {}).items():
        here = root / path
        now[path] = list(map(thumb, rows(here.read_bytes()))) if here.is_file() else []
        same[path] = aligned(codes.split(" "), now[path])
    for title, places in saved.get("places", {}).items():
        for path, a, b in places:
            to = [same[path].get(n) for n in range(a - 1, b)]
            if None in to or to != list(range(to[0], to[0] + len(to))):
                old = saved["files"][path].split(" ")
                find = old[a - 1:b]
                at = lambda lines: [n for n in range(len(lines) - len(find) + 1) if lines[n:n + len(find)] == find]  # noqa: E731
                one = at(now[path])
                # moved past other lines. A twin of the line somewhere else is not the line
                to = list(range(one[0], one[0] + len(find))) if len(one) == 1 and len(at(old)) == 1 else None
            out.setdefault(title, []).append((path, (a, b), (to[0] + 1, to[-1] + 1) if to else None))
    return out


def kept_lines(code, number, diagram, root):
    """The fingerprints saved with a diagram. For one from an older Cerebro: from the commit it was drawn at, where that tells."""
    path = NOTES / f"{code} proof" / f"{code}-{number}.lines.json"
    if path.is_file() and "saved" in diagram:  # else an older Cerebro saved it again since
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            print(f"LOOK: can't read {path.name}, so what its lines said before comes from Git, where Git knows it.")
    proof, commit, marks = path.with_name(f"{code}-{number}.md"), diagram.get("commit"), diagram.get("marks") or {}
    if not proof.is_file() or not commit:
        return {}

    def then(name):
        data = git_bytes("show", f"{commit}:{name}", cwd=root)
        return data if data and marks.get(name) in (None, meaning(name, data)) else None  # drawn before a commit: nobody knows
    return quotes(root, proof.read_text(encoding="utf-8"), then)


def corrected(places, cites):
    """Did somebody already write the new numbers? Then every old number that is still cited is also a new one, and some number is only a new one."""
    old, new = {was for was, _ in places}, {to or was for was, to in places}
    return new <= cites or cites & old <= new and bool(cites & (new - old))


def left(went, proof):
    """What follow() found and this proof line doesn't take into account yet. The rest is right, or was already corrected."""
    out = []
    for path in dict.fromkeys(p for p, _, _ in went):
        places, cites = [(was, to) for p, was, to in went if p == path], set(spans(proof, path))
        done = corrected(places, cites)
        out += [(path, was, to) for was, to in places if to != was and was in cites and not (to and done)]
    return out


def renumber(proof_text, went):
    """Write the new line numbers into a proof, for lines that only moved. went: what follow() returned. Doing it twice changes nothing."""
    out = []
    for line in proof_text.split("\n"):
        title, arrow, rest = line.partition("=>")
        for path in dict.fromkeys(p for p, _, _ in went.get(flat(title.lstrip("-* ")), [])) if arrow else []:
            mine = went[flat(title.lstrip("-* "))]
            to = {was: new for p, was, new in mine if p == path and new and new != was}
            if not to or corrected([(was, new) for p, was, new in mine if p == path], set(spans(rest, path))):
                continue
            fresh = lambda m: "{}-{}".format(*new) if (new := to.get((int(m.group(1)), int(m.group(2) or m.group(1))))) and new[1] > new[0] else str(new[0]) if new else m.group()  # noqa: E731, B023
            rest = place(path).sub(lambda m: m.group(1) + RANGE.sub(fresh, m.group(2)), tidy(rest))  # noqa: B023
        out.append(title + arrow + rest)
    return "\n".join(out)


def close(word, known, n=1):
    """The nearest names, for a message about a typing mistake."""
    return difflib.get_close_matches(word, sorted(known), n, 0.5)


def code_links(root):
    """link(path, first, last) gives the address of these lines on GitHub, or None when GitHub doesn't have the file in just this form. None without GitHub."""
    m = re.search(r"(?:github\.com[:/]|^(?:[\w.-]+@)?github[\w-]*:)([\w.-]+/[\w.-]+?)(?:\.git)?/?$", git("remote", "get-url", "origin", cwd=root))
    if not m:
        return None
    commit = git("rev-parse", "HEAD", cwd=root)
    if not git("branch", "-r", "--contains", commit, cwd=root):
        commit = next(filter(None, (git("merge-base", "HEAD", f"refs/remotes/origin/{b}", cwd=root) for b in ("HEAD", "main", "master"))), "")
    moved = set(git("-c", "core.quotepath=false", "diff", "--name-only", "--relative", commit, cwd=root).splitlines()) if commit else set()
    there = set(git("-c", "core.quotepath=false", "ls-tree", "-r", "--name-only", commit, cwd=root).splitlines()) if commit else set()

    def link(path, a=None, b=None):
        if path in there and path not in moved:
            return f"https://github.com/{m.group(1)}/blob/{commit}/{urllib.parse.quote(path)}" + (f"#L{a}" if a else "") + (f"-L{b}" if b else "")
    link.repo = m.group(1)
    return link


def finding_lines(code):
    """Where the fingerprints of the evidence are kept, apart from the list people read."""
    return NOTES / f"{code} proof" / "findings.lines.json"


def moved_findings(root, code, book):
    """Open findings whose evidence says something else now: {id: [places]}. A reason to look, not proof that it is fixed."""
    path, out = finding_lines(code), {}
    try:
        kept = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except ValueError:
        print(f"LOOK: can't read {path}, so nobody can tell if the code behind the findings changed. Tell the user: the drive's version history may have a good copy.")
        return {}
    for i, f in book["findings"].items():
        if f["status"] == "open" and i in kept:
            if gone := [f"{file}:{a}" for file, (a, _), to in follow(root, kept[i]).get("x", []) if not to]:
                out[i] = gone
    return out


def findings(code):
    """The weak points found so far, and what the user decided about them."""
    return load(NOTES / f"{code} findings.json", {"findings": {}, "audits": []})


def red_cards(proof_text):
    """{card: what it is}, from the lines under '## Red cards':  - No backup | one-copy--database    or  - Signed out; Too late | normal: the user is told"""
    part = re.search(r"^## Red cards[ \t]*\n(.*?)(?=^## |\Z)", proof_text.replace("\r\n", "\n"), re.M | re.S | re.I)
    pairs = [line.lstrip("-* ").rpartition(" | ") for line in part.group(1).splitlines() if " | " in line] if part else []
    return {flat(t): said.strip() for titles, _, said in pairs for t in titles.split(";") if t.strip()}


def flat(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def read_proof(text):
    """Lines like: - Card title => app/page.tsx:12    and for arrows: - One card -> Next card => app/page.tsx"""
    out = {}
    for line in text.split("\n## ")[0].splitlines():
        if "=>" in line:
            title, _, proof = line.lstrip("-* ").partition("=>")
            out[flat(title)] = proof.strip()
    return out


LOOKS = ("type", "text", "x", "y", "width", "height", "strokeColor", "backgroundColor", "strokeStyle", "strokeWidth", "opacity", "angle", "startArrowhead", "endArrowhead", "link",
         "fillStyle", "roughness", "roundness", "fontFamily", "fontSize", "textAlign", "points")


def look(e):
    """What a person sees of one element, and can change by hand. Older records stop after the ninth."""
    more = {"opacity": e.get("opacity", 100), "angle": round(e.get("angle") or 0, 2), "link": None if "/blob/" in (e.get("link") or "") else e.get("link") or None,
            "roundness": bool(e.get("roundness")), "points": [[round(x), round(y)] for x, y in e.get("points") or ()] if e["type"] == "arrow" else None}
    return [more.get(k, e.get(k)) for k in LOOKS]


def alike(a, b):
    """Excalidraw moves things by a hair when it opens a file. That is not an edit."""
    n = min(len(a), len(b))
    if len(a) == 9 < len(b) and (b[LOOKS.index("angle")] or b[LOOKS.index("link")]):  # an older record didn't keep these, and the kit makes neither
        return False
    if n == len(LOOKS):
        p, q = a[-1] or [], b[-1] or []
        if len(p) != len(q) or any(abs(x - y) > 2 for one, two in zip(p, q) for x, y in zip(one, two)):
            return False
        n -= 1
    return a[:2] == b[:2] and a[6:n] == b[6:n] and all(abs(p - q) <= 2 for p, q in zip(a[2:6], b[2:6]))


def keep_shape(path, looks):
    """What a drawing looked like when it was saved. The first nine fields stay in their own file, so version 1.1.0 can read it too."""
    write(path, json.dumps({i: v[:9] for i, v in looks.items()}, ensure_ascii=False))
    write(path.with_name(path.name.replace(".shape.", ".looks.")), json.dumps(looks, ensure_ascii=False))


def kept_shape(path):
    base, more = json.loads(path.read_text(encoding="utf-8")), {}
    with contextlib.suppress(OSError, ValueError):
        more = json.loads(path.with_name(path.name.replace(".shape.", ".looks.")).read_text(encoding="utf-8"))
    return more if {i: v[:9] for i, v in more.items()} == {i: v[:9] for i, v in base.items()} else base  # 1.1.0 writes only the first


def shape(path):
    """What a person can see in a drawing. Excalidraw rewrites a file when it is only opened, so bytes prove nothing."""
    return {e["id"]: look(e) for e in json.loads(path.read_text(encoding="utf-8"))["elements"] if not e.get("isDeleted")}


def title(e):
    """What a card is called. A long name is broken to fit, and the kit keeps the whole one."""
    return flat((e.get("customData") or {}).get("title") or e["text"])


def boxes(elements):
    """{group: its card}. The largest rectangle in the group, because a long tag on a card is a rectangle too."""
    out = {}
    for e in elements:
        if e["type"] == "rectangle" and e["width"] > 60:
            for g in e["groupIds"]:
                if g not in out or e["width"] * e["height"] > out[g]["width"] * out[g]["height"]:
                    out[g] = e
    return out


def edits(old, new):
    out = [f"added {new[i][0]} {(new[i][1] or '')[:40]!r}" for i in new.keys() - old.keys()]
    out += [f"removed {old[i][0]} {(old[i][1] or '')[:40]!r}" for i in old.keys() - new.keys()]
    for i in old.keys() & new.keys():
        a, b = old[i], new[i]
        if not alike(a, b):
            out.append(f"changed {b[0]} {(b[1] or a[1] or '')[:40]!r}")
    return out


PRIVATE = {
    "an email address": r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}\.[A-Za-z]{2,}",
    "a phone number": r"(?<![\w.])\+\d(?:[ ().-]{0,2}\d){8,14}(?!\d)|(?<![\w.-])0\d{9,10}(?![\w-])",
    "an IP address": r"(?<![\d.])(?!127\.0\.0\.1|0\.0\.0\.0)(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}(?![\d.])",
    "a key or token": r"\b(?:sk|pk|rk)_(?:live|test)_\w{10,}|\bsk-(?=[\w-]*\d)[\w-]{16,}|\bnpm_[A-Za-z0-9]{30,}|\bglpat-[\w-]{15,}|\bwhsec_\w{16,}|\bSG\.[\w-]{16,}\.[\w-]{16,}|\bhf_[A-Za-z0-9]{25,}"
                      r"|\bsbp_[a-f0-9]{30,}|\bsb_secret_\w{10,}|\bdop_v1_[a-f0-9]{30,}|hooks\.slack\.com/services/\w+/\w+/\w+|discord(?:app)?\.com/api/webhooks/\d+/[\w-]+|\blin_(?:api|oauth)_\w{20,}|\bntn_(?=\w*\d)\w{30,}|\bfigd_[\w-]{30,}|\bshp(?:at|ss|ca|pa)_[a-fA-F0-9]{30,}|\bdckr_pat_[\w-]{20,}|\bpypi-[\w-]{40,}|\bya29\.[\w-]{20,}|\bsntry[su]_\w{30,}|\bre_[A-Za-z0-9]{6,12}_[A-Za-z0-9]{20,}|\bGOCSPX-[\w-]{15,}|\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[A-Z0-9]{16}|\bAIza[\w-]{30,}|\beyJ[\w-]{10,}\.[\w-]{10,}|-----BEGIN",
    "what looks like a password": r"(?i:password|passwd|pwd|(?<![A-Za-z])pass|secret|token|(?:api|access|private)_?key)(?!(?i:iz|[\w-]*(?:name|path|file|dir|type)\b))[\w-]*[\"']?\s*[=:]\s*[\"']?(?!process\b|env\b|os\b|import\b|config\b)(?!\.{0,2}/?[a-z_-]+/|[A-Za-z_]\w*\[\w*\])(?=[^\s\"'<>{}$()]*\d)(?=[^\s\"'<>{}$()]*[A-Za-z])[^\s\"'<>{}$()]{8,}|\b(?i:bearer)\s+(?=[\w.~+/-]*\d)[\w.~+/-]{20,}",
    "a long code, maybe a key": r"(?<![\w/.-])(?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[A-Z])(?=[A-Za-z]*\d+[A-Za-z]+\d)[A-Za-z0-9]{24,}(?![\w/.-])|(?<![\w/.-])(?=[a-f]*\d)[a-f0-9]{64}(?![\w/.-])",
    "a licence key or card number": r"(?<![\w-])(?=[A-Z0-9-]*\d)(?:(?:[A-Z0-9]{5}-){3,}[A-Z0-9]{5}|(?:[A-Z0-9]{4}-){3,}[A-Z0-9]{4})(?![\w-])",
    "a login inside an address": r"\b[A-Za-z][\w+.-]{0,20}://[^/\s:@]*:(?!(?i:password|passwd|pass|pwd|secret|example|changeme|x+|\*+|\.{3}|<[^>\s]*>|\$?\{[^}\s]*\}|\$\w+)@)[^/\s@]+@",
}
MAYBE_KEY = ("what looks like a password", "a long code, maybe a key")
NEVER = ("a key or token", "a licence key or card number", "a login inside an address")


def people(root, project=""):
    """Full names from the project's Git history. Other people's names can't be recognised by a script."""
    names = {n.strip() for n in git("log", "--all", "-n", "5000", "--format=%an%n%cn", cwd=root).splitlines()}
    return {n for n in names if len(n.split()) > 1 and "[" not in n and not re.search(r"(?i)\bbot\b|^github\b|\bactions?$|automation", n) and flat(n) not in flat(project)}


def private(text, names=(), allow=()):
    """What should not be in a shared drawing. `allow` holds exact texts the user agreed to. Keys are never agreed to."""
    hits = [(what, m.group()) for what, rx in PRIVATE.items() for m in re.finditer(rx, text)]
    hits += [("the name of someone who worked on it", n) for n in names if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text, re.I)]
    return [f"{what}: {hit[:4]}..." for what, hit in dict.fromkeys(hits) if what in NEVER or hit not in allow and not (what in MAYBE_KEY and re.split(r"\s*[=:]\s*[\"']?|\s", hit, maxsplit=1)[-1] in allow)]
