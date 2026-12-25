"""The kit and the layout check: arrows, lanes, text in any script, bars: python -X utf8 tests/test_draw.py"""
from saved import *
sys.path[:0]=[KIT,str(SK/"scripts")]
import kit as k
import shared as s
def look(name,make):
    d=k.D(1);make(d);f=T/f"{name}.excalidraw";d.save(str(f));r=subprocess.run([sys.executable,"-X","utf8",str(SK/"kit"/"check.py"),str(f)],capture_output=True,text=True,encoding="utf-8");return d,r.stdout+r.stderr
def drawings(rows): return each(rows,lambda n,r: look(f"d{n}",r[1]))
def c(d,x,y,t,w=300,col="blue"): return d.card(x,y,w,k.K(col,"code",t,"x"))
def arrows(d): return [e for e in d.e if e["type"]=="arrow"]
def touches(d):
    """Every arrow starts and ends at the edge of the cards it is tied to."""
    by={e["id"]:e for e in d.e}
    for a in arrows(d):
        for b,(px,py) in ((a["startBinding"],a["points"][0]),(a["endBinding"],a["points"][-1])):
            q,x,y=by[b["elementId"]],a["x"]+px,a["y"]+py
            if max(q["x"]-x,x-q["x"]-q["width"],q["y"]-y,y-q["y"]-q["height"])>5: return False
    return True
# --- arrows between any two cards
def two(x,y,**o): return lambda d: d.link(c(d,600,400,"A"),c(d,x,y,"B"),"blue","label",**o)
for (name,_),(d,o) in drawings([(f"link to {x},{y}",two(x,y)) for x,y in ((600,100),(600,700),(100,400),(1100,400),(100,100),(1100,100),(100,700),(1100,700),(700,700),(890,700))]+[("link with a far at",two(700,700,at=50)),("link sideways with a far at",two(1100,400,at=900)),("link to itself",lambda d:(lambda a:d.link(a,a,"blue","again"))(c(d,600,400,"A")))]):
    ok(name,"PROBLEMS: 0" in o and touches(d) and len(arrows(d))==1,o)
for (name,_),(d,o) in drawings([(f"route {p} to {q}",lambda d,p=p,q=q:d.route(c(d,100,100,"A"),c(d,900,600,"B"),"blue","label",side=(p,q))) for p,q in (("right","top"),("bottom","left"),("right","left"),("bottom","top"))]+[("route round something",lambda d:(lambda a,m,b:d.route(a,b,"blue","past",side=("top","top")))(c(d,0,200,"A"),c(d,500,200,"M"),c(d,1000,200,"B")))]):
    ok(name,"PROBLEMS: 0" in o and touches(d),o)
d,_=look("dash",lambda d:(lambda a,b,e:(d.route(a,b,dash=True),d.loop(a,dash=True),d.down(a,e,"blue",300,dash=True),d.turn(b,e,"blue",330,dash=True)))(c(d,0,100,"A"),c(d,600,100,"B"),c(d,0,400,"C")));ok("every arrow can be dashed",[a["strokeStyle"] for a in arrows(d)]==["dashed"]*4)
# --- lanes
L=[("Sales","blue","person"),("Office","purple","server"),("Bank","orange","bank" if "bank" in getattr(k,"ICONS",()) else "globe")]
def st(l,col,t,*to): return dict(l=l,c=col,card=k.K(L[l][1],"doc",t,"x",k=t),to=list(to))
LANES=[("a no goes back",[st(0,0,"1",1),st(1,1,"2",(2,"yes"),(0,"no")),st(1,2,"3")]),("back in the same lane",[st(0,0,"1",1),st(0,1,"2",2),st(0,2,"3",(0,"again"))]),("past a card",[st(0,0,"1",(1,"yes"),(2,"no")),st(0,1,"2",2),st(0,2,"3")]),
 ("yes and no down",[st(0,1,"1",(1,"yes"),(2,"no")),st(1,1,"2"),st(1,3,"3")]),("three from one",[st(1,1,"1",(1,"up"),(2,"down"),(3,"on")),st(0,1,"2"),st(2,1,"3"),st(1,2,"4")]),("the way beside is taken",[st(0,0,"1",(2,"skip"),1),st(0,1,"2"),st(1,2,"3")]),("up and down again",[st(0,0,"1",1),st(1,0,"2",(0,"ask again"))])]
