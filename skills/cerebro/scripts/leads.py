"""Where to look first in a project: ways in, commands, jobs, tables, settings and outside addresses, each with file and line. Reads only.

python -I leads.py [folder inside the project] [--all]

Leads, not verdicts: a route can be switched off, an address can stand in a comment. Open the line before you draw it.
It knows the usual ways of the usual frameworks. A kind with "none found" may still be there, written in another way.
Names of settings only, never their values, and it opens no file that holds keys.
"""
import argparse
import bisect
import collections
import json
import pathlib
import posixpath
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import facts  # noqa: E402
import shared as s  # noqa: E402

READ = facts.ALL + (".yml", ".yaml", ".toml", ".sql", ".prisma", ".rake", ".gradle", ".xml", ".json", ".sh", ".tf", ".bicep", ".mk")
VERB = r"get|post|put|patch|delete|all"
# (kind, files, what to find). Group 1 is what gets printed, group 2 comes in front of it
FIND = [(kind, ends, re.compile(rx.replace(r"^\s*", r"^[ \t]*"), re.M | re.I if "(?i)" in rx else re.M)) for kind, ends, rx in (
    # ways in
    ("in", facts.JS, r"""^(?=.*?\b(?:app|router|server|route|api|fastify|hono|\w*[rR]outer)\.(VERB)\(\s*(['"`]))[^'"`\n]*\2(/[^'"`\n]*)\2""".replace("VERB", VERB)),
    ("in", (".py",), r"""^\s*@\w+(?:\.\w+)*\.(route|get|post|put|patch|delete|websocket)\(\s*(['"])([^'"\n]*)\2"""),
    ("in", (".py",), r"""^\s*(re_path|path|url)\(\s*r?(['"])([^'"\n]*)\2"""),
    ("in", (".php",), r"""\bRoute::(get|post|put|patch|delete|any|match|resource|apiResource|view)\(\s*(?:\[[^\]]*\]\s*,\s*)?(['"])([^'"\n]*)\2"""),
    ("in", (".php",), r"""\b(register_rest_route|add_shortcode|add_menu_page|admin_post_\w+|wp_ajax_\w+)\W+(['"]?)([\w/-]+)"""),
    ("in", (".rb",), r"""^\s*(get|post|put|patch|delete|resources?|namespace|mount)\s+(['":])([\w/:#-]+)"""),
    ("in", (".java", ".kt"), r"""@(Get|Post|Put|Patch|Delete|Request)Mapping\(\s*(?:(?:value|path)\s*=\s*)?[\[{]?\s*(")([^"\n]*)"""),
    ("in", (".cs",), r"""\.Map(Get|Post|Put|Patch|Delete)\(\s*(")([^"\n]*)"""),
    ("in", (".cs",), r"""^\s*\[(Http(?:Get|Post|Put|Patch|Delete)|Route)(?:\(\s*("))?([^"\n\]]*)"""),
    ("in", (".go",), r"""\.(HandleFunc|Handle|GET|POST|PUT|PATCH|DELETE|Get|Post|Put|Patch|Delete)\(\s*(["`])([^"`\n]*/[^"`\n]*)\2"""),
    ("in", (".rs",), r"""\.(route)\(\s*(")([^"\n]*)"|^\s*#\[(?:get|post|put|patch|delete)\("([^"\n]*)"""),
    ("in", (".dart",), r"""\b(GoRoute|path)\(?\s*(?:path)?:\s*(['"])(/[^'"\n]*)\2"""),
    ("in", facts.JS, r"""<(?:\w+\.)?(Screen|Route)\b[^>]{0,500}?\b(?:name|path)=\{?(['"])([^'"\n]+)\2"""),
    ("in", (".py",), r"""\.(add_parser)\(\s*(['"])([\w-]+)\2|^\s*@(?:\w+\.)*command\(\s*['"]?([\w-]*)"""),
    ("in", facts.JS, r"""\.(command)\(\s*(['"`])([^'"`\n]+)\2"""),
    # jobs
    ("jobs", (".yml", ".yaml"), r"""^\s*(?:-[ \t]*)?(cron)[ \t]*:\s*(['"]?)([\d*/,\-? A-Za-z]+)"""),
    ("jobs", (".json",), r""""(schedule|crons?)"\s*:\s*(")([^"\n]+)"""),
    ("jobs", facts.JS + (".py", ".php", ".rb", ".sql", ".toml"), r"""\b(cron\.schedule|schedule\.scheduleJob|setInterval|crontab|cron_expression|crons|wp_schedule_event)\b\s*[(=]\s*\[?\s*(['"]?)([^'"\n)]{0,60})"""),
    ("jobs", (".rb", ".rake"), r"""^\s*(every)\s+()([\w.:'" ,=>]+?)\s+do\b"""),
    ("jobs", (".php",), r"""\$schedule->(\w+)\((['"]?)([^'"\n)]*)"""),
    ("jobs", (".java", ".kt", ".cs"), r"""@(Scheduled|Cron)\((["]?)([^)\n]*)"""),
    # tables
    ("tables", (".sql",), r"""(?i)^\s*(create)\s+(?:unlogged\s+|temp\s+)?(?:table|materialized\s+view|view)\s+(?:if\s+not\s+exists\s+)?(["`\[]?)((?:[\w]+["`\]]?\.["`\[]?)?\w+)"""),
    ("tables", (".prisma",), r"""^\s*(model)(\s)+(\w+)\s*\{"""),
    ("tables", (".php",), r"""Schema::(create)\(\s*(['"])(\w+)"""),
    ("tables", (".rb",), r"""^\s*(create_table)\s+[(]?(["':])(\w+)"""),
    ("tables", (".py",), r"""^(class)(\s)(\w+)\((?:\w+\.)*(?:Model|Base|SQLModel|DeclarativeBase)\b"""),
    ("tables", (".py",), r"""(__tablename__)\s*=\s*(['"])(\w+)"""),
    ("tables", facts.JS, r"""\b(pgTable|mysqlTable|sqliteTable|mongoose\.model|sequelize\.define)\(\s*(['"`])(\w+)"""),
    ("tables", facts.JS + (".dart", ".swift"), r"""(?<!Array)(?<!Buffer)\.(from)\(\s*(['"`])([a-z]\w*)\2\s*\)"""),
    # settings, the name only
    ("settings", facts.JS, r"""\b(process\.env|import\.meta\.env|Bun\.env)(?:\.|\[['"])()([A-Za-z_]\w*)"""),
    ("settings", facts.JS, r"""\b(Deno\.env\.get)\(\s*(['"])(\w+)"""),
    ("settings", (".py",), r"""\b(os\.environ(?:\.get)?|os\.getenv|getenv|config|env(?:\.\w+)?)[(\[]\s*(['"])([A-Z][A-Z0-9_]+)"""),
    ("settings", (".php", ".go", ".rb", ".java", ".kt", ".cs", ".rs", ".c", ".cpp"), r"""\b(getenv|env|os\.Getenv|os\.LookupEnv|ENV|ENV\.fetch|System\.getenv|GetEnvironmentVariable|env::var|std::env::var)[(\[]\s*(['"])([A-Z][A-Z0-9_]+)"""),
)]
ROUTER = re.compile(r"\b(?!(?:app|router|server|route|api|fastify|hono)\b)(?!\w*[rR]outer\b)([A-Za-z_]\w*)\s*=\s*(?:await\s+)?(?:new\s+)?(?:\w+\.)?(?:Router|Hono|express|fastify|Fastify|Koa|Elysia)\(")
HOST = re.compile(r"""\b((?:https?|wss?|amqps?|redis|mongodb(?:\+srv)?|postgres(?:ql)?|mysql)://)(?:[^\s'"`@/:]*:[^\s'"`@]*@|[^/\s'"`@]*@)?([A-Za-z0-9][\w-]*(?:\.[\w-]+)+)""")
COMMON = re.compile(r"(^|\.)(w3\.org|example\.(com|org|net)|schema\.org|json-schema\.org|schemastore\.org|localhost|127\.0\.0\.1|0\.0\.0\.0|xmlns\.com|openxmlformats\.org|apache\.org|opensource\.org)$|\.(test|local|localhost|invalid)$")
FILES = (  # frameworks where a file's place makes the address
    (re.compile(r"(?:^|.*/)(?:src/)?app/((?:.*/)?)(page|route)\.[jt]sx?$"), lambda m: "/" + "/".join(p for p in m.group(1).split("/") if p and not re.match(r"\(.*\)$|@", p)), lambda m: m.group(2)),
    (re.compile(r"(?:^|.*/)routes/((?:.*/)?)\+(page|server)\.(?:svelte|[jt]s)$"), lambda m: "/" + "/".join(p for p in m.group(1).split("/") if p and not re.match(r"\(.*\)$", p)), lambda m: m.group(2)),
    (re.compile(r"(?:^|.*/)(?:src/)?pages/(.+?)\.(?:[jt]sx?|vue|astro)$"), lambda m: "/" + re.sub(r"(^|/)index$", "", m.group(1)), lambda m: "api" if m.group(1).startswith("api/") else "page"),
    (re.compile(r"(?:^|.*/)supabase/functions/([^_/][^/]*)/index\.ts$"), lambda m: "/functions/" + m.group(1), lambda m: "function"),
    (re.compile(r"(?:^|.*/)(?:netlify/functions|functions/api)/(.+?)\.[jt]s$"), lambda m: "/" + m.group(1), lambda m: "function"),
)
MOBILE = re.compile(r"(?:^|.*/)app/((?:.*/)?)([^/_+][^/]*)\.[jt]sx$")  # expo-router
HEAD = {"in": "WAYS IN: pages, addresses, screens, commands", "run": "COMMANDS the project defines", "jobs": "RUNS BY ITSELF: schedules and timers", "tables": "TABLES AND MODELS",
        "settings": "SETTINGS it reads. Names only", "out": "OUTSIDE ADDRESSES in the code"}


