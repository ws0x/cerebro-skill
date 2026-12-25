"""Each of these was a real bug: python -X utf8 tests/test_bugs.py"""
from saved import *
import time
sys.path.insert(0,str(SK/"scripts"));import shared as s,carry
load=lambda f: json.loads(f.read_text("utf-8"))
CARD='K("blue","code","Aa","x")';OKP="- Aa => src/a/one.ts:1"
# --- two at once: nothing gets lost
def one(n,row,more={}):
    kind,a=row
    if kind=="find": f=T/f"au{n}.json";f.write_text(json.dumps({"checked":["ownership"],"findings":[{"kind":"two-writers","parts":[f"P{n}"],"title":"t","evidence":"src/a/one.ts:1","breaks":"","main_path":False,"objection":"o","fix":"f","new":True}]}),"utf-8");return run("findings.py","add",f)
    d=T/f"w{n}";d.mkdir();p=script(f"TST-{a}",f'd.head("lock","blue","TST-{a}: Big Shop, login","Sub {n}");d.zrow(0,"blue","Z",[{CARD}])',d);m=d/"m.md";m.write_text(OKP,"utf-8");return run("publish.py","TST",a,"Login "+a,"design",p,m,more=more)
got=[r for _,r in each([("pub","01"),("pub","02"),("find",0),("find",0),("find",0)],one)]
ok("saves at the same time all work",all(c==0 for c,_ in got),"\n".join(o for c,o in got if c))
gate=D/"_Cerebro"/"saving.lock";gate.write_text("test","utf-8")  # all three have read the notes before the first may save
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    for i in range(3): (T/f"own{i}").mkdir()
    jobs=[pool.submit(one,f"s{i}",("pub","02"),{k:str(T/f"own{i}") for k in ("TMPDIR","TEMP","TMP")}) for i in range(3)];end=time.time()+50
    while time.time()<end and not all(any((T/f"own{i}").iterdir()) for i in range(3)): time.sleep(.05)
    gate.unlink()
    got=[(i,j.result()) for i,j in enumerate(jobs)]
ok("the same number at once: one wins, the others hear it",sum(r[0]==0 for _,r in got)==1 and sum("another session just saved" in r[1] for _,r in got)==2,"\n".join(r[1] for _,r in got))
ok("no finding is lost",len(load(D/"_Cerebro/TST findings.json")["findings"])==3,"");ok("no waiting file stays",not list((D/"_Cerebro").rglob("*.lock"))+list((D/"_Cerebro").rglob("*.tmp")))
lock=D/"_Cerebro"/"saving.lock";lock.write_text("x");os.utime(lock,(1,1));c,o=run("project.py","right","01");ok("a lock left by a crash doesn't block",c==0,o)
# --- a used number keeps its diagram
c,o=pub("01",CARD,OKP,"data");ok("another diagram on a used number",c!=0 and "TST-01 is 'Login 01'" in o and "TST-03" in o and "--replace" in o,o)
c,o=pub("01",CARD,OKP,"data","--replace");ok("or on purpose",c==0,o)
c,o=run("project.py","back","01");ok("back brings the last version",c==0 and "Login 01" in o and any("Login 01" in f.name for f in D.glob("TST-01*")) and load(nf)["diagrams"]["01"]["mode"]=="design",o)
c,o=run("project.py","back","01");ok("back again undoes that",c==0 and load(nf)["diagrams"]["01"]["mode"]=="data",o);c,o=run("project.py","back","77");ok("nothing to go back to",c!=0 and "Traceback" not in o,o)
c,o=pub("01",CARD,OKP,"data",seen="again");ok("and saving goes on",c==0,o)
# --- secrets
z="aB3dE5fG7h"
for name,text,bad in [("npm","npm_"+z*3+"aB3dE5",1),("GitLab","glpat-"+z*2,1),("webhook","whsec_"+z*3,1),("SendGrid","SG."+z*2+"."+z*2,1),("Hugging Face","hf_"+z*3,1),("Supabase","sbp_"+"a1b2c3d4"*5,1),("DigitalOcean","dop_v1_"+"a1b2c3d4"*8,1),("Google","GOCSPX-"+z*2,1),("Stripe","sk_live_"+z*2,1),("a model key","sk-proj-"+z*2,1),("a password","DB_PASSWORD=hunter2hunter",1),("64 hex","a1b2c3d4"*8,1),
  ("AWS","AWS_SECRET_ACCESS_KEY=abcd1234/efgh5678",1),("Slack","https://hooks.slack.com/services/T0/B0/xyz",1),("a login without a name","redis://:hunter2@host",1),("a short name","DB_PASS=hunter2hunter",1),("a header","Authorization: Bearer "+"a1b2c3d4"*4,1),("a path","token: /api/v1/token",0),("code","token=cards[0][12]",0),("an example login","postgres://user:password@localhost/db",0),("a slash at the start","password=/x9Kd83hs8dh38dhs",1),("a bracket","password=abc[12defgh",1),("another word","tokenizer=cl100k_base",0),("a name of a secret","secretName: db-credentials-v2",0),("a path to a key","privateKeyPath: src/keys/v2/load.ts",0),("a number","max_tokens=12800000",0),
  ("a table","pk_organization_members",0),("a long name","convertUserV2ToLegacyFormat",0),("a commit","a1b2c3d4"*5,0),("a word","token = process.env.API_TOKEN2",0),("a class","sk-loading-spinner-large",0)]: ok("secret: "+name,bool(s.private(text))==bool(bad),str(s.private(text)))
