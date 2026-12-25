"""Setup, code facts, names, findings and the layout checker: python -X utf8 tests/test_cerebro.py (needs Git; the preview check needs a browser)"""
from common import *
git("init","-q")
# --- first run
c,o=run("project.py");ok("first run asks for a folder",c!=0 and "first run" in o and "setup.py folder" in o and "Traceback" not in o,o)
c,o=run("setup.py");ok("setup says not ready",c!=0 and "NOT CHOSEN" in o and "folder" in o,o)
c,o=run("setup.py","folder",T/"new one"/"ünï");ok("setup makes the folder",(T/"new one"/"ünï").is_dir() and "Diagrams:" in o,o)
(T/"file").write_text("x");c,o=run("setup.py","folder",T/"file");ok("setup refuses a file",c!=0 and "STOP" in o,o)
c,o=run("setup.py","folder",D);ok("setup is remembered",json.loads((T/"home"/"settings.json").read_text("utf-8"))["diagrams"]==str(D),o)
READY="READY" in o and "NOT READY" not in o
seeing=dict(env);env["CEREBRO_BROWSER"]="none"  # pictures only where a check needs one
c,o=run("setup.py","nonsense");ok("setup explains itself",c!=0 and "folder" in o,o)
# --- facts
w("tsconfig.json",'{ // c\n "compilerOptions":{"baseUrl":".","paths":{"@/*":["./src/*"],},},}')
w("src/a/one.ts",'import {\n two,\n} from "@/b/two"\nimport type { T } from "./types"\nimport "../styles.css"\nexport const s = "from \'nowhere\'"\n')
w("src/b/two.ts",'export { x } from "../a/three.js"\nconst l = () => import("../a/one")\n// import z from "../c/ghost"\n')
w("src/a/three.ts",'import {two} from "../b/two"\nexport const x=1\n')
w("src/a/types.ts",'import type {q} from "./one"\nexport type T=1\n')
w("src/a/miss.ts",'import y from "./gone"\nimport r from "react"\n')
w("src/a/one.test.ts",'import "./one"\n')
w("packages/ui/package.json",'{"name":"@x/ui"}');w("packages/ui/src/index.ts","export {}\n");w("apps/web/m.ts",'import {b} from "@x/ui"\n')
w("py/pkg/__init__.py","");w("py/pkg/a.py","from . import b\nfrom .sub.c import z\nfrom typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from pkg.d import q\n")
w("py/pkg/b.py","def f():\n    from pkg import a\n");w("py/pkg/sub/__init__.py","");w("py/pkg/sub/c.py","import pkg.a\n");w("py/pkg/d.py","from .a import x\n")
w("py/bad.py","def (:\n");w("srv/main.go","package main\n");w("srv/x.scala","object X\n");w("node_modules/z/i.js","x");w("src/ünï/ä.ts",'import "../a/one"\n')
git("add","-A");git("commit","-qm","1")
c,o=run("facts.py")
ok("facts runs",c==0,o)
ok("ts circle with alias, .js and multi-line",re.search(r"src/a/three\.ts -> src/b/two\.ts -> src/a/three\.ts\b|src/b/two\.ts -> src/a/three\.ts -> src/b/two\.ts\b",o),o)
ok("lazy and type imports make no load circle","one.ts -> " not in o.split("FILES IN A CIRCLE")[1].split("MOST")[0] and "pkg/d.py" not in o.split("FILES IN A CIRCLE")[1].split("MOST")[0],o)
ok("python circle",re.search(r"py/pkg/a\.py -> py/pkg/sub/c\.py|py/pkg/sub/c\.py -> py/pkg/a\.py",o),o)
ok("workspace package","apps/web -> packages/ui: 1" in o,o)
ok("lost import counted once","1 local imports point" in o,o)
ok("a language it can't read is named","1 .scala files" in o,o);ok("broken file named","py/bad.py" in o,o);ok("tests left out","1 test files" in o,o)
ok("unicode path","src/ünï -> src/a: 1" in o,o);ok("comment is ignored","ghost" not in o)
c,o=run("facts.py","src");ok("scope",c==0 and "src/a" in o and "py/" not in o,o)
c,o=run("facts.py","nope");ok("bad scope stops",c!=0 and "STOP" in o,o)
c,o=run("facts.py",cwd=T);ok("no git stops",c!=0 and "Traceback" not in o,o)
# --- publish + outdated
c,o=run("findings.py");ok("findings need a code",c!=0 and "STOP" in o,o)
c,o=run("project.py","new","TST","Test: Shop");ok("colon in a project name",c!=0 and "STOP" in o,o)
c,o=run("project.py","rename","X");ok("rename needs a code",c!=0 and "Traceback" not in o,o)
c,o=run("project.py","new","TST","Test Shop");ok("register",c==0,o)
sys.path.insert(0,KIT);import kit;K=kit.K
def draw(num,body="Runs.",title=None):
    return script(f"TST-{num}",f'd.head("lock","blue",{title or f"TST-{num}: Test Shop, login"!r},"Sub");d.zrow(0,"blue","Z",[K("blue","code","One",{body!r}),K("blue","code","Plan","New.",gap=True)])')