for (name,steps),(d,o) in zip(LANES,(x[1] for x in drawings([(n_,lambda d,q=q:d.lanes(0,L,q,4)) for n_,q in LANES]))):
    ok("lanes: "+name,"PROBLEMS: 0" in o and touches(d) and len(arrows(d))==sum(len(q["to"]) for q in steps) and len(d.placed)==len(steps),o)
for name,q in (("a step that isn't there",[st(0,0,"1",7)]),("an arrow to itself",[st(0,0,"1",0)]),("a lane that isn't there",[dict(l=5,c=0,card=k.K("blue","doc","A","x"))]),("to is a number",[dict(l=0,c=0,card=k.K("blue","doc","A","x"),to=1)])):
    try: k.D(1).lanes(0,L,q,3);ok("lanes refuse "+name,False)
    except ValueError as e: ok("lanes refuse "+name,"step 0" in str(e),str(e))
# --- the checker
BAD=[("an arrow that ends in the air",lambda d:(lambda a,b:d.arrow([(310,130),(500,130)],"blue",a["id"],b["id"]))(c(d,0,100,"A"),c(d,700,100,"B")),"doesn't touch card"),
 ("zones over each other",lambda d:(d.zrow(0,"blue","Z",[k.K("blue","code","A","x")]),d.zrow(60,"green","Y",[k.K("green","code","B","x")])),"zones overlap"),
 ("a card off the page",lambda d:c(d,1500,100,"A"),"outside the page"),
 ("steps without an arrow",lambda d:(lambda r:d.link(r[1],r[2]))(d.zrow(0,"blue","Z",[k.K("blue","code",t,"x",k=str(n)) for n,t in enumerate("ABC",1)])[0]),"no arrow between steps 1 and 2")]
for (name,_,said),(d,o) in drawings(BAD): ok("the check sees "+name,said in o and "Traceback" not in o,o)
ok("a hint is not a problem","PROBLEMS: 0" in look("hint",BAD[-1][1])[1])
# --- text in any script
TEXT=[("Japanese","注文確認","注文を受け取り、在庫を確認してから、お客様に確認メールを送信します。在庫がない場合は担当者に連絡します。"),("Arabic","تأكيد الطلب","نستلم الطلب ثم نتحقق من المخزون ونرسل رسالة تأكيد إلى العميل"),("Hebrew","אישור הזמנה","מקבלים את ההזמנה ובודקים מלאי"),("a long path","src/components/checkout/PaymentMethodSelectorWithSavedCards.tsx","see apps/web/src/lib/server/orders/createOrderFromBasketAndReserveStock.ts"),("emoji","Ship it 🚀🚀🚀","🚀"*40),("accents","Überprüfung läuft","Größe und Maß: ąęłńóśźż "*3),("a number",1200,42)]
for (name,_,t,b),(d,o) in drawings([(n_,lambda d,t=t,b=b:d.zrow(0,"blue","Z",[k.K("blue","code",t,b)]*1+[k.K("green","db","Next","x"),k.K("grey","doc","Last","x")]),t,b) for n_,t,b in TEXT]):
    texts=[e for e in d.e if e["type"]=="text"];ok("fits: "+name,"PROBLEMS: 0" in o,o)
    ok("title kept whole: "+name,s.flat(str(t)) in {s.title(e) for e in texts},str([s.title(e) for e in texts]))
    if name in ("Arabic","Hebrew"): ok(name+" sits on the right",all(e["textAlign"]=="right" for e in texts if k.rtl(e["text"])))
