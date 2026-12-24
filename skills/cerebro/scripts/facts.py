"""Facts about a project's code, for the structure and audit modes. Reads only, runs none of the project's code.

python -I facts.py [folder inside the project] [--depth 2] [--never "src/core -> src/db"]

Prints the parts (folders), who imports whom, circles, the most used files, what changes most and what changes
together. --never lists every file that breaks a rule about who may use whom. Covers JavaScript, TypeScript, Python,
PHP, Kotlin and Java. These are leads: open the file before you draw or claim anything.
"""
import argparse
import ast
import collections
import json
import pathlib
import posixpath
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

JS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte", ".astro")
NAMED = (".php", ".kt", ".java")
OTHER = {".go", ".rs", ".cs", ".rb", ".swift", ".dart", ".c", ".cpp"}
SKIP = re.compile(r"(^|/)(node_modules|vendor|dist|build|out|coverage|\.next|\.venv|venv|__pycache__|generated|__generated__)/|\.min\.js$|\.d\.ts$|\.gen\.")
TEST = re.compile(r"(^|/)(tests?|androidTest|__tests__|e2e|specs?|__mocks__|fixtures)/|[._-](test|spec|stories)\.\w+$|(^|/)(test_[^/]*|conftest)\.py$|Tests?\.(kt|java|php)$")
# text between "import" and "from" has no quote or semicolon, so one statement can't swallow the next
FROM = re.compile(r"""^[ \t]*(import|export)\b([^'"`;]*?)\bfrom\s*['"]([^'"\n]+)['"]""", re.M)
BARE = re.compile(r"""^[ \t]*import\s*['"]([^'"\n]+)['"]""", re.M)
CALL = re.compile(r"""\b(import|require)\s*\(\s*['"]([^'"\n]+)['"]\s*\)""")


def loose_json(path):
    """tsconfig files hold comments and trailing commas."""
    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text, flags=re.S)
    try:
        found = json.loads(re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])', lambda m: m.group(1) or "", text))
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


class Js:
    def __init__(self, root, names, known):
        self.known, self.alias, self.packages = known, [], {}
        for n in names:
            folder = posixpath.dirname(n)
            if re.search(r"(^|/)[tj]sconfig[^/]*\.json$", n):
                opt = loose_json(root / n).get("compilerOptions") or {}
                base = posixpath.join(folder, opt.get("baseUrl") or ".")
                for key, targets in (opt.get("paths") or {}).items():
                    self.alias.append((folder, key, [posixpath.join(base, t) for t in targets]))
                if opt.get("baseUrl"):
                    self.alias.append((folder, "*", [posixpath.join(base, "*")]))
            elif posixpath.basename(n) == "package.json":
                name = loose_json(root / n).get("name")
                if name and folder:
                    self.packages[name] = folder
        self.alias.sort(key=lambda a: (-len(a[0]), a[1] == "*", -len(a[1])))

    def file(self, p):
        p = posixpath.normpath(p)
        stem = re.sub(r"\.[mc]?jsx?$", "", p)
        for c in [p] + [b + e for b in (p, stem) for e in JS] + [f"{p}/index{e}" for e in JS]:
            if c in self.known:
                return c

    def resolve(self, here, spec):
        """The file, "" for a local import that was not found, None for a package from outside."""
        spec = spec.split("?")[0]
        if spec.startswith("."):
            ok = self.file(posixpath.join(posixpath.dirname(here), spec))
            return ok or ("" if not re.search(r"\.(css|scss|json|svg|png|jpe?g|webp|md|mdx|woff2?)$", spec) else None)
        for folder, key, targets in self.alias:
            if folder and not here.startswith(folder + "/"):
                continue
            head, star, tail = key.partition("*")
            if spec.startswith(head) and spec.endswith(tail) if star else spec == key:
                for t in targets:
                    if ok := self.file(t.replace("*", spec[len(head):len(spec) - len(tail)] if star else "")):
                        return ok
        for name, folder in self.packages.items():
            if spec == name or spec.startswith(name + "/"):
                rest = spec[len(name):]
                return self.file(folder + rest) or self.file(folder + "/src" + rest) or ""
        return None

    def imports(self, name, text):
        out = []
        for m in FROM.finditer(text):
            out.append((m.group(3), not re.match(r"\s*type\b(?!\s*(,|from))", m.group(2))))
        out += [(m.group(1), True) for m in BARE.finditer(text)]
        out += [(m.group(2), m.group(1) == "require") for m in CALL.finditer(text)]
        return [(self.resolve(name, spec), loads) for spec, loads in out]


