"""The plan of a project before it has code: python -X utf8 tests/test_blueprint.py"""
import copy
from common import *
env["CEREBRO_BROWSER"]="none";run("setup.py","folder",D)
c,o=run("project.py","new","SHP","Corner Shop");ok("a folder without Git or code is enough",c==0 and "SHP (Corner Shop)" in o,o)
c,o=run("blueprint.py");ok("nothing saved",c==0 and "No blueprint saved" in o,o)
def save(p):
    f=T/"plan.json";f.write_text(json.dumps(p) if not isinstance(p,str) else p,"utf-8");return run("blueprint.py","save",f)
PLAN=dict(status="open",goal="Fewer phone orders",success=["half the orders come in online by March"],
  people=[dict(name="Buyer",wants="bread kept aside"),dict(name="Baker",wants="to know what to bake")],
  features=[dict(id="F1",who="Buyer",does="Order bread",when="first",check="an order appears in the list"),dict(id="F2",who="Baker",does="See the orders",when="first",check="two orders show the right total"),dict(id="F3",who="Buyer",does="Pay online",when="later",why="they pay at the counter today")],
  promises=[dict(text="An order is never lost",check="cut the network after pressing Order, and it is still there",step="Ordering",**{"for":["F1"]})],
  screens=[dict(name="Order form",**{"for":["F1"]}),dict(name="Order list",**{"for":["F2"]})],records=[dict(name="Order",owner="the shop",kept="1 year",**{"for":["F1","F2"]})],
  outside=[dict(name="Mail service",if_down="the order is saved, the mail goes out later",**{"for":["F1"]})],
  steps=[dict(name="Ordering",features=["F1"],result="a buyer can order"),dict(name="Baking list",features=["F2"],result="the baker knows what to bake")],
  risks=[dict(risk="Buyers keep phoning.",test="ask ten of them this week",step="Ordering")],assumed=["about 40 orders a day"],answers={"Who uses it?":"My customers, and me","What first?":"Order bread and see the orders"},fixed=["open before Easter"])
for r in PLAN["screens"]: r["shows"]="the bread, and one button"
PLAN["records"][0].update(holds="name and bread",seen_by="the shop")
def but(change):
    p=copy.deepcopy(PLAN);change(p);return save(p)
