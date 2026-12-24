"""Hand edits, links, the share page, pull request comments, decisions, and PHP, Kotlin and Java facts: python -X utf8 tests/test_share.py"""
from saved import *
import copy
sys.path.insert(0,str(SK/"scripts"));import carry
note=lambda: json.loads(nf.read_text("utf-8"))
def saved(n="03"): return next(D.glob(f"TST-{n}*"))
def load(n="03"): return json.loads(saved(n).read_text("utf-8"))
def put(d,n="03"): saved(n).write_text(json.dumps(d),"utf-8")
def find(d,text): return next(e for e in d["elements"] if e.get("text")==text)
def group(d,text): g=find(d,text)["groupIds"][0];return [e for e in d["elements"] if g in e["groupIds"]]
PF="- Aa => src/b/x.ts:1\n- Bb => src/b/x.ts\n- Aa -> Bb => src/b/x.ts";C1='K("green","db","Cc","new")'
# --- hand edits
c,o=pub("03",A+","+B,PF,arrow="blue",seen="sub");ok("start",c==0,o)
d=load();t=next(e for e in group(d,"Aa") if e.get("text")=="x");t["strokeColor"]="#000000";find(d,"Bb")["y"]+=9
box=next(e for e in group(d,"Aa") if e["type"]=="rectangle" and e["width"]>60)
n_=dict(copy.deepcopy(find(d,"Aa")),id="mine",text="my note",originalText="my note",x=2000,groupIds=[],fontSize=16);ar=dict(copy.deepcopy(next(e for e in d["elements"] if e["type"]=="arrow")),id="myarrow",x=5,startBinding=dict(elementId=box["id"],focus=0,gap=4),endBinding=None)
d["elements"]=[dict(box,id="back",x=-50,width=5000,groupIds=[],boundElements=[]),*d["elements"],n_,ar];put(d)
c,o=run("project.py");ok("edits by hand are named before the work starts","By hand: the user changed TST-03" in o and "my note" in o,o)
c,o=pub("03",A+","+B,PF,arrow="blue",seen="other words");ok("edits are kept",c==0 and "by hand (5)" in o,o)
d=load();ids={e["id"] for e in d["elements"]}
ok("edits are in the new version",find(d,"my note")["x"]==2000 and next(e for e in group(d,"Aa") if e.get("text")=="x")["strokeColor"]=="#000000" and "other words" in json.dumps(d))
ok("a background stays behind",d["elements"][0]["id"]=="u-back")
ok("every inner id exists",all(b["id"] in ids for e in d["elements"] for b in e["boundElements"]) and all((e.get(k) or {}).get("elementId") in ids|{None} for e in d["elements"] for k in ("startBinding","endBinding")))
ar=next(e for e in d["elements"] if e["id"]=="u-myarrow");to=next(e for e in d["elements"] if e["id"]==ar["startBinding"]["elementId"]);ok("a hand-drawn arrow holds its card",{"type":"arrow","id":"u-myarrow"} in to["boundElements"])
ix=[e["index"] for e in d["elements"]];ok("order is valid",ix==sorted(ix) and len(set(ix))==len(ix))
c,o=pub("03",A+","+B,PF,arrow="blue",seen="third");ok("and again at the next update",c==0 and "by hand (5)" in o and find(load(),"my note"),o)
d=load();next(e for e in group(d,"Bb") if e["type"]=="rectangle" and e["width"]>60)["y"]+=40;put(d)
before=saved().read_bytes();c,o=pub("03",A+","+B+","+C1,PF+"\n- Cc => src/b/x.ts\n- Bb -> Cc => src/b/x.ts",arrow="blue",seen="third")
ok("an edit that no longer fits stops the save",c!=0 and "these edits touch" in o and "- changed rectangle" in o and saved().read_bytes()==before,o)
c,o=pub("03",A+","+B+","+C1,PF+"\n- Bb -> Cc => src/b/x.ts\n- Cc => src/b/x.ts","lifecycle","--over-my-edits",arrow="blue");ok("lost only when told",c==0 and "my note" not in saved().read_text("utf-8"),o)
d=load();d["elements"]=[e for e in d["elements"] if e.get("text")!="new"];find(d,"Aa")["text"]="Call +20 100 555 1234";put(d)
c,o=pub("03",A+","+B+","+C1,PF+"\n- Bb -> Cc => src/b/x.ts\n- Cc => src/b/x.ts",arrow="blue");ok("private words by hand are asked about",c!=0 and "wrote by hand" in o,o)
d=load();find(d,"Call +20 100 555 1234")["text"]="Aa";put(d)
c,o=pub("03",A+","+B+","+C1,PF+"\n- Bb -> Cc => src/b/x.ts\n- Cc => src/b/x.ts",arrow="blue");ok("a removed text stays removed",c==0 and "by hand (1): removed text 'new'" in o and "new" not in [e.get("text") for e in load()["elements"]],o)
E=lambda i,text,x=0,**k: dict(dict(id=i,type="text",text=text,x=x,y=0,width=10,height=10,strokeColor="b",backgroundColor="t",strokeStyle="solid",groupIds=[],boundElements=[]),**k)
base={"a":carry.seen(E("a","One")),"b":carry.seen(E("b","Two",50))}
o,k,s_=carry.carry(base,[E("a","One",strokeColor="r"),E("b","Two",50)],[E("n1","Zero"),E("n2","One",300),E("n3","Two",350)]);ok("a text that moved keeps its colour and its new place",len(k)==1 and not s_ and o[1]["strokeColor"]=="r" and o[1]["x"]==300)
o,k,s_=carry.carry(base,[E("a","Uno"),E("b","Two",50)],[E("n1","Uno"),E("n2","Two",50)]);ok("already in the script: nothing to do",not k and not s_ and len(o)==2)
o,k,s_=carry.carry(base,[E("a","Uno"),E("b","Two",50)],[E("n1","Eins"),E("n2","Two",50)]);ok("both changed it: ask",s_==["changed text 'Uno'"],str(s_))
o,k,s_=carry.carry(base,[E("b","Two",50)],[E("n1","One",400),E("n2","One",500),E("n3","Two",50)]);ok("removed, but not clear which: ask",s_==["removed text 'One'"],str(s_))
o,k,s_=carry.carry(base,[E("a","One",1.5),E("b","Two",50)],[E("n1","One"),E("n2","Two",50)]);ok("opening the file is no edit",not k and not s_ and o[0]["x"]==0)
# --- links
def links(n="03"): return [e["link"] for e in load(n)["elements"] if e.get("link")]
ok("no links without GitHub",not links());subprocess.run(["git","remote","add","origin","https://user:secret@github.com/Some/Shop.git"],cwd=P,check=True)
git("add","-A");git("commit","-qm","2");head=subprocess.run(["git","rev-parse","HEAD"],cwd=P,capture_output=True,text=True).stdout.strip()
cards='K("blue","code","Aa","x"),K("blue","code","Bb","x"),K("blue","code","Cc","x",gap=True),K("blue","code","Dd","x"),K("blue","code","Ee","x")'
w("src/b/dirty.ts","1\n");PL="- Aa => src/app/(shop)/[id]/page.tsx:1-2\n- Bb => README.md, src/b/x.ts lines 1\n- Cc => planned: see src/b/x.ts for why\n- Dd => src/b/dirty.ts\n- Ee => answered 200 when asked (24 Dec 2026)"
c,o=pub("04",cards.replace('"Aa","x"','"Aa","link"'),PL);ok("not on the server yet: no links",c==0 and not links("04") and "Links: none" in o,o)
subprocess.run(["git","update-ref","refs/remotes/origin/main",head],cwd=P,check=True);c,o=pub("04",cards,PL)
ok("links go to the exact lines",c==0 and links("04")==[f"https://github.com/Some/Shop/blob/{head}/src/app/%28shop%29/%5Bid%5D/page.tsx#L1-L2",f"https://github.com/Some/Shop/blob/{head}/README.md"],o+str(links("04")))
ok("no login in a link","secret" not in saved("04").read_text("utf-8"))
# --- share page
page=D/"_Share"/"TST - Big Shop - All Diagrams.html"
if READY:
    env["CEREBRO_BROWSER"]=BROWSER or "";env.pop("CEREBRO_BROWSER") if not BROWSER else None
    c,o=run("share.py");h=page.read_text("utf-8") if page.is_file() else "";pics=sorted(p.name for p in (D/"_Share").glob("*.png"))
    ok("page holds every picture",c==0 and h.count("data:image/webp")==4==len(pics) and "TST-04" in h and "http" not in re.sub(r"data:image/webp;base64,[^\"]*","",h),o+str(pics))
    c,o=run("project.py","rename","Bigger Shop");ok("rename moves the page and pictures",c==0 and [p.name for p in (D/"_Share").glob("*.html")]==["TST - Bigger Shop - All Diagrams.html"] and all("Bigger" in p.name for p in (D/"_Share").glob("*.png")) and len(list((D/"_Share").glob("*.png")))==4,o);run("project.py","rename","Big Shop")
    env["CEREBRO_BROWSER"]="none";old=(D/"_Share").glob("*03*.png").__next__().read_bytes()
    c,o=pub("03",A,"- Aa => src/b/x.ts","lifecycle","--over-my-edits",seen="no browser");ok("no browser: saved, and says so",c==0 and "To share: no picture" in o and "Saved:" in o,o)
