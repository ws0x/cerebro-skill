"""Facts about a project's code, for the structure, audit and impact modes. Reads only, runs none of the project's code.

python -I facts.py [folder inside the project] [--depth 2] [--never "src/core -> src/db"]
python -I facts.py --who src/lib/price.ts      who uses this file or folder, directly and through others, and which tests reach it

Prints the parts (folders), who imports whom, circles, the most used files, what changes most and what changes
together, and packages nobody imports. --never lists every file that breaks a rule about who may use whom. Covers JavaScript,
TypeScript, Python, PHP, Kotlin, Java, Go, C#, Rust, Dart, Ruby, Swift, C and C++. These are leads: open the file before you draw or claim anything.
"""
import argparse
import ast
import collections
import functools
import json
import os
import pathlib
import posixpath
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shared as s  # noqa: E402

JS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte", ".astro")
NAMED = (".php", ".kt", ".java")
MORE = (".go", ".cs", ".rs", ".dart", ".rb", ".swift", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh")
ALL = JS + NAMED + MORE + (".py",)
OTHER = {".scala", ".ex", ".exs", ".erl", ".m", ".mm", ".clj", ".hs", ".lua", ".r", ".jl", ".groovy", ".fs", ".vb", ".pl", ".zig", ".elm", ".sol", ".gd"}
SKIP = re.compile(r"(^|/)(node_modules|\.next|\.venv|venv|__pycache__|generated|__generated__|Pods|\.dart_tool)/|\.min\.js$|\.d\.ts$|\.gen\.|\.g\.dart$|\.pb\.go$|\.Designer\.cs$"
                  r"|^(?!(?:.*/)?(?:src|app|lib)/)(.*/)?(vendor|dist|build|out|coverage|target|bin|obj)/")  # src/build/ is somebody's code, build/ is a result
TEST = re.compile(r"(^|/)(tests?|androidTest|__tests__|e2e|specs?|__mocks__|fixtures)/|[._-](test|spec|stories)\.\w+$|(^|/)(test_[^/]*|conftest)\.py$|Tests?\.(kt|java|php|cs|swift)$|_test\.(go|dart|rb|c|cc|cpp)$|_spec\.rb$|(^|/)spec/")
# text between "import" and "from" has no quote or semicolon, so one statement can't swallow the next
FROM = re.compile(r"""^[ \t]*(import|export)\b([^'"`;]*?)\bfrom\s*['"]([^'"\n]+)['"]""", re.M)
BARE = re.compile(r"""^[ \t]*import\s*['"]([^'"\n]+)['"]""", re.M)
CALL = re.compile(r"""\b(import|require)\s*\(\s*['"]([^'"\n]+)['"]\s*\)""")


def read(path):
    return path.read_text(encoding="utf-8-sig", errors="replace")


def loose_json(path):
    """tsconfig files hold comments and trailing commas."""
    if not path.is_file():
        return {}
    text = read(path)
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text, flags=re.S)
    try:
        found = json.loads(re.sub(r'("(?:\\.|[^"\\])*")|,(?=\s*[}\]])', lambda m: m.group(1) or "", text))
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def tsconfig(root, name, seen=()):
    """(folder the paths count from, paths, baseUrl), also when they stand in a config this one extends."""
    found, folder = loose_json(root / name), posixpath.dirname(name)
    opt = found.get("compilerOptions") if isinstance(found.get("compilerOptions"), dict) else {}
    paths, base = opt.get("paths"), opt.get("baseUrl")
    if isinstance(paths, dict) or isinstance(base, str):
        return posixpath.join(folder, base if isinstance(base, str) else "."), paths if isinstance(paths, dict) else {}, isinstance(base, str)
    up = found.get("extends")
    for one in reversed(up if isinstance(up, list) else [up] if isinstance(up, str) else []):
        near = posixpath.normpath(posixpath.join(folder, one)) if one.startswith(".") else ""
        for c in (near, near + ".json") if near and near not in seen else ():
            if (root / c).is_file() and (got := tsconfig(root, c, (*seen, near)))[0] is not None:
                return got
    return None, {}, False


