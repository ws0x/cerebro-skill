"""Long files, slow patterns, and moving up from version 1.1.0: python -X utf8 tests/test_upgrade.py"""
from saved import *
sys.path.insert(0,str(SK/"scripts"));import shared as s,carry
load=lambda f: json.loads(f.read_text("utf-8"));E0={"type":"rectangle","x":0,"y":0,"width":9,"height":9}
A0={"type":"arrow","x":0,"y":0,"width":90,"height":40,"points":[[0,0],[50,0],[50,40],[90,40]]}
for name,e,change in [("a hatched fill",E0,{"fillStyle":"hachure"}),("rougher lines",E0,{"roughness":2}),("another font",dict(E0,type="text",text="x",fontFamily=5),{"fontFamily":6}),("an arrow led another way",A0,{"points":[[0,0],[20,0],[20,40],[90,40]]}),("an arrow with one more bend",A0,{"points":[[0,0],[90,40]]})]:
    ok("seen as an edit: "+name,bool(s.edits({"a":s.look(dict(e,fillStyle=e.get("fillStyle","solid"),roughness=1))},{"a":s.look(dict(e,fillStyle="solid",roughness=1)|change)})))
ok("a hair's difference in an arrow is none",not s.edits({"a":s.look(A0)},{"a":s.look(dict(A0,points=[[0,0],[51,0],[50,41],[90,40]]))}))
ok("a record of 15 fields still fits",not s.edits({"a":s.look(E0)[:15]},{"a":s.look(E0)}))
import facts,leads,time
def quick(name,f,limit=5):
    t0=time.time();f();took=time.time()-t0;ok("quick enough: "+name,took<limit,f"{took:.1f} s")
YML=[rx for k,e,rx in leads.FIND if ".yml" in e][0]
quick("blank lines in YAML",lambda: list(YML.finditer("\n"*20000)));quick("one long blank line in YAML",lambda: list(YML.finditer(" "*200000)))
ok("cron is still found",[m.group(3) for m in YML.finditer("on:\n  schedule:\n    - cron: '5 4 * * *'\n\n\n  cron: 1 2 3 4 5\n")]==["5 4 * * *","1 2 3 4 5"])
quick("one long word looked through for private things",lambda: s.private("a"*40000))
quick("blank lines in C# and Swift",lambda: (facts.CS_TYPE.findall("\n"*20000),facts.SWIFT_TYPE.findall("\n"*20000)))
quick("two lists of braces",lambda: s.aligned(["{","}"]*950,["}","{","{","}"]*475))
ok("moved lines are followed past braces",s.aligned(["x","}","a","}","b"],["}","a","}","b"])[4]==3)
names=[f"d{n%500}/m{n}.py" for n in range(5000)];p=facts.Py(set(names))
quick("5000 Python files without packages",lambda: [p.module(w,h) for h in names for w in ("os","numpy.linalg",f"m{int(h.split('m')[-1][:-3])}")])
ok("a neighbour first, then anywhere",p.module("m7","d7/m507.py")=="d7/m7.py" and p.module("m8","d7/m507.py")=="d8/m8.py" and p.module("os","d7/m507.py") is None)
ok("a very long word in a proof is a text",s.cited("`"+"x"*300+"/y.ts`",D)[0]==[])
ok("a name too long for a file on Linux",bool(s.bad_name("日"*58)) and not s.bad_name("日本語の店"))
# --- moving up from 1.1.0, and living beside it
def old_kit(e):  # 1.1.0 kept nine fields, and put the box of a tag elsewhere
    return {x["id"]: s.look(x)[:9] for x in e}
R=lambda i,x,w=30,h=20,y=0,c="#111111",t="rectangle",g=(),**k: dict({"id":i,"type":t,"x":x,"y":y,"width":w,"height":h,"strokeColor":c,"backgroundColor":"#fff","strokeStyle":"solid","strokeWidth":1,"groupIds":list(g)},**k)
def C_(n,x,name,y=0,tag=60):  # a card: box, tag, title, text
    i=str(n);return [R("b"+i,x,200,100,y,g=[i]),R("t"+i,x+tag,30,20,y-14,g=[i]),R("k"+i,x+tag+5,9,14,y-11,t="text",g=[i],text=i,fontSize=13),R("n"+i,x+50,80,20,y+40,t="text",g=[i],text=name,fontSize=18),R("x"+i,x+20,20,20,y+70,t="text",g=[i],text="x",fontSize=15)]
def after(was,user,newer): out,kept,stuck=carry.carry(old_kit(was),user,newer);return {e["id"]:e for e in out},stuck
drag=lambda es,by: [dict(e,x=e["x"]+by) for e in es];red=lambda es,i: [dict(e,backgroundColor="red") if e["id"]==i else e for e in es]
was=C_(1,0,"Aa")+C_(2,300,"Bb")
out,stuck=after(was,C_(1,0,"Aa")+drag(C_(2,300,"Bb"),500),C_(1,0,"Aa",tag=14)+C_(2,300,"Bb",tag=14));ok("a card with a tag, dragged before the upgrade",not stuck and out["b2"]["x"]==800 and out["t2"]["x"]==814 and out["t1"]["x"]==14,str(stuck))
out,stuck=after(was,C_(1,0,"Aa"),C_(1,0,"Aa",tag=14)+C_(2,300,"Bb",tag=14));ok("one that was deleted leaves nothing",set(out)=={"b1","k1","t1","n1","x1"} and not stuck,str((sorted(out),stuck)))
REDS=lambda out: [i for i,e in out.items() if e["backgroundColor"]=="red"]
for name,newer,want in [("a zone above, and another neighbour",C_(1,0,"Bb",y=300)+C_(2,300,"Cc",y=300),["b1"]),("the same places, other cards",C_(1,0,"Bb")+C_(2,300,"Cc"),["b1"]),("the other order",C_(1,0,"Bb")+C_(2,300,"Aa"),["b1"]),("the other order, and lower",C_(1,0,"Bb",y=300)+C_(2,300,"Aa",y=300),["b1"]),("only a new name",C_(1,0,"Aa")+C_(2,300,"Bb, renamed"),["b2"])]:
    out,stuck=after(was,red(was,"b2"),newer);ok("a red box stays with its card: "+name,REDS(out)==want and not stuck,str((REDS(out),stuck)))