pr=T/"p.md";pr.write_text("- One => src/a/one.ts\n- Plan => planned: loses no work\n## Decision\nPick one.",encoding="utf-8")
c,o=run("publish.py","TST","01","Login","design",draw("01"),pr);ok("publish still works",c==0,o);ok("file has code, project and purpose",(D/"TST-01 - Test Shop - Login.excalidraw").is_file(),o)
for what,title in (("no project","TST-02: Login"),("wrong number","TST-03: Test Shop, login"),("glued name","TST-02: Test Shopping, login")):
    c,o=run("publish.py","TST","02","Login","lifecycle",draw("02",title=title),pr);ok("title refused: "+what,c!=0 and "32px title" in o,o)
c,o=run("publish.py","TST","02","Test Shop Login","lifecycle",draw("02"),pr);ok("project name given twice",c!=0 and "only the purpose" in o,o)
c,o=run("publish.py","TST","02","A/B","lifecycle",draw("02"),pr);ok("slash in purpose",c!=0 and "NOT SAVED" in o,o)
if READY:
    r=subprocess.run([sys.executable,"-X","utf8",str(SK/"kit"/"render.py"),str(T/"png"),str(D/"TST-01 - Test Shop - Login.excalidraw")],env=seeing,capture_output=True,text=True,encoding="utf-8")
    p=T/"png"/"TST-01 - Test Shop - Login.png";ok("preview is a picture",r.returncode==0 and p.read_bytes()[:4]==b"\x89PNG" and p.stat().st_size>20000,r.stdout+r.stderr)
else: print("skipped: preview, no browser here")
r=subprocess.run([sys.executable,"-X","utf8",str(SK/"kit"/"render.py"),str(T/"png"),str(D/"TST-01 - Test Shop - Login.excalidraw")],env=env|{"CEREBRO_BROWSER":"no-such-browser"},capture_output=True,text=True,encoding="utf-8");ok("no browser is explained",r.returncode!=0 and "NO PREVIEW" in r.stderr and "Traceback" not in r.stderr,r.stderr)
c,o=run("project.py");ok("unchanged",'its files are unchanged' in o,o)
w("src/b/two.ts","//x\n");c,o=run("project.py");ok("other file changed: still fine",'its files are unchanged' in o,o)
w("src/a/one.ts","//x\n");c,o=run("project.py");ok("uncommitted change seen",'LOOK AGAIN: 1 of 1' in o,o)
c,o=run("publish.py","TST","02","Login","lifecycle",draw("02","mail a@b.com"),pr);ok("email blocked",c!=0 and "email" in o,o)
c,o=run("publish.py","TST","02","Change It","change",draw("02"),pr);c,o=run("project.py");ok("change is a snapshot","a snapshot of one change" in o,o)
nf=D/"_Cerebro"/"TST.json";j=json.loads(nf.read_text("utf-8"));j["diagrams"]["01"]["commit"]="deadbeef"*5;nf.write_text(json.dumps(j),"utf-8")
(D/"TST-09 mine.excalidraw").write_text("{}");clash=D/"TST-01 - Big Shop - Login.excalidraw";clash.write_text("mine")
c,o=run("project.py","rename","Big Shop");ok("rename never overwrites",c!=0 and clash.read_text()=="mine" and (D/"TST-02 - Test Shop - Change It.excalidraw").is_file(),o);clash.unlink()
c,o=run("project.py","rename","Big Shop");ok("rename moves the files",c==0 and clash.is_file() and (D/"TST-02 - Big Shop - Change It.excalidraw").is_file() and (D/"TST-09 mine.excalidraw").is_file() and "(Big Shop)" in o,o)
(D/"TST-09 mine.excalidraw").unlink()
c,o=run("publish.py","TST","01","Login","design",draw("01"),pr);ok("old project name in the title refused",c!=0 and "Big Shop" in o,o)
c,o=run("publish.py","TST","01","Sign In","design",draw("01",title="TST-01: Big Shop, sign in"),pr);ok("update after rename archives the old one",c==0 and (D/"TST-01 - Big Shop - Sign In.excalidraw").is_file() and not clash.exists() and len(list((D/"_Archive").iterdir()))==1,o)
nf=D/"_Cerebro"/"TST.json";j=json.loads(nf.read_text("utf-8"));j["diagrams"]["01"]["commit"]="deadbeef"*5;nf.write_text(json.dumps(j),"utf-8")
c,o=run("project.py");ok("a lost commit doesn't matter","commit deadbee | its files are unchanged" in o,o)
j["diagrams"]["01"].pop("marks");nf.write_text(json.dumps(j),"utf-8")
c,o=run("project.py");ok("unknown commit is honest","can't tell" in o and c==0,o)
# --- findings
def F(**k): return dict(dict(kind="two-writers",parts=["Orders API","Import job"],title="Both write",evidence="src/a/one.ts:1",breaks="no order is lost",main_path=True,objection="rare",fix="one owner"),**k)
def add(fs,checked=("ownership",),**k):
    f=T/"a.json";f.write_text(json.dumps(dict(checked=list(checked),findings=fs,**k)),"utf-8");return run("findings.py","add",f)