else: print("skipped: share page, no browser here")
# --- decisions
def dec(*a,data=None):
    f=T/"dec.json";f.write_text(json.dumps(data),"utf-8");return run("decisions.py",*a,*([f] if data is not None else []))
c,o=run("decisions.py");ok("no decisions",c==0 and "No decisions" in o,o)
c,o=dec("save","01",data=dict(question="How do approvals survive?",status="open",waiting=["who approves?"]));ok("open decision",c==0 and "Still to answer: who approves?" in o,o)
c,o=dec("check","01",data=dict(results=[]));ok("nothing chosen, nothing to check",c!=0 and "nothing was chosen" in o,o)
c,o=dec("save","01",data=dict(question="How?",status="chosen",choice="In the app"));ok("chosen needs reason and checks",c!=0 and "'because' is empty" in o and "'checks' is empty" in o,o)
full=dict(question="How?",status="chosen",choice="In the app",because="email was lost 21 times",checks=["status changes only while waiting","a list of what waits"],closed=[dict(option="Email",why="gets lost")])
c,o=dec("save","01",data=full);ok("chosen",c==0 and "Closed: Email, because gets lost" in o,o)
c,o=run("project.py");ok("project.py names it","Decision: TST-01, chosen: How?" in o,o)
c,o=dec("check","01",data=dict(results=[dict(check=1,state="done",proof="trust me")]));ok("check wants proof and every check",c!=0 and "1 to 2" in o and "name a file" in o,o)
c,o=dec("check","01",data=dict(results=[dict(check=1,state="done",proof="planned: later on maybe"),dict(check=2,state="missing")]));ok("a plan is not built",c!=0 and "a plan is not proof" in o and "where you looked" in o,o)
c,o=dec("check","01",data=dict(results=[dict(check=2,state="missing",note="no screen in src/app"),dict(check=1,state="done",proof="src/b/x.ts:1")]));ok("half built",c==0 and "TST-01, chosen" in o and "missing: no screen" in o,o)
c,o=dec("check","01",data=dict(results=[dict(check=1,state="done",proof="src/b/x.ts:1"),dict(check=2,state="done",proof="README.md")]));ok("built",c==0 and "TST-01, built" in o,o)
c,o=dec("save","01",data=full|dict(choice="By phone"));ok("a changed mind is remembered",c==0 and "the choice was: In the app" in o,o)
c,o=dec("save","01",data=full|dict(choice="Ask a@b.com"));ok("no address in a decision",c!=0 and "email" in o,o)
c,o=dec("save","01",data=[1]);ok("not an object",c!=0 and "Traceback" not in o,o);c,o=run("decisions.py","77");ok("unknown number",c!=0 and "Traceback" not in o,o)
c,o=pub("05",A,"- Aa => planned: only seen when opened".replace("planned","assumed"),mode="design");c,o=pub("05",'K("blue","code","Aa","x",gap=True)',"- Aa => planned: only seen when opened",mode="design");ok("design without a decision is said",c==0 and "decision is not saved" in o,o)
# --- pull request comment, with a stand-in for gh
c,o=run("pr.py");ok("pr explains itself",c!=0 and "--post" in o and "Traceback" not in o,o)
fake=T/"bin";fake.mkdir();log=T/"gh.log"
(fake/"gh.py").write_text(f'''import sys,json,pathlib
a=sys.argv[1:];path=a[1];body=json.loads(sys.stdin.buffer.read()) if "--input" in a else None;log=pathlib.Path({str(log)!r})
rows=json.loads(log.read_text()) if log.is_file() else [];m=a[a.index("--method")+1] if "--method" in a else "POST" if body else "GET";rows.append([m,path,body]);log.write_text(json.dumps(rows))
ref=any(r[1].endswith("git/refs") for r in rows[:-1]);done=[r for r in rows[:-1] if r[0]=="POST" and r[1].endswith("/comments")]
if path.endswith("ref/cerebro/diagrams") and not ref: sys.stderr.write("HTTP 404");sys.exit(1)
out={{"sha":"s","html_url":"U","login":"me","title":"Add x","state":"open","head":{{"sha":"other"}},"base":{{"repo":{{"private":False}}}},"object":{{"sha":"old"}},"tree":{{"sha":"t"}}}}
if "/comments?" in path: out=[{{"id":7,"body":done[-1][2]["body"],"user":{{"login":"me"}}}}] if done and path.endswith("page=1") else []
print(json.dumps(out))''',"utf-8")
if os.name=="nt": (fake/"gh.cmd").write_text(f'@"{sys.executable}" "{fake/"gh.py"}" %*\n')
else: (fake/"gh").write_text(f'#!/bin/sh\nexec "{sys.executable}" "{fake/"gh.py"}" "$@"\n');(fake/"gh").chmod(0o755)
if os.name!="nt":
    env["PATH"]=str(fake)+os.pathsep+os.environ["PATH"]
    c,o=run("pr.py","9","04");rows=json.loads(log.read_text());ok("shows, sends nothing",c==0 and "EVERYONE" in o and "NOT SENT" in o and "| aa |" in o and all(r[0]=="GET" for r in rows),o)
    ok("says the diagram is older","Is it still right?" in o,o)
    if READY:
        env.pop("CEREBRO_BROWSER");c,o=run("pr.py","9","04","--post");rows=json.loads(log.read_text());ok("posts once",c==0 and "Posted: U" in o and not any("refs/heads" in json.dumps(r) for r in rows) and "@" not in rows[-1][2]["body"],o)
        c,o=run("pr.py","9","04","--post");rows=json.loads(log.read_text());ok("then changes the same comment",c==0 and "Changed: U" in o and rows[-1][0]=="PATCH" and rows[-1][1].endswith("comments/7"),o)
done()