class Py:
    def __init__(self, known):
        self.known = known
        folders = {posixpath.dirname(n) for n in known if n.endswith(".py")}
        packages = {f for f in folders if f + "/__init__.py" in known}
        self.roots = sorted({""} | {f for f in folders if f not in packages} | {posixpath.dirname(p) for p in packages if posixpath.dirname(p) not in packages}, key=len, reverse=True)

    def module(self, dotted, here):
        path = dotted.replace(".", "/")
        near = [r for r in self.roots if not r or here.startswith(r + "/")]
        for r in near + [r for r in self.roots if r not in near]:
            for c in (posixpath.join(r, path + ".py"), posixpath.join(r, path, "__init__.py")):
                if c in self.known:
                    return c

    def imports(self, name, text):
        out = []

        def walk(node, loads):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.Import):
                    out.extend((self.module(a.name, name), loads) for a in child.names)
                elif isinstance(child, ast.ImportFrom):
                    base = child.module or ""
                    if child.level:
                        folder = posixpath.dirname(name)
                        for _ in range(child.level - 1):
                            folder = posixpath.dirname(folder)
                        full = posixpath.join(folder, base.replace(".", "/")) if base else folder
                        find = lambda extra="", full=full: next((c for c in (posixpath.join(full, extra).rstrip("/") + ".py", posixpath.join(full, extra, "__init__.py")) if c in self.known), None)  # noqa: E731
                        out.extend((find(a.name) or find(), loads) for a in child.names)
                    else:
                        out.extend((self.module(f"{base}.{a.name}", name) or self.module(base, name), loads) for a in child.names)
                elif isinstance(child, ast.If) and "TYPE_CHECKING" in ast.dump(child.test):
                    walk(ast.Module(child.body, []), False)
                    walk(ast.Module(child.orelse, []), loads)
                else:
                    walk(child, loads and not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)))
        walk(ast.parse(text), True)
        return out


PHP_USE = re.compile(r"^\s*use\s+(?:function\s+|const\s+)?([^;()]+);", re.M)
PHP_NEED = re.compile(r"\b(?:require|include)(?:_once)?\b([^;]*);|\bget_template_part\s*\(([^)]*)\)")
JVM_USE = re.compile(r"^import\s+(?:static\s+)?([\w.]+?)(\.\*)?(?:\s+as\s+(\w+))?\s*;?\s*$", re.M)
MOD = r"^(?:@[\w.]+(?:\([^)\n]*\))?\s+)*(?:(?:public|private|protected|internal|abstract|final|open|sealed|data|inline|value|enum|annotation|static|suspend|const|lateinit|override|operator|infix|tailrec|external|expect|actual|fun(?=\s+interface)|strictfp|non-sealed)\s+)*"
JVM_TYPE = re.compile(MOD + r"(?:class|interface|object|record|typealias|@interface|enum)\s+(\w+)", re.M)
KT_REST = re.compile(MOD + r"(?:fun|val|var)\s+(?:<[^>\n]*>\s*)?(?:[\w<>?,* ]+\.)?(\w+)", re.M)