out,stuck=after(was,red(was,"b2"),C_(1,0,"Aa",y=300)+C_(2,300,"Cc",y=300));ok("its card is gone, so it asks",not REDS(out) and bool(stuck),str(REDS(out)))
out,stuck=after(was,C_(1,0,"Aa"),C_(1,0,"Aa",y=300)+C_(2,300,"Cc",y=300));ok("a new card keeps its box",{"b2","n2"}<=set(out),str(sorted(out)))
# --- arrows, and a card that is only half there
def Y_(n,x,to,a,b,y=50): return dict(R("y"+str(n),x,to-x,0,y,t="arrow"),points=[[0,0],[to-x,0]],startBinding={"elementId":a},endBinding={"elementId":b})
def now_(es,user,newer): out,kept,stuck=carry.carry({e["id"]:s.look(e) for e in es},user,newer);return {e["id"]:e for e in out},stuck
two=lambda a,b,y=0,x=300: C_(1,0,a,y=y)+C_(2,x,b,y=y)+[Y_(1,204,x-4,"b1","b2",y+50)];was=two("Aa","Bb");no=[e for e in was if e["id"]!="y1"]
out,stuck=now_(was,no,two("Aa","Bb"));ok("a deleted arrow stays away","y1" not in out and not stuck,str(stuck))
out,stuck=now_(was,no,two("Aa","Bb",300));ok("also when the row moved","y1" not in out and not stuck,str(stuck))
out,stuck=now_(was,no,two("Bb","Cc"));ok("an arrow between other cards is another arrow","y1" in out,str(sorted(out)))
out,stuck=now_(was,red(was,"y1"),two("Bb","Cc"));ok("and takes no colour from it",not REDS(out) and bool(stuck),str(REDS(out)))
out,stuck=now_(was,red(was,"y1"),two("Aa","Bb",300,500));ok("a red arrow moves with its cards",REDS(out)==["y1"] and out["y1"]["points"][-1]==[292,0] and out["y1"]["y"]==350 and not stuck,str((stuck,out["y1"])))
bent=[dict(e,points=[[0,0],[40,30],[92,0]],height=30) if e["id"]=="y1" else e for e in was];out,stuck=now_(was,bent,two("Aa","Bb",0,500));ok("one led another way by hand is asked about",bool(stuck),str(stuck))
out,stuck=now_(was,bent,was);ok("and kept where nothing moved",len(out["y1"]["points"])==3 and not stuck,str(stuck))
small=lambda es: [dict(e,width=150) if e["id"] in ("b1","b2") else e for e in es]
out,stuck=now_(was,red(was,"y1"),small(was));ok("a red arrow stays tied when its cards change size",REDS(out)==["y1"] and out["y1"]["startBinding"]["elementId"]=="b1" and out["y1"]["endBinding"]["elementId"]=="b2",str((stuck,out["y1"])))
out,stuck=now_(was,C_(1,0,"Aa"),small(C_(1,0,"Aa")+C_(2,300,"Bb")));ok("a deleted card never leaves an empty box",bool(stuck),str(sorted(out)))
N={"AAA":{"folder":str(P),"repo":"","diagrams":{}},"BBB":{"folder":str(T/"wt"),"repo":"","diagrams":{}}};git("worktree","add","-q",str(T/"wt"))
ok("a worktree with its own code",s.find(N,T/"wt","")=="BBB" and s.find({"AAA":N["AAA"]},T/"wt","")=="AAA" and s.find(N,P,"")=="AAA")
f=T/"X.shape.json";full={"a":s.look(E0)};s.keep_shape(f,full);ok("1.1.0 finds the nine fields it knows",len(load(f)["a"])==9 and s.kept_shape(f)==full)
f.write_text(json.dumps({"a":s.look(dict(E0,x=70))[:9]}),"utf-8");ok("what 1.1.0 saved since then counts",s.kept_shape(f)["a"][2]==70)
c,o=pub("03",'K("blue","mail","Help","help@bakery.example")',"- Help => src/a/one.ts:1","design","--allow","help@bakery.example");NF=D/"_Cerebro/TST.json";n=load(NF);n["diagrams"]["03"].pop("allow",None);NF.write_text(json.dumps(n),"utf-8")
c,o2=run("share.py");ok("an old diagram with an address is asked about","help" in o2 and "Not exported" in o2,o+o2)
c,o=run("share.py","--allow","help@bakery.example");ok("and the answer is kept",load(NF)["diagrams"]["03"].get("allow")==["help@bakery.example"],o);c,o=run("share.py");ok("so nobody asks again","Not exported" not in o,o)
c,o=pub("03",'K("blue","mail","Help","help@bakery.example")',"- Help => src/a/one.ts:1","design");ok("nor at the next save",c==0 and load(NF)["diagrams"]["03"]["allow"]==["help@bakery.example"],o)
done()