BUNDLER = re.compile(r"(^|/)(vite|vitest|webpack|babel|metro|astro|nuxt|svelte|rollup)\.config\.[mc]?[jt]s$")
# "@": path.resolve(__dirname, "./src")   and   { find: "@", replacement: ... "./src" }
ALIAS = re.compile(r"""['"]?([@~#$][\w-]*|@/)['"]?\s*(?::|,\s*replacement\s*:)\s*[^'"\n]*(?:__dirname\s*,\s*)?['"]([./\w-]+)['"]""")


class Js:
    def __init__(self, root, names, known):
        self.known, self.alias, self.packages, self.lost = known, [], {}, collections.defaultdict(list)
        for n in names:
            folder = posixpath.dirname(n)
            if re.search(r"(^|/)[tj]sconfig[^/]*\.json$", n):
                base, paths, whole = tsconfig(root, n)
                for key, targets in paths.items():
                    self.alias.append((folder, key, [posixpath.join(base, t) for t in targets if isinstance(t, str)] if isinstance(targets, list) else []))
                if whole:
                    self.alias.append((folder, "*", [posixpath.join(base, "*")]))
            elif BUNDLER.search(n):
                for key, target in ALIAS.findall(read(root / n)):
                    to = posixpath.join(folder, target.lstrip("/"))
                    self.alias += [(folder, key.rstrip("/") + "/*", [to + "/*"]), (folder, key, [to])]
            elif posixpath.basename(n) == "package.json":
                about = loose_json(root / n)
                if isinstance(about.get("name"), str) and folder:
                    self.packages[about["name"]] = folder
                for key, to in (about["imports"].items() if isinstance(about.get("imports"), dict) else ()):
                    while isinstance(to, dict):
                        to = to.get("default") or next(iter(to.values()), "")
                    if isinstance(to, str) and to.startswith("."):
                        self.alias.append((folder, key, [posixpath.join(folder, to)]))
            if posixpath.basename(n).startswith("svelte.config."):
                self.alias.append((folder, "$lib/*", [posixpath.join(folder, "src/lib/*")]))
                self.alias.append((folder, "$lib", [posixpath.join(folder, "src/lib")]))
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
        # nobody outside publishes under these, so it is a file of this project that was not found
        return "" if re.match(r"(@|~|#[\w-]*|\$(?!app|env|service)[\w-]*)/", spec) and not re.search(r"\.(css|scss|json|svg|png|jpe?g|webp|md|woff2?)$", spec) else None

    def imports(self, name, text):
        out = []
        for m in FROM.finditer(text):
            out.append((m.group(3), not re.match(r"\s*type\b(?!\s*(,|from))", m.group(2))))
        out += [(m.group(1), True) for m in BARE.finditer(text)]
        out += [(m.group(2), m.group(1) == "require") for m in CALL.finditer(text)]
        found = [(self.resolve(name, spec), loads) for spec, loads in out]
        self.lost[name] = [spec for (spec, _), (to, _) in zip(out, found) if to == ""]
        return found


class Py:
    def __init__(self, known):
        self.known = known
        folders = {posixpath.dirname(n) for n in known if n.endswith(".py")}
        packages = {f for f in folders if f + "/__init__.py" in known}
        above = {str(p) for f in folders for p in pathlib.PurePosixPath(f).parents} - {"."}  # backend/ in backend/app/main.py
        self.roots = sorted({""} | {f for f in folders | above if f not in packages} | {posixpath.dirname(p) for p in packages if posixpath.dirname(p) not in packages}, key=len, reverse=True)
        place, starts = {r: n for n, r in enumerate(self.roots)}, collections.defaultdict(set)  # {first word of an import: the roots that have it}
        for n in known:
            if n.endswith(".py"):
                parts = n[:-3].split("/")
                for k, word in enumerate(parts):
                    if (r := "/".join(parts[:k])) in place:
                        starts[word].add(r)
        self.starts = {w: sorted(rs, key=place.get) for w, rs in starts.items()}
        self.found = {}

    def module(self, dotted, here):
        key = dotted, posixpath.dirname(here)
        if key not in self.found:
            self.found[key] = self.look(dotted.replace(".", "/"), here)
        return self.found[key]

    def look(self, path, here):
        roots = self.starts.get(path.partition("/")[0], ())
        inside = lambda r: not r or here.startswith(r + "/")  # noqa: E731
        for r in [r for r in roots if inside(r)] + [r for r in roots if not inside(r)]:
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