ID="two-writers--import-job+orders-api"
c,o=add([F()],unknown=["backups: no access"]);ok("add",c==0 and "[fix now]" in o and ID in o and "no access" in o,o)
c,o=add([F(parts=["import job","orders api"],title="Reworded",breaks="",main_path=False)]);ok("same identity, new level",o.count(ID)==1 and "[just note it]" in o,o)
c,o=run("findings.py","accept",ID,"one admin only");c,o=add([F()]);ok("accepted stays accepted",f"accepted: {ID}" in o and "[fix now]" not in o,o)
c,o=run("findings.py","fixed",ID,"src/a/one.ts:1 has one owner now");c,o=add([F()]);ok("fixed comes back open","came back" in o,o)
c,o=add([]);ok("missing is not fixed","Not seen this time" in o and "[fix now]" in o,o)
c,o=add([],checked=("coupling",));ok("unchecked group says nothing","Not seen" not in o,o)
for name,fs,k in [("unknown kind",[F(kind="nope")],{}),("no evidence",[F(evidence=" ")],{}),("main_path text",[F(main_path="yes")],{}),("group not checked",[F(kind="circle")],{}),("twice",[F(),F()],{}),("leak",[F(evidence="ghp_"+"a"*30)],{}),("bad group",[F()],{"checked":["x"]}),("not a dict",["x"],{}),("kind is a list",[F(kind=["a"])],{}),("checked nested",[F()],{"checked":[["a"]]})]:
    before=(D/"_Cerebro"/"TST findings.json").read_bytes();c,o=add(fs,**k)
    ok("refuses "+name,c!=0 and "NOT SAVED" in o and "Traceback" not in o and before==(D/"_Cerebro"/"TST findings.json").read_bytes(),o)
c,o=run("findings.py","accept","nope","x");ok("accept unknown",c!=0 and "STOP" in o,o)
c,o=run("project.py");ok("findings are not a project",c==0 and "Findings:" in o,o)
# --- layout checker, tags and proof paths
sys.path.insert(0,KIT)
import kit as k
def layout(name,make):
    d=k.D(1);make(d);f=T/f"{name}.excalidraw";d.save(str(f));r=subprocess.run([sys.executable,"-X","utf8",str(SK/"kit"/"check.py"),str(f)],capture_output=True,text=True,encoding="utf-8");return r.stdout+r.stderr
two=[("A","blue","person"),("B","purple","server")]
o=layout("lanes",lambda d:d.lanes(0,two,[dict(l=0,c=0,card=k.K("blue","doc","Up","x",k="1"),to=[1]),dict(l=1,c=0,card=k.K("purple","doc","Down","x",k="2"))],3));ok("lane arrows miss the number tags","PROBLEMS: 0" in o,o)
def tagged(d):
    a,y=d.zrow(0,"blue","Top",[k.K("blue","doc","Up","x")]);d.link(a[0],d.card(400,y+110,760,k.K("purple","doc","Down","x",k="9"),tag=None))