ok("the word before it allows nothing",bool(s.private("password=hunter2hunter",(),("password",))));ok("allowed by its value, with spaces",not s.private('"password" : "hunter2hunter"',(),("hunter2hunter",)) and not s.private("password = hunter2hunter",(),("hunter2hunter",)));ok("allowed by its value alone",not s.private("DB_PASS=hunter2hunter",(),("hunter2hunter",)));ok("an unsure one can be allowed",not s.private("a1b2c3d4"*8,(),("a1b2c3d4"*8,)) and s.private("npm_"+z*4,(),("npm_"+z*4,)))
import publish
for t,bad in [("src/home/page.tsx",0),("app/(shop)/home/x.ts",0),("see /home/ann/x",1),("C:\\Users\\ann",1),("/Users/ann/x",1),("[id]/Users/list.ts",0)]: ok("a folder of this computer: "+t,bool(publish.HOME.search(t))==bool(bad))
# --- edits by hand that used to vanish
K9=next(D.glob("TST-02*.excalidraw"))
def hand(change): d=load(K9);change(d["elements"]);K9.write_text(json.dumps(d),"utf-8")
E0={"type":"rectangle","x":0,"y":0,"width":9,"height":9}
box=lambda es: next(e for e in es if e["type"]=="rectangle" and e["width"]>60)
for name,field,value in [("a thicker line","strokeWidth",4),("turned","angle",0.5),("faded","opacity",70),("a link","link","https://example.org/wiki")]:
    hand(lambda es: box(es).update({field:value}));c,o=run("project.py");ok("seen by hand: "+name,"By hand" in o,o)
    c,o=pub("02",CARD,OKP,"design",seen="s "+field);ok("kept by hand: "+name,c==0 and any(e.get(field)==value for e in load(next(D.glob("TST-02*.excalidraw")))["elements"]),o);K9=next(D.glob("TST-02*.excalidraw"))
    hand(lambda es: [e.update({field:{"strokeWidth":2,"angle":0,"opacity":100,"link":None}[field]}) for e in es if e.get(field)==value and field!="opacity"]);pub("02",CARD,OKP,"design","--over-my-edits",seen="s "+field);K9=next(D.glob("TST-02*.excalidraw"))