CRON = re.compile(r"(?:[\d*/,\-?A-Za-z#]+\s+){4,6}[\d*/,\-?A-Za-z#]+$|@\w+$|(?:rate|cron)\([^)]*\)?$|\d+(?:\.\w+)*$")


def comment(line):
    return re.match(r"\s*(//|#(?!\[)|\*|--|<!--)", line)


def commands(name, text):
    """(command, line) in package.json, Makefile, pyproject.toml, composer.json, justfile."""
    base, rows = posixpath.basename(name), text.split("\n")
    at = lambda word: next((n for n, r in enumerate(rows, 1) if re.match(rf"""\s*['"]?{re.escape(word)}['"]?\s*[:=]""", r)), 1)  # noqa: E731
    if base in ("package.json", "composer.json"):
        try:
            found = json.loads(text)
        except ValueError:
            return []
        scripts = found.get("scripts") if isinstance(found, dict) else None
        tool = "composer" if base == "composer.json" else "npm run"
        bins = found.get("bin") if isinstance(found, dict) else None
        return [(f"{tool} {k}", at(k)) for k in (scripts if isinstance(scripts, dict) else ())] + [(k, at(k)) for k in (bins if isinstance(bins, dict) else ())]
    if re.match(r"(GNU)?[Mm]akefile$|.*\.mk$", base):
        return [(f"make {w}", n) for n, r in enumerate(rows, 1) if (m := re.match(r"([\w./% -]+?)\s*:(?![:]?=)", r)) for w in m.group(1).split() if re.match(r"[A-Za-z][\w-]*$", w)]
    if re.match(r"[Tt]askfile\.(dist\.)?ya?ml$", base) and (m := re.search(r"^tasks:[ \t]*\n((?:[ \t#][^\n]*\n?|\n)*)", text, re.M)):
        first, inner = text[:m.start(1)].count("\n") + 1, m.group(1).split("\n")
        deep = min((len(r) - len(r.lstrip()) for r in inner if r.strip() and not comment(r)), default=0)
        return [(f"task {k.group(1)}", first + n) for n, r in enumerate(inner) if (k := re.match(rf"[ \t]{{{deep}}}['\"]?([\w:-]+?)['\"]?:(?:\s|$)", r))]
    if base in ("justfile", "Justfile"):
        return [(f"just {m.group(1)}", n) for n, r in enumerate(rows, 1) if (m := re.match(r"@?([A-Za-z_][\w-]*)\b(?!.*:=)[^\n]*:", r) or re.match(r"alias\s+([\w-]+)\s*:=", r))]
    if base == "pyproject.toml" and (m := re.search(r"^\[(?:project|tool\.poetry)\.scripts\]\n((?:[^\[\n][^\n]*\n?|\n)*)", text, re.M)):
        first = text[:m.start(1)].count("\n") + 1
        return [(k.group(1), first + n) for n, r in enumerate(m.group(1).split("\n")) if (k := re.match(r"""['"]?([\w-]+)['"]?\s*=""", r))]
    return []