class Names:
    """PHP, Kotlin and Java name what they use, not its file. So first learn which file declares which name."""

    def __init__(self, root, code):
        self.root, self.known, self.home, self.near, self.own = root, set(code), {}, collections.defaultdict(dict), {}
        for n in code:
            if not n.endswith(NAMED):
                continue
            text = self.bare(n, (root / n).read_text(encoding="utf-8", errors="replace"))
            if n.endswith(".php"):
                m = re.search(r"^\s*namespace\s+([\w\\]+)\s*[;{]", text, re.M)
                space = m.group(1).replace("\\", ".") if m else ""
                names = re.findall(r"^\s*(?:(?:abstract|final|readonly)\s+)*(?:class|interface|trait|enum)\s+(\w+)", text, re.M)
                names += [] if names else re.findall(r"^\s*function\s+&?(\w+)\s*\(", text, re.M)
            else:
                m = re.search(r"^\s*package\s+([\w.]+)", text, re.M)
                space = m.group(1) if m else ""
                names = JVM_TYPE.findall(text) + (KT_REST.findall(text) if n.endswith(".kt") else [])
            self.own[n] = space, set(names)
            for name in set(names):
                full = f"{space}.{name}".strip(".")
                clash = self.home.get(full, n) != n
                self.home[full] = None if clash else n  # two files with one name: nobody can tell which is meant
                self.near[space][name] = self.home[full]

    @staticmethod
    def bare(name, text, strings=False):
        """The code without comments, and without what stands in quotes."""
        if name.endswith(".php"):
            text = "\n".join(re.findall(r"<\?(?:php|=)(.*?)(?:\?>|\Z)", text, re.S))
        rx = r'"""(?s:.*?)"""|"(?:\\.|[^"\\])*"|' + (r"'(?:\\.|[^'\\])*'" if name.endswith(".php") else r"'(?:\\.|[^'\\\n])'") + r"|//[^\n]*|/\*(?s:.*?)\*/" + (r"|\#(?!\[)[^\n]*" if name.endswith(".php") else "")
        return re.sub(rx, lambda m: m.group() if strings and m.group()[0] in "\"'" else '""' if m.group()[0] in "\"'" else " ", text)

    def full(self, dotted):
        """The file that declares this name, or the class around it."""
        while dotted:
            if dotted in self.home:
                return self.home[dotted]
            dotted = dotted.rpartition(".")[0]

    def beside(self, space, text, skip):
        """Names from the same package need no import. Capital letters or a call, so a local variable is no link."""
        rows = {k: v for k, v in self.near.get(space, {}).items() if v and k not in skip}
        words = set(re.findall(r"(?<![\w$\\])([A-Z]\w*)", text)) | set(re.findall(r"(?<![\w$\\>:.])(\w+)\s*\(", text))
        return [rows[w] for w in sorted(words & set(rows))]

    def imports(self, name, text):
        raw, (space, own) = text, self.own.get(name, ("", set()))
        text, found, said = self.bare(name, raw), [], set(own)
        if name.endswith(".php"):
            for m in PHP_USE.finditer(text):
                head, _, group = m.group(1).partition("{")
                for one in (group.rstrip("} \n").split(",") if group else head.split(",")):
                    path, _, alias = re.sub(r"^\s*(function|const)\s+", "", (head + one.strip() if group else one)).strip().strip("\\").partition(" as ")
                    path = path.strip().replace("\\", ".")
                    if hit := self.full(path):
                        found.append((hit, False))
                    said.add(alias.strip() or path.rpartition(".")[2])
            found += [(self.home.get(m.replace("\\", ".").strip(".")), False) for m in re.findall(r"\\?\w+(?:\\\w+)+", text)]
            for m in PHP_NEED.finditer(self.bare(name, raw, True)):
                quoted = re.findall(r"['\"]([^'\"$]+)['\"]", m.group(1) or m.group(2) or "")
                if quoted:
                    tail = "-".join(quoted) + ".php" if m.group(2) else quoted[-1]
                    found.append((self.file(name, tail), True))
            if space:  # a function that is not in this namespace is looked up in the global one
                found += [(f, False) for f in self.beside("", re.sub(r"(?<!\w)[A-Z]\w*(?!\s*\()", "", text), said | set(self.near[space]))]
        else:
            for path, star, alias in JVM_USE.findall(text):
                if star:
                    found += [(f, False) for f in self.beside(path, text, said)]
                    found.append((self.home.get(path), False))
                else:
                    found.append((self.full(path) if path.rpartition(".")[0] else None, False))
                    said.add(alias or path.rpartition(".")[2])
            text = JVM_USE.sub("", text)
        return found + [(f, False) for f in self.beside(space, text, said)]

    def file(self, here, tail):
        """An include, also when a constant or function gives the first part of the path."""
        for c in (posixpath.join(posixpath.dirname(here), tail.lstrip("/")), tail.lstrip("/")):
            if (c := posixpath.normpath(c)) in self.known:
                return c
        ends = [n for n in self.known if n.endswith("/" + posixpath.normpath(tail).lstrip("./"))]
        return ends[0] if len(ends) == 1 else None