def by_name(files):
    """{file name: the paths that end in it}"""
    out = collections.defaultdict(list)
    for n in files:
        out[posixpath.basename(n)].append(n)
    return out


class Names:
    """PHP, Kotlin and Java name what they use, not its file. So first learn which file declares which name."""

    def __init__(self, root, code):
        self.root, self.known, self.home, self.near, self.own = root, set(code), {}, collections.defaultdict(dict), {}
        self.called = by_name(code)
        for n in code:
            if not n.endswith(NAMED):
                continue
            text = self.bare(n, read(root / n))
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
        ends = [n for n in self.called.get(posixpath.basename(tail), ()) if n.endswith("/" + posixpath.normpath(tail).lstrip("./"))]
        return ends[0] if len(ends) == 1 else None


CS_TYPE = re.compile(r"^[ \t]*(?:\[[^\]\n]*\]\s*)*(?:(?:public|private|protected|internal|abstract|sealed|static|partial|readonly|ref|file|unsafe|new)\s+)*(?:class|interface|struct|enum|record(?:\s+(?:class|struct))?|delegate\s+[\w<>\[\],.? ]+?)\s+(\w+)", re.M)
GO_TOP = re.compile(r"^(?:func\s+(?:\([^)\n]*\)\s*)?|type\s+|var\s+|const\s+)(\w+)", re.M)
GO_GROUP = re.compile(r"^(?:var|const|type)\s*\(\n(.*?)^\)", re.M | re.S)  # var ( ... ) with one name a line
SWIFT_TYPE = re.compile(r"^[ \t]*(?:@\w+(?:\([^)\n]*\))?\s+)*(?:(?:public|private|fileprivate|internal|open|final|indirect)\s+)*(?:class|struct|enum|protocol|actor|typealias)\s+(\w+)", re.M)
RUBY_TYPE = re.compile(r"^[ \t]*(?:class|module)\s+((?:\w+::)*\w+)", re.M)