c,o=save(PLAN);ok("a good plan",c==0 and "Step 1: Ordering" in o and "Later: F3 Buyer: Pay online, because" in o and "Diagrams: none yet" in o and "LOOK" not in o,o)
c,o=run("project.py");ok("project.py names it","Blueprint: open since" in o and "Fewer phone orders" in o,o)
for name,change,says in [
  ("a feature nobody builds",lambda p:p["steps"].pop(),"F2 (See the orders): belongs to no step"),
  ("a feature built twice",lambda p:p["steps"][1]["features"].append("F1"),"belongs to 2 steps"),
  ("a later feature in a step",lambda p:p["steps"][1]["features"].append("F3"),"builds F3, which is not in the first version"),
  ("a check that says nothing",lambda p:p["features"][0].update(check="works"),"needs a check that can fail"),
  ("left out without a reason",lambda p:p["features"][2].pop("why"),"say why it is later"),
  ("an unknown person",lambda p:p["features"][0].update(who="Boss"),"'Boss' is not one of the people"),
  ("a screen for nothing",lambda p:p["screens"].append(dict(name="Pay",**{"for":["F3"]})),"serves nothing in the first version"),
  ("an id that is not there",lambda p:p["records"][0].update({"for":["F1","F9"]}),"names F9, which is not a feature"),
  ("a promise no step proves",lambda p:p["promises"][0].update(step="Someday"),"points to 'Someday', which is not a step"),
  ("one name for two screens",lambda p:p["screens"][1].update(name="order  Form"),"'order form' is there twice"),
  ("a decision nobody saved",lambda p:p.update(decision="09"),"no saved decision 09"),
  ("agreed with open questions",lambda p:p.update(status="agreed",waiting=["who delivers?"]),"can't be agreed while"),
  ("agreed without a way to do it",lambda p:(p.update(status="agreed"),p["screens"].pop()),"no screen or outside service lets anyone do it"),
  ("a private address",lambda p:p.update(goal="Ask a@b.com"),"email"),
  ("a misspelt key",lambda p:p.update(risk=[]),"unknown: risk"),
  ("a wrong type",lambda p:p.update(steps="Ordering"),"'steps' must be a list of objects"),
  ("ids that are not a list",lambda p:p["steps"][0].update(features="F1"),"must list feature ids"),
  ("words that can't fail",lambda p:p["features"][0].update(check="It works well"),"needs a check that can fail"),
  ("a promise nobody can test",lambda p:p["promises"][0].update(check="yes"),"needs a check that can fail"),
  ("a promise proved too early",lambda p:p["promises"][0].update({"for":["F2"]}),"but F2 is built later"),
  ("a promise about a later feature",lambda p:p["promises"][0].update({"for":["F3"]}),"not a feature of the first version"),
  ("a step that is a layer",lambda p:(p["steps"][1].update(name="Backend and database")),"is a layer"),
  ("a step that ends in nothing",lambda p:p["steps"][1].update(result="done"),"needs a result"),
  ("everyone as a user",lambda p:p["people"].append(dict(name="Everyone",wants="bread")),"not a user you can ask"),
  ("a risk of every project",lambda p:p["risks"][0].update(risk="Delays"),"true for every project"),
  ("a risk nobody tests",lambda p:p["risks"][0].update(test="wait"),"needs a test"),
  ("nine features at first",lambda p:[(p["features"].append(dict(id=f"F{i}",who="Buyer",does=f"Order cake {i}",when="first",check="the cake is in the list")),p["steps"][1]["features"].append(f"F{i}")) for i in range(10,17)],"8 is the most"),
  ("helps a stranger",lambda p:p["features"][0].update(helps=["Boss"]),"helps 'Boss'"),
  ("a trial without a check",lambda p:p["steps"].append(dict(name="Try with 5 buyers",features=[],result="we know if they use it")),"give it a 'check'"),
  ("a word instead of yes or no",lambda p:p["features"][0].update(by_hand="yes"),"true or false"),
  ("agreed without a word from the user",lambda p:(p.update(status="agreed"),p.pop("answers")),"without the user's word"),
  ("a person without a wish",lambda p:p["people"][0].pop("wants"),"people 1: 'wants' is empty")]:
    c,o=but(change);ok(name,c!=0 and "NOT SAVED" in o and says in o and "Traceback" not in o,o)
for name,p in [("a list",[1]),("not JSON","{"),("empty",{}),("numbers",dict(PLAN,goal=3,people=[3],success=[3]))]:
    c,o=save(p);ok("refused calmly: "+name,c!=0 and "NOT SAVED" in o and "Traceback" not in o,o)
