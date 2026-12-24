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
  promises=[dict(text="An order is never lost",check="cut the network after pressing Order, and it is still there",step="Ordering")],
  screens=[dict(name="Order form",**{"for":["F1"]}),dict(name="Order list",**{"for":["F2"]})],records=[dict(name="Order",owner="the shop",kept="1 year",**{"for":["F1","F2"]})],
  outside=[dict(name="Mail service",if_down="the order is saved, the mail goes out later",**{"for":["F1"]})],
  steps=[dict(name="Ordering",features=["F1"],result="a buyer can order"),dict(name="Baking list",features=["F2"],result="the baker knows what to bake")],
  risks=[dict(risk="Buyers keep phoning.",test="ask ten of them this week",step="Ordering")],assumed=["about 40 orders a day"])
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
  ("a person without a wish",lambda p:p["people"][0].pop("wants"),"people 1: 'wants' is empty")]:
    c,o=but(change);ok(name,c!=0 and "NOT SAVED" in o and says in o and "Traceback" not in o,o)
for name,p in [("a list",[1]),("not JSON","{"),("empty",{}),("numbers",dict(PLAN,goal=3,people=[3],success=[3]))]:
    c,o=save(p);ok("refused calmly: "+name,c!=0 and "NOT SAVED" in o and "Traceback" not in o,o)
c,o=but(lambda p:(p.update(risks=[],success=[]),p["features"].pop()));ok("advice, not a refusal",c==0 and "LOOK: no risks" in o and "LOOK: nothing is left for later" in o and "LOOK: nothing says how" in o,o)
# --- drawing it: solid is what the user said, dashed what Cerebro suggests
save(PLAN)
def draw(cards,proof,num="01",mode="blueprint"):
    p=T/f"SHP-{num}.py";p.write_text(f'from kit import *\nd=D(1)\nd.head("lock","blue","SHP-{num}: Corner Shop, plan","Nothing is built yet")\nd.zrow(0,"blue","Z",[{cards}])\nd.save("SHP-{num}.excalidraw")\n',"utf-8")
    m=T/"m.md";m.write_text(proof,"utf-8");return run("publish.py","SHP",num,"Plan",mode,p,m)
c,o=draw('K("blue","code","Order bread","x")',"- Order bread => planned: phones ring all morning");ok("a suggestion must be dashed",c!=0 and "draw it dashed" in o,o)
c,o=draw('K("blue","code","Order bread","Buyer, Baker, Order form, Order list"),K("red","warn","Buyers keep phoning","x"),K("blue","code","See the orders","Mail service, Pay online",gap=True)',"- Order bread => from you: 24 Dec, answer 2\n- Buyers keep phoning => planned: it would make this pointless\n- See the orders => planned: she bakes too much today");ok("said is solid, a risk may be red",c==0 and "plan behind" not in o,o)
c,o=run("blueprint.py");ok("names what no diagram shows","LOOK: no blueprint diagram shows: Ordering, Baking list" in o,o)
def state(): return next(l for l in run("project.py")[1].splitlines() if l.strip().startswith("SHP-01"))
l=state();ok("no code yet",l.endswith("a plan, and no code was added since"),l);w("src/order.ts","1\n");git("init","-q");l=state();ok("the first code","LOOK AGAIN: a plan, and code was added since: src/order.ts" in l,l)
# --- the task list
to=P/"docs/plans/first.md";c,o=run("blueprint.py","tasks",to);ok("only an agreed plan becomes tasks",c!=0 and "hasn't agreed" in o and not to.exists(),o)
dec=T/"d.json";dec.write_text(json.dumps(dict(question="Where do orders live?",status="chosen",choice="One table",because="40 orders a day",checks=["the order is saved before the mail goes out"])),"utf-8");run("decisions.py","save","02",dec)
c,o=but(lambda p:p.update(status="agreed",decision="02"));ok("agreed",c==0 and "decision SHP-02" in o,o)
c,o=run("blueprint.py","tasks",to);t=to.read_text("utf-8") if to.exists() else ""
ok("tasks in order, each with a check",c==0 and "6 tasks in 2 steps" in o and [l[6:9] for l in t.splitlines() if l.startswith("- [ ]")]==[f"R{i}." for i in range(1,7)] and t.count("→ check: ")==6,o+t)
ok("risk first, then the feature, then its promise",t.index("Buyers keep phoning")<t.index("Order bread")<t.index("never lost")<t.index("## Step 2"),t)
ok("holds what an outsider needs",all(x in t for x in ("**Goal:** Fewer phone orders","**Approach:** One table, because 40 orders a day","**Assumed:** about 40","**Not in this version:** Pay online","SHP-01 Plan","**Must be built so that:** the order is saved before the mail")),t)
to.write_text("- [x] R1. done\n","utf-8");c,o=run("blueprint.py","tasks",to);ok("never over finished tasks",c!=0 and "is there already" in o and to.read_text("utf-8")=="- [x] R1. done\n",o)
c,o=run("blueprint.py","nonsense");ok("wrong use",c!=0 and "Use:" in o and "Traceback" not in o,o)
done()