class More:
    """Go, C#, Rust, Dart, Ruby, Swift, C and C++. Each finds its files in its own way, so each has a method."""

    def __init__(self, root, names, code):
        self.root, self.known, self.lost, self.called = root, set(code), collections.defaultdict(list), by_name(code)
        self.of = {e: [n for n in code if n.endswith(e)] for e in MORE}
        self.manifest = [n for n in names if posixpath.basename(n) in ("go.mod", "pubspec.yaml", "Cargo.toml")]

    @functools.lru_cache(None)
    def text(self, name):
        return Names.bare(name if not name.endswith(".dart") else "x.rs", read(self.root / name)) if not name.endswith(".rb") else re.sub(r"(?m)^\s*#[^\n]*", "", read(self.root / name))

    def named(self, pattern):
        """{line of every manifest that matches: its folder}"""
        return {m.group(1): posixpath.dirname(n) for n in self.manifest if (m := re.search(pattern, read(self.root / n), re.M))}

    def imports(self, name, text):
        kind = posixpath.splitext(name)[1]
        found = {".go": self.go, ".cs": self.cs, ".rs": self.rust, ".dart": self.dart, ".rb": self.ruby, ".swift": self.swift}.get(kind, self.c)(name, text)
        return [(n, kind in (".dart", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh")) for n in dict.fromkeys(found) if n and n != name]

    @functools.cached_property
    def go_names(self):
        out = collections.defaultdict(dict)
        for n in self.of[".go"]:
            if not n.endswith("_test.go"):
                out[posixpath.dirname(n)].update({w: n for w in GO_TOP.findall(self.text(n)) + re.findall(r"^\t(\w+)", "\n".join(GO_GROUP.findall(self.text(n))), re.M)})
        return out

    def go(self, name, text):
        mods, body = self.named(r"^module\s+(\S+)"), re.sub(r"(?m)^package\s+\w+", "", self.text(name))
        found = [self.go_names[posixpath.dirname(name)].get(w) for w in sorted(set(re.findall(r"(?<![\w.])([A-Za-z_]\w*)", body)))]
        block = "\n".join(["".join(x) for x in re.findall(r"^import\s*(?:\((.*?)\)|([^\n]+))", text, re.S | re.M)])
        for alias, spec in re.findall(r"""(?:([\w.]+)\s+)?["`]([^"`\n]+)["`]""", block):
            for mod, folder in mods.items():
                if spec != mod and not spec.startswith(mod + "/"):
                    continue
                at = posixpath.normpath(posixpath.join(folder, spec[len(mod):].lstrip("/"))).lstrip("./") if spec != mod else folder
                here = self.go_names.get(at)
                if here is None:
                    self.lost[name].append(spec)
                    continue
                first = next(iter(sorted(set(here.values()))), None)
                said = re.search(r"^package\s+(\w+)", read(self.root / first), re.M) if first else None
                used = [here.get(w) for w in sorted(set(re.findall(rf"(?<![\w.]){re.escape(alias or (said.group(1) if said else posixpath.basename(at)))}\.(\w+)", body)))]
                found += used if any(used) else [first]
        return found

    @functools.cached_property
    def cs_names(self):
        out = collections.defaultdict(dict)
        for n in self.of[".cs"]:
            space = re.search(r"^\s*namespace\s+([\w.]+)", self.text(n), re.M)
            for t in CS_TYPE.findall(self.text(n)):
                out[space.group(1) if space else ""].setdefault(t, n)
        return out

    @functools.cached_property
    def cs_everywhere(self):
        return [u for n in self.of[".cs"] for u in re.findall(r"^\s*global\s+using\s+([\w.]+)\s*;", self.text(n), re.M)]

    def cs(self, name, text):
        body = self.text(name)
        spaces = re.findall(r"^\s*(?:global\s+)?using\s+(?:static\s+)?(?:\w+\s*=\s*)?([\w.]+)\s*;", body, re.M) + self.cs_everywhere + [""]
        for own in re.findall(r"^\s*namespace\s+([\w.]+)", body, re.M):  # a namespace sees the ones around it
            spaces += [own[:m.start()] for m in re.finditer(r"\.|$", own)]
        words = set(re.findall(r"\b([A-Z]\w*)", body))
        full = [self.cs_names.get(w[:m.start()], {}).get(re.match(r"\w+", w[m.end():]).group()) for w in set(re.findall(r"\b[A-Z]\w*(?:\.[A-Z]\w*)+", body)) for m in re.finditer(r"\.", w)]
        return full + [f for space in dict.fromkeys(spaces) for part in (space, space.rpartition(".")[0] if space not in self.cs_names else space) for t, f in sorted(self.cs_names.get(part, {}).items()) if t in words]

    def rust(self, name, text):
        body, folder = self.text(name), posixpath.dirname(name)
        for m in reversed(list(re.finditer(r"^[ \t]*(?:pub\s+)?mod\s+\w+\s*\{", body, re.M))):  # a module written inside this file: its super is this file
            deep, end = 1, m.end()
            while deep and end < len(body):
                deep += (body[end] == "{") - (body[end] == "}")
                end += 1
            body = body[:m.end()] + re.sub(r"\bsuper::(super\b)?", lambda k: "super" if k.group(1) else "self::", body[m.end():end]) + body[end:]
        crates = {k.replace("-", "_"): posixpath.join(v, "src") for k, v in self.named(r"^\[package\][^\n]*\n(?:(?!\[)[^\n]*\n)*?name\s*=\s*\"([^\"]+)\"").items()} if self.manifest else {}
        home = max((c for c in crates.values() if name.startswith(c + "/")), key=len, default="src" if name.startswith("src/") else folder)
        stem = posixpath.basename(name)[:-3]
        mine = folder if stem in ("mod", "lib", "main") else posixpath.join(folder, stem)

        def at(base, parts):
            """The file of the longest part of a path that is a module."""
            for n in range(len(parts), 0, -1):
                for c in (posixpath.join(base, *parts[:n]) + ".rs", posixpath.join(base, *parts[:n], "mod.rs")):
                    if c in self.known:
                        return c
            return next((c for c in (posixpath.join(base, "lib.rs"), posixpath.join(base, "main.rs"), posixpath.join(base, "mod.rs"), base + ".rs") if c in self.known), None)
        found = [at(mine, [m]) for m in re.findall(r"^\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+(\w+)\s*;", body, re.M)]

        def spread(path):
            """a::{b, c::d} -> a::b, a::c::d"""
            m = re.match(r"([^{]*)\{(.*)\}\s*$", path, re.S)
            if not m:
                return [path]
            parts, deep, cur = [], 0, ""
            for c in m.group(2) + ",":
                deep += (c == "{") - (c == "}")
                if c == "," and not deep:
                    parts, cur = parts + [cur], ""
                else:
                    cur += c
            return [x for p in parts if p.strip() for x in spread(m.group(1).strip() + p.strip())]
        paths = [p for u in re.findall(r"^\s*(?:pub(?:\([^)]*\))?\s+)?use\s+([^;]+);", body, re.M) for p in spread(u)] + re.findall(rf"\b((?:{'|'.join(['crate', 'super', 'self', *crates])})(?:::\w+)+)", body)
        for path in paths:
            parts = [p.split(" as ")[0].strip() for p in path.strip().lstrip(":").split("::")]
            base = home if parts[0] == "crate" else mine if parts[0] == "self" else posixpath.dirname(mine) if parts[0] == "super" else crates.get(parts[0])
            rest = parts[1:]
            while parts[0] == "super" and rest[:1] == ["super"]:
                base, rest = posixpath.dirname(base), rest[1:]
            hit = at(base, rest) if base is not None else None
            if parts[0] == "self" and hit == at(base, []):  # self::x that is no module is in this file
                hit = None
            found += [hit] if base is not None else [at(mine, parts)] if len(parts) > 1 and at(mine, parts[:1]) in (posixpath.join(mine, parts[0]) + ".rs", posixpath.join(mine, parts[0], "mod.rs")) else []
        return found

    def dart(self, name, text):
        packages, found = self.named(r"^name:\s*(\w+)"), []
        for spec in re.findall(r"""^\s*(?:import|export|part)\s+['"]([^'"\n]+)['"]""", text, re.M):
            m = re.match(r"package:(\w+)/(.+)", spec)
            if m and m.group(1) not in packages or ":" in spec and not m:
                continue
            to = posixpath.join(packages[m.group(1)], "lib", m.group(2)) if m else posixpath.join(posixpath.dirname(name), spec)
            found.append(posixpath.normpath(to))
            if found[-1] not in self.known and not SKIP.search(found[-1]):
                self.lost[name].append(spec)
        return [f for f in found if f in self.known]

    def by_type(self, kind, pattern):
        """{type name: its file}. Two files with one name: nobody can tell which is meant."""
        out = {}
        for n in self.of[kind]:
            for t in set(pattern.findall(self.text(n))):
                out[t] = n if out.get(t, n) == n else None
        return out

    @functools.cached_property
    def ruby_names(self):
        full = self.by_type(".rb", RUBY_TYPE)
        return {k: v for k, v in full.items() if v}

    def ruby(self, name, text):
        body, found = self.text(name), []
        for near, spec in re.findall(r"""^\s*require(_relative)?\s*\(?\s*['"]([^'"\n]+)['"]""", body, re.M):
            tries = [posixpath.join(posixpath.dirname(name), spec)] if near else [spec, "lib/" + spec, "app/" + spec]
            hit = next((c for t in tries for c in (posixpath.normpath(t), posixpath.normpath(t) + ".rb") if c in self.known), None)
            found.append(hit)
            if near and not hit:
                self.lost[name].append(spec)
        for w in re.findall(r"^\s*(?:has_many|has_one|belongs_to|has_and_belongs_to_many)\s+:(\w+)", body, re.M):  # Rails: the name says the class
            names = ["".join(p.title() for p in x.split("_")) for x in (w, w[:-1], w[:-3] + "y", w[:-2])]
            found.append(next((self.ruby_names[x] for x in names if x in self.ruby_names), None))
        body = re.sub(r""""[^"\n]*"|'[^'\n]*'""", "", body)  # Rails loads by name, so a constant is a link
        return found + [self.ruby_names.get(w) or self.ruby_names.get(w.rpartition("::")[2]) for w in sorted(set(re.findall(r"(?<![\w:])((?:[A-Z]\w*::)*[A-Z]\w*)", body)))]

    @functools.cached_property
    def swift_names(self):
        return self.by_type(".swift", SWIFT_TYPE)

    def swift(self, name, text):
        return [self.swift_names.get(w) for w in sorted(set(re.findall(r"\b([A-Z]\w*)", self.text(name))))]

    def c(self, name, text):
        found = []
        for spec in re.findall(r"""^\s*#\s*include\s*"([^"\n]+)\"""", text, re.M):
            near = posixpath.normpath(posixpath.join(posixpath.dirname(name), spec))
            ends = [near] if near in self.known else [n for n in self.called.get(posixpath.basename(spec), ()) if n == spec or n.endswith("/" + posixpath.normpath(spec).lstrip("./"))]
            found += ends if len(ends) == 1 else []
            if not ends:
                self.lost[name].append(spec)
        return found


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


class Project:
    """Every code file and what it uses."""

    def __init__(self, root, links=True):
        listed = s.git("-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", cwd=root).splitlines()
        self.root, self.empty = root, not listed
        self.names = sorted({n for n in listed if not SKIP.search(n) and (root / n).is_file()})
        self.left_out = sum(bool(SKIP.search(n)) and n.endswith(ALL) for n in listed)
        self.code = [n for n in self.names if n.endswith(ALL) and (root / n).stat().st_size < 400_000]
        known = set(self.code)
        self.tests = {n for n in self.code if TEST.search(n)}
        self.js, py, by_name, self.more = Js(root, self.names, known), Py(known), Names(root, self.code), More(root, self.names, self.code)
        self.lines, self.graph, self.loads, self.broken = {}, {n: set() for n in self.code}, {n: set() for n in self.code}, []
        self.lost = {}
        for n in self.code if links else ():
            text = read(root / n)
            self.lines[n] = text.count("\n") + 1
            reader = py if n.endswith(".py") else by_name if n.endswith(NAMED) else self.more if n.endswith(MORE) else self.js
            try:
                found = reader.imports(n, text)
            except (SyntaxError, ValueError, RecursionError):
                self.broken.append(n)
                continue
            if gone := getattr(reader, "lost", {}).get(n):
                self.lost[n] = gone
            for target, at_load in found:
                if target in self.graph and target != n:
                    self.graph[n].add(target)
                    if at_load:
                        self.loads[n].add(target)

    def under(self, path):
        path = path.rstrip("/")
        return {n for n in self.code if n == path or n.startswith(path + "/")}

    def users(self, thing):
        """[files that use it directly, files that use those, ...], each file once."""
        back = collections.defaultdict(set)
        for n, uses in self.graph.items():
            for t in uses:
                back[t].add(n)
        seen, rings = set(thing), []
        ring = {n for t in thing for n in back[t]} - seen
        while ring:
            rings.append(sorted(ring))
            seen |= ring
            ring = {n for t in ring for n in back[t]} - seen
        return rings


def who(project, path):
    """Everything that would notice a change in this file or folder, as far as imports show it."""
    thing = project.under(path) - (project.tests if path not in project.tests else set())
    if not thing:
        print(f"{path} is no code file that facts.py can follow, so only the search by name below says something.")
    rings = project.users(thing)
    direct = [n for n in rings[0] if n not in project.tests] if rings else []
    print(f"WHO USES {path}" + (f" ({len(thing)} files)" if len(thing) > 1 else ""))
    show("DIRECTLY. A saved impact diagram must name each of these", direct, 60)
    show("THROUGH THOSE", [f"{n}  (step {step})" for step, ring in enumerate(rings[1:], 2) for n in ring if n not in project.tests], 40)
    show("TESTS THAT REACH IT", [f"{n}" + ("" if n in rings[0] else "  (through others)") for ring in rings for n in ring if n in project.tests], 30)
    stem = pathlib.PurePosixPath(path).name.split(".")[0]
    if len(stem) > 4 and stem not in ("index", "utils", "types", "helpers", "constants", "config", "common"):
        said = s.git("-c", "core.quotepath=false", "grep", "-l", "-I", "-w", "-F", "--untracked", "-e", stem, cwd=project.root).splitlines()
        seen = thing | {n for ring in rings for n in ring}
        show(f"NAME '{stem}' WITHOUT IMPORTING IT. Look whether it means this one", [n for n in said if n not in seen and not SKIP.search(n) and not s.secret(n)], 20)
    blind = sorted({n for n in project.lost if n not in thing})
    if blind:
        print(f"\n{sum(len(project.lost[n]) for n in blind)} imports in these files point to something that was not found, so a user may be missing: {', '.join(blind[:6])}" + (" ..." if len(blind) > 6 else ""))
    print("\nNot visible here: calls over HTTP, names built at run time, SQL written as text, other projects, saved data. No user in this list is no proof that nobody uses it.")


def unused(project):
    """Packages the project asks for and no file names. Tools and plugins are named in config or commands, so those are searched too."""
    out, texts = [], None
    for n in project.names:
        if posixpath.basename(n) != "package.json":
            continue
        about, folder = loose_json(project.root / n), posixpath.dirname(n)
        wanted = about.get("dependencies")
        if not isinstance(wanted, dict):
            continue
        if texts is None:
            texts = {m: read(project.root / m) for m in project.names if not s.secret(m) and m.endswith(JS + (".json", ".css", ".scss", ".html", ".mdx", ".yml", ".yaml", ".prisma")) and not m.endswith(("package.json", "package-lock.json")) and (project.root / m).stat().st_size < 400_000}
        said = "\n".join(t for m, t in texts.items() if not folder or m.startswith(folder + "/")) + json.dumps(about.get("scripts") or {})
        out += [f"{p}" + (f"  ({n})" if folder else "") for p in sorted(wanted) if not p.startswith("@types/") and not re.search(re.escape(p) + r"(?![\w-])", said)
                and p not in ("react", "react-dom", "next", "typescript")]
    return out


def inside(root, path):
    """A path from the project's folder, also when it was given from the folder the user is in."""
    path = path.replace("\\", "/")
    for c in (root / path, pathlib.Path.cwd() / path):
        c = pathlib.Path(os.path.normpath(c))
        if c.exists() and c.is_relative_to(root):
            return "" if c == root else c.relative_to(root).as_posix()
    sys.exit(f"STOP: there is no file or folder {path} in this project. Is it a table, a setting or an address? Search its name in the whole project instead.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scope", nargs="?", default="")
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--never", action="append", default=[])
    ap.add_argument("--who", metavar="PATH")
    a = ap.parse_args()
    root, _ = s.here()

    project = Project(root)
    if project.empty:
        sys.exit("STOP: facts.py needs a Git project with files in it.")
    if a.who:
        return who(project, inside(root, a.who))
    scope = inside(root, a.scope) if a.scope.strip("./\\") else ""
    names, tests = project.names, project.tests
    use = [n for n in project.code if n not in tests and (not scope or n.startswith(scope + "/") or n == scope)]
    if not use:
        there = collections.Counter(pathlib.PurePosixPath(n).suffix for n in names if pathlib.PurePosixPath(n).suffix)
        sys.exit("STOP: no code here that facts.py can follow. " + (f"Most files are {', '.join(e for e, _ in there.most_common(3))}. " if there else "") + "Read by hand, and write in the report that nothing was counted.")
    among = set(use)
    lines, broken = {n: project.lines[n] for n in use}, [n for n in project.broken if n in among]
    graph, loads = ({n: g[n] & among for n in use} for g in (project.graph, project.loads))
    lost = {n: project.lost[n] for n in use if n in project.lost}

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
        for t in sorted(graph[n]):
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
    if project.left_out:
        print(f"{project.left_out} files left out: packages, results of a build, generated code.")
    if lost:
        print(f"{sum(map(len, lost.values()))} local imports point to files that were not found, so some links may be missing: " + ", ".join(f"{sorted(set(v))[0]} in {n}" for n, v in list(lost.items())[:3]))
    for rule in a.never:
        f, arrow, t = (x.strip().replace("\\", "/").strip("/") for x in rule.partition("->"))
        under = lambda n, p: any(x == p or x.startswith(p + "/") for x in (n, brief(n)))  # noqa: E731
        if not arrow or not any(under(n, f) for n in use) or not any(under(n, t) for n in use):
            sys.exit(f"STOP: write a rule as --never \"folder -> folder\", with folders that hold code. Got: {rule}")
        show(f"RULE: {f} never uses {t}. Broken by", [f"{n} -> {x}" for n in use if under(n, f) for x in sorted(graph[n]) if under(x, t) and not under(x, f)], 40)
        if blind := {n: v for n, v in lost.items() if under(n, f)}:
            print(f"  CAN'T BE SURE: {sum(map(len, blind.values()))} imports in {f} were not found, such as {next(iter(blind.values()))[0]} in {next(iter(blind))}. Read those by hand.")
    show("PARTS (files, lines, parts that use it, parts it uses, file changes)", [f"{p}: {size[p]} files, {loc[p]} lines, used by {into[p]}, uses {len(folders[p])}, {moved[p]} changes" for p in sorted(size, key=lambda p: -loc[p])], 22)
    show("LINKS between parts (pairs of files)", [f"{f} -> {t}: {n}" for (f, t), n in edges.most_common()], 30)
    show("PARTS THAT DEPEND ON EACH OTHER", [loop(c, folders) + (f"  ({len(c)} parts in this knot)" if len(c) > 2 else "") for c in circles(folders)], 6)
    show("FILES IN A CIRCLE when the program loads", [loop(c, loads) + (f"  ({len(c)} files in this knot)" if len(c) > 2 else "") for c in circles(loads)], 8)
    show("MOST USED FILES", [f"{n}: {c} files import it" for n, c in users.most_common(10) if c > 2], 10)
    heavy = sorted((n for n in use if changes[n]), key=lambda n: -changes[n] * lines[n])
    show("BIG AND OFTEN CHANGED, where untidy code costs most", [f"{n}: {lines[n]} lines, {changes[n]} changes" for n in heavy], 8)
    pairs = [(c, p, q) for (p, q), c in together.items() if c >= 4 and c >= 0.6 * min(changes[p], changes[q]) and part(p) != part(q) and q not in graph[p] and p not in graph[q]]
    show("CHANGE TOGETHER but don't import each other, maybe one hidden rule in two places", [f"{p} + {q}: {c} times" for c, p, q in sorted(pairs, reverse=True)], 8)
    if idle := unused(project):
        show("PACKAGES NO FILE NAMES. Maybe not needed, maybe loaded by a tool", idle, 12)


if __name__ == "__main__":
    main()