def safe(what):
    """A key can stand in an address too."""
    held = any(p.startswith(s.NEVER) for p in s.private(what))
    return (what.split()[0] + " " if " " in what else "") + "(holds a key, not shown)" if held else what


def collect(project, scope=""):
    """{kind: [(what, file, line)]}, in the order of the files. Tests are left out."""
    out = collections.defaultdict(list)
    packages = [json.dumps(facts.loose_json(project.root / n)) for n in project.names if posixpath.basename(n) == "package.json"]
    expo = any('"expo-router"' in p for p in packages)
    for n in project.names:
        if scope and not n.startswith(scope.rstrip("/") + "/") or facts.TEST.search(n) or s.secret(n) or posixpath.basename(n) in ("package-lock.json", "composer.lock"):
            continue
        for rx, where, kind in FILES:
            if m := rx.match(n):
                out["in"].append((f"{kind(m)} {where(m)}", n, 1))
                break
        else:
            if expo and (m := MOBILE.match(n)) and not m.group(2).startswith("+"):
                out["in"].append(("screen /" + "/".join(p for p in (m.group(1) + m.group(2)).split("/") if p and not re.match(r"\(.*\)$", p) and p != "index"), n, 1))
        base = posixpath.basename(n)
        plain = re.match(r"((GNU)?[Mm]akefile|[jJ]ustfile|Procfile|crontab)$", base)
        if not (n.endswith(READ) or plain) or (project.root / n).stat().st_size > 400_000:
            continue
        text = facts.read(project.root / n)
        out["run"] += [(c, n, at) for c, at in commands(n, text)]
        rows = text.split("\n")
        starts = [0]
        for r in rows:
            starts.append(starts[-1] + len(r) + 1)
        line = lambda pos: bisect.bisect_right(starts, pos)  # noqa: E731, B023
        named = {w for w in ROUTER.findall(text)} if n.endswith(facts.JS) else ()  # const checkout = Router()
        own = [("in", facts.JS, re.compile(rf"""^(?=.*?\b(?:{'|'.join(map(re.escape, sorted(named)))})\.({VERB}|use)\(\s*(['"`]))[^'"`\n]*\2(/[^'"`\n]*)\2""", re.M))] if named else []
        for kind, ends, rx in FIND + own:
            if not n.endswith(ends) or kind == "jobs" and n.endswith(".json") and "cron" not in text:
                continue
            for m in rx.finditer(text):
                if "setInterval" in m.group() and n.endswith((".tsx", ".jsx", ".vue", ".svelte")):  # a clock on the screen
                    continue
                at = line(m.start(m.lastindex or 0))
                if comment(rows[at - 1]):
                    continue
                groups = [g for g in m.groups() if g and g.strip("'\"`: ")]
                if groups:
                    word, what = (groups[0], groups[-1]) if len(groups) > 1 else ("", groups[0])
                    if kind == "jobs":  # a command line may hold a login, so its first word is enough
                        what = what if CRON.match(what.strip()) else re.split(r"[\s=:,(]", what.strip())[0] if re.search(r"command|exec|job|call", word) or word == "cron.schedule" else ""
                    out[kind].append((what if kind in ("settings", "tables") else f"{word.lower() if kind == 'in' else word} {what}".strip(), n, at))
        if n.endswith(facts.ALL + (".toml", ".yml", ".yaml")) and not n.startswith(".github/"):
            for m in HOST.finditer(text):
                at = line(m.start())
                if not COMMON.search(m.group(2)) and not comment(rows[at - 1]):
                    out["out"].append((m.group(2).lower(), n, at))
    return collections.defaultdict(list, {kind: [(safe(what), n, at) for what, n, at in rows] for kind, rows in out.items()})


def once(rows):
    """The same setting or address in many files is one lead: (what, first place, how many more)."""
    seen = {}
    for what, n, at in rows:
        seen.setdefault(what, []).append((n, at))
    return [(what, places[0], len(places) - 1) for what, places in seen.items()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scope", nargs="?", default="")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    root, _ = s.here()
    project = facts.Project(root, links=False)
    if project.empty:
        sys.exit("STOP: leads.py needs a Git project with files in it.")
    scope = facts.inside(root, a.scope) if a.scope.strip("./\\") else ""
    found = collect(project, scope)
    for kind, title in HEAD.items():
        rows = once(sorted(found[kind], key=lambda r: r[1].count("/")) if kind == "run" else found[kind])  # the top folder first
        print(f"\n{title}: {len(rows) or 'none found'}")
        limit = len(rows) if a.all else 40 if kind == "in" else 25
        for what, (n, at), more in rows[:limit]:
            print(f"  {what[:90]}   {n}:{at}" + (f"  and in {more} more" if more else ""))
        if len(rows) > limit:
            print(f"  and {len(rows) - limit} more. --all shows them")


if __name__ == "__main__":
    main()
