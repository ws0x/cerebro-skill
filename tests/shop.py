"""A small shop with a plan, for the tests of the blueprint."""
import copy
from common import *
env["CEREBRO_BROWSER"]="none";run("setup.py","folder",D);new=run("project.py","new","SHP","Corner Shop")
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
for r in PLAN["screens"]: r.update(shows="the bread, and one button",seen_by="whoever has the link")
PLAN["records"][0].update(holds="name and bread",seen_by="the shop",made_by="F1",changed_by="the buyer phones, and the baker crosses it out")
for r in PLAN["screens"]: r["says"]="No orders yet"
PLAN.update(instead=[dict(name="The phone",why_not="it rings all morning")],care="the baker's sister, 5 euro a month",live_from="Baking list")
def but(change):
    p=copy.deepcopy(PLAN);change(p);return save(p)