c,o=but(lambda p:(p["promises"][0].pop("for"),p["features"].extend(dict(id=f"F{i}",who="Buyer",does=f"Pay {i} in cash",when="first",check="the money is in the drawer",by_hand=True) for i in range(10,18)),p["steps"][1]["features"].extend(f"F{i}" for i in range(10,18))));ok("hand work doesn't count as building, and a loose promise is named",c==0 and "don't name their features in 'for'" in o and "An order is never lost" in o,o)
c,o=but(lambda p:p.pop("promises"));ok("no promises","LOOK: no promises" in o,o)
c,o=but(lambda p:(p.update(risks=[],success=[]),p["features"].pop()));ok("advice, not a refusal",c==0 and "LOOK: no risks" in o and "LOOK: nothing is left for later" in o and "LOOK: nothing says how" in o,o)
c,o=but(lambda p:(p.update(status="agreed"),p["features"].append(dict(id="F4",who="Buyer",does="Pay in cash",when="first",check="the money is in the drawer",by_hand=True)),p["steps"][0]["features"].append("F4"),p["steps"].append(dict(name="Try with 5 buyers",features=[],result="we know if they use it",check="five buyers order twice without help"))));ok("work by hand, a trial and fixed facts are fine",c==0 and "Fixed: open before Easter" in o and "Step 3: Try with 5 buyers" in o,o)
c,o=but(lambda p:(p["people"].append(dict(name="Buyer without a phone",wants="bread too")),p["features"][0].pop("check") and p["features"][0].update(check="Mr Smith sees the order"),p["screens"].pop(),p["records"][0].pop("holds")));ok("says who and what is forgotten",c==0 and all(x in o for x in ("nothing for: Buyer without a phone","no screen or outside service lets anyone do F2","may see them: Order","Mr Smith")),o)
c,o=but(lambda p:(p["people"].append(dict(name="Buyer without a phone",wants="bread too")),p["features"][1].update(helps=["Buyer without a phone"])));ok("helped by someone else counts",c==0 and "nothing for" not in o,o)
# --- drawing it: solid is what the user said, dashed what Cerebro suggests
save(PLAN)
def draw(cards,proof,num="01",mode="blueprint",arrow=None):
    p=T/f"SHP-{num}.py";p.write_text(f'from kit import *\nd=D(1)\nd.head("lock","blue","SHP-{num}: Corner Shop, plan","Nothing is built yet")\nd.zrow(0,"blue","Z",[{cards}],{arrow!r})\nd.save("SHP-{num}.excalidraw")\n',"utf-8")
    m=T/"m.md";m.write_text(proof,"utf-8");return run("publish.py","SHP",num,"Plan",mode,p,m)