o=layout("tag",tagged);ok("the checker names arrow and card","arrow Up -> Down crosses text '9' on card 'Down'" in o,o)
def loose(d): at=len(d.e);d.text(1500,80,"a note that runs out",16);d.zone(0,0,1560,200,"blue","Zone",at)
o=layout("loose",loose);ok("text that leaves its zone is seen","text leaves its zone" in o,o)
ok("numbered titles are not indented","\n   " not in k.wrap("2. Submit for approval",18,120,False))
bad_proof=T/"bad.md";bad_proof.write_text(pathlib.Path(pr).read_text("utf-8").replace("src/a/one.ts","src/a/nothere.ts, src/a/one.ts:999"),"utf-8")
c,o=run("publish.py","TST","03","Paths","design",draw("03",title="TST-03: Big Shop, paths"),bad_proof);ok("wrong proof paths stop the save",c!=0 and "no file or folder src/a/nothere.ts" in o and "has no line 999" in o and not list(D.glob("TST-03*")),o)
# --- slanted arrows
def slant(*pts,extra=None):
    def f(d):
        a=d.card(0,200,300,k.K("blue","code","A","a"),120);b=d.card(700,700,300,k.K("blue","code","B","b"),120);d.card(600,250,300,k.K("blue","code","Bystander","c"),120)
        d.arrow(list(pts),"blue",a["id"],b["id"])
        if extra: d.arrow(extra,"red")
    return f
def half(x):
    def f(d): c=d.card(0,200,300,k.K("blue","code","Card","a"),120);d.text(x,240,"yes",14)
    return f
ok("text half over a card is seen","half over card" in (o:=layout("half",half(-18))),o);ok("text beside a card is fine","PROBLEMS: 0" in (o:=layout("half2",half(-40))),o)
def steps(d):
    a,_,y=d.gates(0,"yellow","Checks",[k.K("blue","cart","One","a",k="1"),k.K("yellow","box","Two","b")],[None,k.K("red","cross","No","c")]);d.link(a[0],a[1],"blue","yes")
    b,low,y2=d.gates(y+56,"purple","Work",[k.K("purple","code","Three","c")],[None]);d.turn(a[1],b[0],"blue",y+28,"yes")
import io,tokenize
def newer(p):
    """Lines with an f-string that only Python 3.12 can read: its own quote or a backslash inside the braces."""
    if not hasattr(tokenize,"FSTRING_START"): compile(p.read_text("utf-8"),str(p),"exec");return []
    out,st=[],[]
    for x in tokenize.generate_tokens(io.StringIO(p.read_text("utf-8")).readline):
        if x.type==tokenize.FSTRING_START:
            q=x.string.lstrip("rRfFbB");out+=[x.start[0]]*any(q==o or(len(o)==1 and q[0]==o) for o in st);st.append(q)
        elif x.type==tokenize.FSTRING_END: st.pop()
        elif st and x.type==tokenize.STRING and any((o in x.string) or "\\" in x.string for o in st): out.append(x.start[0])
    return out
py=[*SK.parent.parent.rglob("*.py")];bad_={p.name:newer(p) for p in py if newer(p)};ok("every script reads on Python 3.11",len(py)>15 and not bad_,str(bad_))
ok("wrong icon names the right ones","There are: firewall" in run("draw.py",script("ic",'d.head("refresh","blue","a","b")'))[1])
ok("steps that can fail",("PROBLEMS: 0" in (o:=layout("gates",steps))),o)
o=layout("slant",slant((300,320),(700,696)));ok("a slanted arrow may pass beside a card","PROBLEMS: 0" in o,o)
o=layout("slant2",slant((304,220),(950,400)));ok("a slanted arrow through a card is seen","crosses card Bystander" in o,o)
o=layout("slant3",slant((300,320),(700,696),extra=[(300,690),(690,400)]));ok("slanted arrows that cross are seen","arrows cross" in o,o)
# --- text limits and links
t=(SK/"SKILL.md").read_text("utf-8");desc=re.search(r"^description: (.*)$",t,re.M).group(1)
print("description",len(desc),"| SKILL words",len(t.split()))
ok("description <= 600",len(desc)<=600);ok("SKILL <= 1700 words",len(t.split())<=1700)
ok("nothing personal",not [f for f in SK.rglob("*") if f.suffix in (".md",".py",".json") and re.search(r"\b[a-z]:\\(?!n)",f.read_text("utf-8"),re.I)])
for f in SK.rglob("*.md"):
    for l in re.findall(r"\]\(([^)#:]+)\)",f.read_text("utf-8")): ok(f"link {f.name}->{l}",(f.parent/l).exists())
import importlib.util
g=(SK/"reference/debt.md").read_text("utf-8");ks=re.findall(r"^\| `([\w-]+)`",g,re.M);ok("kinds unique",len(ks)==len(set(ks)));print(len(ks),"kinds")
done()