def package_roots(names):
    """Kotlin and Java sit under app/src/main/java/com/firm/product. Those folders say nothing, so parts are counted below them."""
    roots = collections.defaultdict(list)
    for n in names:
        if n.endswith((".kt", ".java")) and (m := re.match(r"(?:.*/)?src/\w+/(?:java|kotlin)/", n)):
            roots[m.group()].append(posixpath.dirname(n))
    return {r: posixpath.commonpath(folders) for r, folders in roots.items()}


def circles(graph):
    """Groups of nodes that can all reach each other (Tarjan, without recursion)."""
    index, low, stack, on, out = {}, {}, [], set(), []
    for start in sorted(graph):
        if start in index:
            continue
        work = [(start, iter(sorted(graph[start])))]
        index[start] = low[start] = len(index)
        stack.append(start)
        on.add(start)
        while work:
            node, rest = work[-1]
            for nxt in rest:
                if nxt not in index:
                    index[nxt] = low[nxt] = len(index)
                    stack.append(nxt)
                    on.add(nxt)
                    work.append((nxt, iter(sorted(graph.get(nxt, ())))))
                    break
                if nxt in on:
                    low[node] = min(low[node], index[nxt])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == index[node]:
                    group = []
                    while not group or group[-1] != node:
                        group.append(stack.pop())
                        on.discard(group[-1])
                    if len(group) > 1:
                        out.append(sorted(group))
    return sorted(out, key=len, reverse=True)


def loop(group, graph):
    """The shortest real circle inside a group, so the reader sees a path and not only a list."""
    best = None
    for start in group[:40]:
        seen, queue = {start: None}, collections.deque([start])
        while queue:
            node = queue.popleft()
            if start in graph[node]:
                path = [node]
                while seen[path[-1]] is not None:
                    path.append(seen[path[-1]])
                if best is None or len(path) < len(best):
                    best = path[::-1]
                break
            for nxt in sorted(graph[node]):
                if nxt in group and nxt not in seen:
                    seen[nxt] = node
                    queue.append(nxt)
    return " -> ".join(best + best[:1])


SHORT = []  # (long package folders, what to print in their place)


def brief(text):
    for long, short in SHORT:
        text = re.sub(rf"(?<![\w/]){re.escape(long)}(?![\w])", short, text)
    return text