c,o=draw('K("blue","code","Order bread","x")',"- Order bread => planned: phones ring all morning");ok("a suggestion must be dashed",c!=0 and "draw it dashed" in o,o)
c,o=draw('K("blue","code","Order bread","Buyer, Baker, Order form, Order list. An order is never lost",k="F1"),K("red","warn","Buyers keep phoning","x"),K("blue","code","See the orders","Mail service, Pay online",gap=True)',"- Order bread => from you: 24 Dec, answer 2\n- Buyers keep phoning => planned: it would make this pointless\n- See the orders => planned: she bakes too much today");ok("said is solid, a risk may be red",c==0 and "LOOK" not in o,o)
c,o=run("blueprint.py");ok("names what no diagram shows, and nothing is old","LOOK: no blueprint diagram shows: Ordering, Baking list" in o and "changed after" not in o and "calls" not in o,o)
S="- Order bread => from you: 24 Dec{}\n- Weekly report => from you: 24 Dec, answer 1\n- Order bread -> Weekly report => from you: 24 Dec, answer 1";TWO='K("blue","code","Order bread","x"),K("blue","code","Weekly report","x"{},k="F1, F2, F3, F2")'
c,o=draw(TWO.format(""),S.format(""),"02",arrow="blue");ok("said, but in no answer",c!=0 and "'order bread' says it came from the user" in o and "answers 1 to 2" in o,o)
c,o=draw(TWO.format(""),S.format(", answer 7"),"02",arrow="blue");ok("an answer that isn't there",c!=0 and "says it came from the user" in o,o)
c,o=draw(TWO.format(""),S.format(", agreed"),"02",arrow="blue");ok("nothing is agreed yet",c!=0 and "nothing is agreed yet" in o,o)
c,o=draw(TWO.format(""),S.format(", answer 2").rsplit("\n",1)[0],"02",arrow="blue");ok("an arrow to a card with a long tag needs proof",c!=0 and "no proof for the arrow 'order bread -> weekly report'" in o,o)
c,o=draw(TWO.format(",gap=True"),S.format(", answer 2").replace("report => from you: 24 Dec, answer 1\n","report => planned: she asks each week\n"),"02",arrow="blue");ok("a dashed card with a long tag is dashed",c==0 and "1 arrows" in o,o)
m=T/"m.md";m.write_text("- Order bread => from you: 24 Dec, answer 2\n- Baker => from you: 24 Dec, answer 9","utf-8");c,o=run("proof.py",m);ok("the answer stands beside the card","answer 2: What first? Order bread and see the orders" in o and "there is no answer 9" in o,o)
c,o=run("blueprint.py");ok("a tagged card with another name","SHP-02 calls F1, F2, F3, F2 'Weekly report', and the plan says 'Order bread'" in o,o)
for f in D.glob("SHP-02*"): f.unlink()
(D/"_Cerebro/SHP proof/SHP-02.md").unlink()
# --- the plan changes, the picture doesn't
c,o=but(lambda p:p["promises"][0].update(check="pull the plug after pressing Order, and it is still there"));ok("saved before the plan changed","changed after these were saved: SHP-01" in o,o)
c,o=but(lambda p:p["features"][0].update(does="Order a cake"));ok("an old name","SHP-01 calls F1 'Order bread', and the plan says 'Order a cake'" in o,o)
c,o=but(lambda p:(p["features"][0].update(id="F8"),p["promises"][0].update({"for":["F8"]}),[r["for"].__setitem__(r["for"].index("F1"),"F8") for k in ("screens","records","outside") for r in p[k] if "F1" in r["for"]],p["steps"][0].update(features=["F8"])));ok("a dropped feature","SHP-01 still shows 'Order bread' (F1), which is not in the plan" in o,o)
c,o=save(json.dumps(PLAN).replace("Baker","Shopkeeper").replace("baker","shopkeeper"));ok("an old word on a card without a tag","SHP-01 still says: baker." in o,o)
f=D/"_Cerebro/SHP blueprint.json";c,o=save(f.read_text("utf-8"));ok("a saved plan can be saved again, and still knows the old word",c==0 and "SHP-01 still says: baker." in o,o)
c,o=save(json.dumps(PLAN).replace('"F1"','"1"'));ok("a bare number as id",c!=0 and "such as F1" in o and "Traceback" not in o,o)
c,o=save(PLAN);ok("the same plan again is not old","changed after" not in o,o)
def state(): return next(l for l in run("project.py")[1].splitlines() if l.strip().startswith("SHP-01"))
l=state();ok("no code yet",l.endswith("a plan, and no code was added since"),l);w("src/order.ts","1\n");git("init","-q");l=state();ok("the first code","LOOK AGAIN: a plan, and code was added since: src/order.ts" in l,l)
# --- the task list
to=P/"docs/plans/first.md";c,o=run("blueprint.py","tasks",to);ok("only an agreed plan becomes tasks",c!=0 and "hasn't agreed" in o and not to.exists(),o)
dec=T/"d.json";dec.write_text(json.dumps(dict(question="Where do orders live?",status="chosen",choice="One table",because="40 orders a day",checks=["the order is saved before the mail goes out"])),"utf-8");run("decisions.py","save","02",dec)
def agree(p): p.update(status="agreed",decision="02",risks=p["risks"]+[dict(risk="Nobody comes back.",test="ten orders, count who returns",step="Ordering",when="after")])
o_=json.loads(dec.read_text("utf-8"));dec.write_text(json.dumps(o_|{"status":"open"}),"utf-8");run("decisions.py","save","02",dec);c,o=but(agree);ok("agreed, but the way to build it is open",c!=0 and "while decision 02 is open" in o,o)
dec.write_text(json.dumps(o_|{"choice":"One table for the customer"}),"utf-8");run("decisions.py","save","02",dec);c,o=but(lambda p:(agree(p),p["people"][0].update(name="Customer"),[f.update(who="Customer") for f in p["features"] if f["who"]=="Buyer"]));c,o=but(agree);ok("an old name in the decision","decision 02 still says: customer" in o,o)
dec.write_text(json.dumps(o_),"utf-8");run("decisions.py","save","02",dec)
c,o=but(agree);ok("agreed",c==0 and "decision SHP-02" in o,o)
c,o=run("blueprint.py","tasks",to);ok("no tasks from old pictures",c!=0 and "NOT WRITTEN" in o and "SHP-01" in o and not to.exists(),o)
c,o=draw('K("blue","code","One table","x")',"- One table => from you: 24 Dec, answer 8","02","design");ok("the architecture picture names its answer too",c!=0 and "'one table' says it came from the user" in o,o)
c,o=draw('K("blue","code","Order bread","x",k="F1")',"- Order bread => from you: 24 Dec, agreed");ok("agreed is enough now",c==0,o)
c,o=run("blueprint.py","tasks",to);ok("no tasks while a feature is in no picture",c!=0 and "no diagram shows 'See the orders'" in o,o)
nf=D/"_Cerebro/SHP.json";draw('K("blue","code","Order bread","x",k="F1"),K("blue","code","See the orders","x",k="F2")',"- Order bread => from you: 24 Dec, agreed\n- See the orders => from you: 24 Dec, agreed")
new=nf.read_text("utf-8");note=json.loads(new);note["diagrams"]["01"].pop("blueprint");nf.write_text(json.dumps(note),"utf-8");c,o=run("blueprint.py","tasks",to);ok("a picture without a mark counts as old",c!=0 and "changed after these were saved: SHP-01" in o,o);nf.write_text(new,"utf-8")
c,o=run("blueprint.py","tasks",to);t=to.read_text("utf-8") if to.exists() else ""
ok("tasks in order, each with a check",c==0 and "7 tasks in 2 steps" in o and [l[6:9] for l in t.splitlines() if l.startswith("- [ ]")]==[f"R{i}." for i in range(1,8)] and t.count("→ check: ")==7,o+t)
at=[t.rfind(x) for x in ("Buyers keep phoning","Buyer: Order bread (F1)","Always true: An order is never lost","Nobody comes back","## Step 2")];ok("risk first, then the feature, its promise, and the risk that needs them",at==sorted(at) and at[0]>0,t)
ok("holds what an outsider needs",all(x in t for x in ("**Goal:** Fewer phone orders","**Approach:** One table, because 40 orders a day","**Assumed:** about 40","**Not in this version:** Pay online","SHP-01 Plan","**Fixed:** open before Easter","**Person:** Buyer, wants bread kept aside","**Screen:** Order form (F1): the bread, and one button","**Record:** Order (F1, F2): name and bread. Belongs to the shop. Kept 1 year. Seen by the shop","**Outside service:** Mail service (F1)","**Must be built so that:** the order is saved before the mail")),t)
to.write_text("- [x] R1. done\n","utf-8");c,o=run("blueprint.py","tasks",to);ok("never over finished tasks",c!=0 and "is there already" in o and to.read_text("utf-8")=="- [x] R1. done\n",o)
c,o=run("project.py","rename","Corner Bakery");ok("rename says which pictures still show the old name",c==0 and "still says 'Corner Shop': SHP-01" in o,o)
for more,want in (("",0),(",dash=True",2)):
    f=T/"L.py";f.write_text('from kit import *\nd=D(1)\nd.lanes(0,[("A","blue","person"),("B","blue","person")],[dict(l=0,c=0,card=K("blue","code","One","x"),to=[1]),dict(l=0,c=1,card=K("blue","code","Two","x",True),to=[2]),dict(l=1,c=1,card=K("blue","code","Three","x"),to=[3]),dict(l=1,c=2,card=K("blue","code","Four","x"))],4'+more+')\nd.save("L.excalidraw")\n',"utf-8");run("draw.py",f)
    e=[x for x in json.loads((T/"L.excalidraw").read_text("utf-8"))["elements"] if x["type"]=="arrow"];ok("lanes draw dashed arrows only when asked",len(e)==3 and sum(x["strokeStyle"]=="dashed" for x in e)==want,str(e)[:300])
c,o=run("blueprint.py","nonsense");ok("wrong use",c!=0 and "Use:" in o and "Traceback" not in o,o)
done()