# --- bars, gates, tables
G=[k.K("yellow","shield",f"Check {n}","x",k=str(n)) for n in (1,2,3)]
ROWS=[("Search query",0,340,"red"),("Wait for bank",340,900,"orange","wait"),("Show page",1240,60,"blue")]
d,o=look("bars",lambda d:d.bars(0,"purple","From click to answer",ROWS));ok("bars","PROBLEMS: 0" in o,o);b=[e for e in d.e if e.get("customData")]
ok("bars are to scale",abs(b[1]["width"]/b[0]["width"]-900/340)<.01 and abs(b[1]["x"]-b[0]["x"]-b[0]["width"])<.01 and b[1]["strokeStyle"]=="dashed" and b[0]["strokeStyle"]=="solid")
d,o=look("long bars",lambda d:d.bars(0,"purple","T",[("Read price rules, all countries and currencies",0,9,"red"),("B",9,3,"blue")]));ok("a long bar name stays inside","PROBLEMS: 0" in o and min(e["x"] for e in d.e if e["type"]=="text")>0,o)
d,o=look("left",lambda d:(d.zrow(0,"blue","Z",[k.K("blue","code","A","x")]),d.text(-18,90,"out",16)));ok("text that sticks out on the left","leaves its zone" in o,o)
d,o=look("long joins",lambda d:d.gates(0,"purple","Checks",G,[None]*3,join=["reserved","paid"]));ok("room for a longer label","PROBLEMS: 0" in o,o)
for name,call in (("a bar name of a whole sentence",lambda d:d.bars(0,"blue","T",[("x"*90,0,1,"red")])),("a bar without a length",lambda d:d.bars(0,"blue","T",[("A",0,"x","red")])),("no bars",lambda d:d.bars(0,"blue","T",[])),("a table row with a missing cell",lambda d:d.table(0,0,[("A",100),("B",100)],[("1",)])),("an unknown colour",lambda d:d.card(0,0,300,k.K("pink","code","A","x"))),("an arrow to an unknown card",lambda d:d.arrow([(0,0),(9,9)],"blue","nobody")),("an empty row",lambda d:d.zrow(0,"blue","Z",[])),("too few fails",lambda d:d.gates(0,"blue","T",[k.K("yellow","shield","A","x")]*2,[None]))):
    try: call(k.D(1));ok("refused with a reason: "+name,False)
    except ValueError as e: ok("refused with a reason: "+name,len(str(e).split())>4,str(e))
d,o=look("gates",lambda d:d.gates(0,"purple","Checks",G,[k.K("red","cross","Out","401"),None,k.K("red","cross","Full","409")],join=["yes",None]));ok("gates join their steps","PROBLEMS: 0" in o and len(arrows(d))==4 and "no arrow" not in o,o)
d,o=look("old gates",lambda d:d.gates(0,"purple","Checks",G,[None]*3));ok("old scripts get no second arrow",not arrows(d))
d,_=look("key",lambda d:d.key(0,judge=True));ok("the judgement key",[e["text"] for e in d.e if e["type"]=="text"][:4]==["Fix now","Plan it","Small, or just a part","Solid"])
# --- a bar needs proof, a broken title is still the title
def save(num,body,proof):
    p=T/f"TST-{num}.py";p.write_text(f'from kit import *\nd=D(1)\nd.head("lock","blue","TST-{num}: Big Shop, probe","Sub")\n{body}\nd.save("TST-{num}.excalidraw")\n',"utf-8");m=T/"m.md";m.write_text(proof,"utf-8");return run("publish.py","TST",num,"Probe","performance",p,m)
bars='y=d.bars(200,"purple","T",[("Search",0,300,"red"),("Bank",300,500,"orange","wait")]);d.zrow(y+40,"blue","Z",[K("blue","code","Aa","x")])';day=" => 5 runs of the search page, middle one (24 Dec 2026)\n"
r,o=save("03",bars,"- Aa => src/b/x.ts:1\n- Bar: Search"+day);ok("each bar needs proof",r!=0 and "no proof for the bar: bank" in o and "bar: search" not in o,o)
r,o=save("03",bars,"- Aa => src/b/x.ts:1\n- Bar: Search"+day+"- Bar: Bank"+day);ok("bars with proof are saved",r==0,o)
r,o=save("03",'d.bars(200,"purple","T",[("App -> API",0,5,"red")])',"- Bar: App -> API"+day);ok("an arrow in a bar's name, and no cards",r==0,o)
r,o=save("04",'d.zrow(0,"blue","Z",[K("blue","code","PaymentMethodSelectorWithSavedCards.tsx","x")]*1+[K("blue","code",t,"x") for t in "ABC"])',"- PaymentMethodSelectorWithSavedCards.tsx => src/b/x.ts:1\n- A => src/b/x.ts:1\n- B => src/b/x.ts:1\n- C => src/b/x.ts:1");ok("proof finds a title that was broken to fit",r==0,o)
done()
