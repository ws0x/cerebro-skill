"""Projects the Cerebro app archived keep their codes and numbers: python -X utf8 tests/test_archived.py"""
from common import *
git("init","-q");run("setup.py","folder",D)
def put(code,files,at="20261230-120000"):
    folder=D/"_Archive"/"Projects"/f"{code}-{at}";folder.mkdir(parents=True)
    for name,text in files.items(): (folder/name).write_text(text,"utf-8")
    return folder
put("ABC",{"ABC-01 - Old Shop - Map.excalidraw":"{}","ABC.json":'{"name": "Old Shop", "folder": "", "diagrams": {"01": {}}}'})
(D/"_Archive"/"Projects"/"notes.txt").write_text("x")
c,o=run("project.py");ok("an archived code is listed as taken",c==0 and "Taken: ABC\n" in o,o)
for extra in ((),("--adopt",)):
    c,o=run("project.py","new","ABC","New Shop",*extra);ok(f"a new project can't take it {extra}",c!=0 and "archived project" in o and not (D/"_Cerebro"/"ABC.json").exists(),o)
c,o=run("project.py","new","ABD","New Shop");ok("another code is free",c==0 and "Next:     ABD-01" in o,o)
# A project that got the code before this was checked: the archived numbers are still not given out again
def next_is(number,name):
    c,o=run("project.py");ok(name,c==0 and f"Next:     ABD-{number}" in o,o)
old=put("ABD",{"ABD-03 - Gone - Pay.excalidraw":"{}"});next_is("04","an archived drawing keeps its number")
(old/"ABD.json").write_text('{"diagrams": {"05": {}}}',"utf-8");next_is("06","so does a number in archived notes")
(old/"ABD decisions.json").write_text('{"06": {"question": "Q", "status": "open"}}',"utf-8");next_is("07","and an archived decision")
put("ABD",{"ABD-08 - Gone - Data.excalidraw":"{}"},"20261231-090000");next_is("09","every time it was archived counts")
done()