ok("an older record, and a link by hand",bool(s.edits({"a":s.look(dict(E0))[:9]},{"a":s.look(dict(E0,link="https://a.b"))})))
b=s.look({"type":"rectangle","x":0,"y":0,"width":9,"height":9});ok("a record of an older Cerebro still fits",carry.same(b[:9],b) and not s.edits({"a":b[:9]},{"a":b}))
# --- share.py looks before it exports
hand(lambda es: next(e for e in es if e["type"]=="text" and e["fontSize"]<18).update(text="call +20 100 123 4567"));c,o=run("share.py");ok("something private by hand isn't exported","TST-02" in o and "phone number" in o and c!=0,o)
pub("02",CARD,OKP,"design","--over-my-edits",seen="clean")
# --- decisions
j=T/"d.json";j.write_text(json.dumps({"status":"chosen","question":"q?","choice":"a","because":"3 orders a minute","closed":[{"option":"b","why":"w"}],"checks":["the order is saved before the mail goes out"],"would_change":"x"}),"utf-8");c,o=run("decisions.py","save","02",j);ok("a decision",c==0,o)
for name,res in [("a number as text",{"check":"1","state":"done","proof":"src/a/one.ts:1"}),("a diagram as proof",{"check":1,"state":"done","proof":"see TST-02"})]: j.write_text(json.dumps({"results":[res]}),"utf-8");c,o=run("decisions.py","check","02",j);ok(name+" is refused",c!=0 and "NOT SAVED" in o and "Traceback" not in o,o)
j.write_text(json.dumps({"results":[{"check":1,"state":"done","proof":"src/a/one.ts:1"}]}),"utf-8");c,o=run("decisions.py","check","02",j);ok("the line is accepted",c==0,o)
# --- damaged files
(D/"_Cerebro/OLD.json").write_text('{"name": "x',"utf-8");keep=K9.read_text("utf-8");K9=next(D.glob("TST-02*.excalidraw"));keep=K9.read_text("utf-8");K9.write_text(keep[:200],"utf-8")
c,o=run("project.py");ok("one damaged file doesn't stop the rest",c==0 and "OLD.json" in o and "TST-02" in o and "can't be read" in o and "Big Shop" in o,o)
c,o=run("project.py","new","OLD","X",cwd=T);ok("its code stays taken",c!=0 and (D/"_Cerebro/OLD.json").read_text("utf-8")=='{"name": "x',o)
c,o=pub("02",CARD,OKP,"design");ok("a damaged drawing isn't replaced in silence",c!=0 and "can't" in o and "Traceback" not in o,o);K9.write_text(keep,"utf-8");(D/"_Cerebro/OLD.json").unlink()
os.environ["CEREBRO_DIAGRAMS"]=str(D);ns=s.NOTES;s.NOTES=T/"lk";a=s.my_turn();a();b=s.my_turn();a();ok("a lock is taken away only by its owner",(s.NOTES/"saving.lock").exists());b();ok("and by its owner it is",not (s.NOTES/"saving.lock").exists());s.NOTES=ns
# --- the drawing script stays in its box
for name,code in [("format with a hidden name",'d.text(0,0,"{0.add.__globals__}".format(d),16)'),("format that reaches inside",'g=None\ndef f():\n    yield "{0.gi_frame.f_back.f_globals[os].environ[PATH]}".format(g)\ng=f()\nd.text(0,0,list(g)[0],16)'),("a pattern that takes a method",'g=None\ndef f():\n    match "{0.gi_frame}":\n        case str(format=h): yield h(g)\ng=f()\nd.text(0,0,list(g)[0],16)'),("an import that leads out",'from math import __loader__ as L\nd.text(0,0,str(L.load_module("nt").environ.get("PATH")),16)'),("format in the width",'d.text(0,0,"{0:{1.real}}".format(1,2),16)'),("format on a variable",'t="{}";d.text(0,0,t.format(d),16)')]: p=script("TST-09",code);c,o=run("draw.py",p);ok(name,c!=0 and "STOP" in o,o)
p=script("TST-09",'d.head("lock","blue","TST-09: Big Shop, x","{} left".format(3));d.zrow(0,"blue","Z",[%s])'%CARD);c,o=run("draw.py",p);ok("a plain format works",c==0,o)
p=script("TST-09","while True: pass");env["CEREBRO_PATIENCE"]="2";c,o=run("draw.py",p);ok("a script that never ends is stopped",c!=0 and "2 seconds" in o,o);p=script("TST-09","sum(range(10**12))");c,o=run("draw.py",p);ok("one endless calculation is stopped",c!=0,o);env.pop("CEREBRO_PATIENCE")
# --- small ones
m=T/"bom.md";m.write_text(OKP,"utf-8-sig");p=script("TST-03",f'd.head("lock","blue","TST-03: Big Shop, x","S");d.zrow(0,"blue","Z",[{CARD}])');c,o=run("publish.py","TST","03","X Y","data",p,m);ok("a proof file with a mark at its start",c==0,o)
c,o=run("publish.py","TST","03","X Y","data",p,T/"none.md");ok("no proof file",c!=0 and "Traceback" not in o,o);m.write_text(OKP,"utf-16");c,o=run("publish.py","TST","03","X Y","data",p,m);ok("a proof file in another encoding",c!=0 and "Traceback" not in o,o)
git("-c","user.name=GitHub Actions","commit","--allow-empty","-qm","bot");ok("a robot is nobody's name","GitHub Actions" not in s.people(P))
c,o=pub("04",'K("blue","code","Folder","x")',"- Folder => src/a/","structure");w("src/a/three.ts","changed\n");c,o=run("project.py");ok("a folder's contents are compared",re.search(r"TST-04.*1 file.* changed inside",o),o)
# --- the address of the server changes
git("remote","add","origin","https://github.com/ann/shop.git");c,o=pub("05",CARD,OKP,"data");ok("a server added later is noted",load(nf)["repo"]=="ann/shop",o)
git("remote","set-url","origin","https://github.com/ann/new-shop.git");c,o=run("project.py");ok("a renamed server is explained",c==0 and "relink TST" in o,o)
c,o=run("project.py","relink","TST");ok("and joined again",c==0 and load(nf)["repo"]=="ann/new-shop",o)
import subprocess as sp;other=T/"other";other.mkdir();sp.run(["git","init","-q"],cwd=other);c,o=run("project.py","relink","TST",cwd=other);ok("not by a stranger",c!=0 and "STOP" in o and load(nf)["repo"]=="ann/new-shop",o)
done()