def show(title, rows, limit):
    print(f"\n{title}")
    for r in rows[:limit]:
        print("  " + brief(r))
    if len(rows) > limit:
        print(f"  and {len(rows) - limit} more")
    if not rows:
        print("  none found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scope", nargs="?", default="")
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--never", action="append", default=[])
    a = ap.parse_args()
    root, _ = s.here()
    listed = s.git("-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", cwd=root).splitlines()
    if not listed:
        sys.exit("STOP: facts.py needs a Git project with files in it.")
    scope = a.scope.replace("\\", "/").strip("/")
    scope = "" if scope == "." else scope
    names = sorted({n for n in listed if not SKIP.search(n) and (root / n).is_file()})
    code = [n for n in names if n.endswith(JS + NAMED + (".py",)) and (root / n).stat().st_size < 400_000]
    known, tests = set(code), {n for n in code if TEST.search(n)}
    js, py, by_name = Js(root, names, known), Py(known), Names(root, code)
    use = [n for n in code if n not in tests and (not scope or n.startswith(scope + "/"))]
    if not use:
        sys.exit("STOP: no JavaScript, TypeScript, Python, PHP, Kotlin or Java here. Read the imports by hand.")

    lines, graph, loads, broken, lost = {}, {n: set() for n in use}, {n: set() for n in use}, [], 0
    for n in use:
        text = (root / n).read_text(encoding="utf-8", errors="replace")
        lines[n] = text.count("\n") + 1
        try:
            found = (py if n.endswith(".py") else by_name if n.endswith(NAMED) else js).imports(n, text)
        except (SyntaxError, ValueError, RecursionError):
            broken.append(n)
            continue
        for target, at_load in found:
            lost += target == ""
            if target in graph and target != n:
                graph[n].add(target)
                if at_load:
                    loads[n].add(target)

    base = scope.count("/") + 1 if scope else 0
    roots = package_roots(use)
    SHORT.extend(sorted(((common, re.sub(r"src/\w+/(java|kotlin)/$", "", r) + "...") for r, common in roots.items()), key=lambda x: -len(x[0])))

    def part(n):
        top = next((common for r, common in roots.items() if n.startswith(r)), "")
        skip = max(base, len(top.split("/"))) if top else base
        return "/".join(n.split("/")[:-1][:skip + a.depth]) or "(top folder)"

    changes, together, commits = collections.Counter(), collections.Counter(), 0
    log = s.git("-c", "core.quotepath=false", "log", "--no-merges", "--since=180 days ago", "-n", "600", "--format=%x01", "--name-only", "--relative", cwd=root)
    for block in log.split("\x01")[1:]:
        touched = sorted({n for n in block.split("\n") if n in graph})
        commits += 1
        changes.update(touched)
        if len(touched) <= 15:  # a big sweep says nothing about pairs
            together.update((p, q) for i, p in enumerate(touched) for q in touched[i + 1:])

    size, loc, moved = collections.Counter(map(part, use)), collections.Counter(), collections.Counter()
    edges, users = collections.Counter(), collections.Counter()
    for n in use:
        loc[part(n)] += lines[n]
        moved[part(n)] += changes[n]
        for t in graph[n]:
            users[t] += 1
            if part(n) != part(t):
                edges[part(n), part(t)] += 1
    folders = {p: {t for f, t in edges if f == p} for p in size}
    into = collections.Counter(t for _, t in edges)

    print(f"{len(use)} code files, {sum(lines.values())} lines, {len(size)} parts. {len(tests)} test files left out. {commits} commits read, from the last 180 days.")
    other = collections.Counter(pathlib.PurePosixPath(n).suffix for n in names if pathlib.PurePosixPath(n).suffix in OTHER)
    if other:
        print("NOT covered:", ", ".join(f"{c} {e} files" for e, c in other.most_common(4)))
    if SHORT:
        print(f"Names are short here: {SHORT[0][1]} stands for {SHORT[0][0]}" + (", and so on for each module." if len(SHORT) > 1 else ""))
    if broken:
        print("Could not read:", ", ".join(broken[:5]))
    if lost:
        print(f"{lost} local imports point to files that were not found, so some links may be missing.")
    for rule in a.never:
        f, arrow, t = (x.strip().replace("\\", "/").strip("/") for x in rule.partition("->"))
        under = lambda n, p: any(x == p or x.startswith(p + "/") for x in (n, brief(n)))  # noqa: E731
        if not arrow or not any(under(n, f) for n in use) or not any(under(n, t) for n in use):
            sys.exit(f"STOP: write a rule as --never \"folder -> folder\", with folders that hold code. Got: {rule}")
        show(f"RULE: {f} never uses {t}. Broken by", [f"{n} -> {x}" for n in use if under(n, f) for x in sorted(graph[n]) if under(x, t) and not under(x, f)], 40)
    show("PARTS (files, lines, parts that use it, parts it uses, file changes)", [f"{p}: {size[p]} files, {loc[p]} lines, used by {into[p]}, uses {len(folders[p])}, {moved[p]} changes" for p in sorted(size, key=lambda p: -loc[p])], 22)
    show("LINKS between parts (pairs of files)", [f"{f} -> {t}: {n}" for (f, t), n in edges.most_common()], 30)
    show("PARTS THAT DEPEND ON EACH OTHER", [loop(c, folders) + (f"  ({len(c)} parts in this knot)" if len(c) > 2 else "") for c in circles(folders)], 6)
    show("FILES IN A CIRCLE when the program loads", [loop(c, loads) + (f"  ({len(c)} files in this knot)" if len(c) > 2 else "") for c in circles(loads)], 8)
    show("MOST USED FILES", [f"{n}: {c} files import it" for n, c in users.most_common(10) if c > 2], 10)
    heavy = sorted((n for n in use if changes[n]), key=lambda n: -changes[n] * lines[n])
    show("BIG AND OFTEN CHANGED, where untidy code costs most", [f"{n}: {lines[n]} lines, {changes[n]} changes" for n in heavy], 8)
    pairs = [(c, p, q) for (p, q), c in together.items() if c >= 4 and c >= 0.6 * min(changes[p], changes[q]) and part(p) != part(q) and q not in graph[p] and p not in graph[q]]
    show("CHANGE TOGETHER but don't import each other, maybe one hidden rule in two places", [f"{p} + {q}: {c} times" for c, p, q in sorted(pairs, reverse=True)], 8)


main()
