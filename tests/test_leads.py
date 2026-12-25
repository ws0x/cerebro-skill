"""Ways in, commands, jobs, tables, settings and addresses, and what start and product check with them: python -X utf8 tests/test_leads.py"""
from saved import *
CASES={ # file: (text, [(kind, what, line)])
"server/api.js":("const app=express()\napp.get('/orders/:id', auth, show)\n// app.post('/old', x)\nrouter.post(\"/pay\", pay)\nmap.get('key')\n",[("in","get /orders/:id",2),("in","post /pay",4)]),
"py/api.py":("@app.route('/hello')\ndef a(): pass\n@router.post(\"/items/{id}\")\nasync def b(): pass\n",[("in","route /hello",1),("in","post /items/{id}",3)]),
"py/urls.py":("urlpatterns=[\n  path('accounts/', x),\n  re_path(r'^old/$', y),\n]\n",[("in","path accounts/",2),("in","re_path ^old/$",3)]),
"py/cli.py":("sub.add_parser('sync')\n@cli.command('clean')\ndef c(): pass\n",[("in","add_parser sync",1),("in","clean",2)]),
"routes/web.php":("<?php\nRoute::get('/invoices', [X::class,'i']);\nRoute::resource('users', U::class);\n",[("in","get /invoices",2),("in","resource users",3)]),
"rb/config/routes.rb":("Rails.application.routes.draw do\n  resources :orders\n  get '/health', to: 'h#x'\nend\n",[("in","resources orders",2),("in","get /health",3)]),
"java/C.java":('@RestController\nclass C {\n  @GetMapping("/v1/cart")\n  Cart c(){}\n  @Scheduled(cron = "0 0 * * * *")\n  void j(){}\n}\n',[("in","get /v1/cart",3)]),
"cs/P.cs":('app.MapPost("/charge", c);\n  [HttpGet("{id}")]\n',[("in","post /charge",1),("in","httpget {id}",2)]),
"go/m.go":('package main\nfunc r(){ http.HandleFunc("/ping", p); r.GET("/v2/x", y) }\n',[("in","handlefunc /ping",2),("in","get /v2/x",2)]),
"web/app/(shop)/cart/[id]/page.tsx":("export default 1\n",[("in","page /cart/[id]",1)]),"web/app/api/hook/route.ts":("const u='https://api.stripe.com/v1'\nprocess.env.STRIPE_KEY\n",[("in","route /api/hook",1),("out","api.stripe.com",1),("settings","STRIPE_KEY",2)]),
"site/src/routes/blog/[slug]/+page.svelte":("<p/>\n",[("in","page /blog/[slug]",1)]),"site/pages/about.vue":("<p/>\n",[("in","page /about",1)]),
"db/1.sql":("create table if not exists public.orders (id int);\n-- create table old\nCREATE TABLE \"line_items\" (id int);\nselect cron.schedule('nightly','0 3 * * *','x');\n",[("tables","public.orders",1),("tables","line_items",3),("jobs","cron.schedule nightly",4)]),
"db/s.prisma":("model User {\n  id Int\n}\n",[("tables","User",1)]),"py/models.py":("class Bill(models.Model):\n    pass\nclass Helper(object):\n    pass\n",[("tables","Bill",1)]),"m/c.ts":("db.from('people').select()\nArray.from('x')\nx.every(y)\n",[("tables","people",1)]),
".github/workflows/n.yml":("on:\n  schedule:\n    - cron: '0 3 * * *'\n",[("jobs","cron 0 3 * * *",3)]),"vercel.json":('{"crons":[{"path":"/api/x","schedule":"0 5 * * *"}]}',[("jobs","schedule 0 5 * * *",1)]),
"package.json":('{\n "scripts": {\n  "dev": "next",\n  "db:seed": "x"\n }\n}',[("run","npm run dev",3),("run","npm run db:seed",4)]),"Makefile":("VAR := 1\nbuild: x\n\tgo build\n",[("run","make build",2)]),"pyproject.toml":('[project]\nname="x"\n[project.scripts]\nvidex = "a:b"\n[tool.x]\ny = 1\n',[("run","videx",4)]),
"app/Kernel.php":("<?php\n$schedule->command('sync --token=SECRETTOK')->daily();\n$schedule->exec('curl -u bob:SECRETPW https://a.b')->daily();\n",[("jobs","command sync",2),("jobs","exec curl",3),("out","a.b",3)]),
"py/cr.py":("cron_expression = 'SECRETTOK abc'\ncron_expression = '0 3 * * 1'\n",[("jobs","cron_expression",1),("jobs","cron_expression 0 3 * * 1",2)]),
"py/h.py":("u='https://user.name:p/w@files.shop.io/x'\nv='https://unpkg.com/react@18.2.0/x.js'\n@app.get('/hook/sk_live_aB3dE5fG7haB3d')\n",[("out","files.shop.io",1),("out","unpkg.com",2),("in","get (holds a key, not shown)",3)]),
"justfile":("set shell := [\"sh\"]\nserve port='8000':\n  x\nalias s := serve\n",[("run","just serve",2),("run","just s",4)]),"Taskfile.yml":("version: 3\ntasks:\n  lint:\n    cmds: [x]\n  ship-it:\n    cmds: [y]\n",[("run","task lint",3),("run","task ship-it",5)]),"more.mk":("one two: x\n\ty\n.PHONY: one\n",[("run","make one",1),("run","make two",1)]),
"php/composer.json":('{"scripts":{\n"lint-all":"x"\n}}',[("run","composer lint-all",2)]),"tool/package.json":('{"devDependencies":{"vitest":"1","prisma":"1"}}',[]),
"py/s.py":("import os\nos.environ['API_TOKEN']\nos.getenv(\"PORT\", 1)\nurl='postgres://admin:"+"not-a-key"+"@db.internal.net/x'\n",[("settings","API_TOKEN",2),("settings","PORT",3),("out","db.internal.net",4)]),
}
for f,(t,_) in CASES.items(): w(f,t)
w(".env.local","CANARY_KEY=canary\nURL=https://canary.example.io\n");w("tests/a.test.js","app.get('/only-in-a-test', x)\n");git("add","-A","-f");git("commit","-qm","x")
sys.path.insert(0,str(SK/"scripts"));import facts,leads
got=leads.collect(facts.Project(P,links=False));flat_={(k_,what,f,at) for k_,rows in got.items() for what,f,at in rows}
for f,(_,want) in CASES.items():
    mine={x for x in flat_ if x[2]==f};ok("leads in "+f,mine>={(k_,what,f,at) for k_,what,at in want},str(sorted(mine)))
    ok("nothing more in "+f,f.endswith((".java",)) or len(mine)==len(want),str(sorted(mine)))
c,o=run("leads.py");ok("the list",c==0 and "WAYS IN" in o and "npm run dev   package.json:3" in o,o);ok("key files stay shut, and logins out of addresses","anary" not in o and "hunter2" not in o and "SECRET" not in o and "aB3dE5" not in o and "only-in-a-test" not in o,o)
c,o=run("leads.py","py");ok("one folder","path accounts/" in o and "stripe" not in o,o);c,o=run("leads.py","nope");ok("no such folder",c!=0 and "STOP" in o and "Traceback" not in o,o)
# --- start: commands on the picture exist
def st(num,body,mode="start"): return pub(num,f'K("blue","play","Run it",{body!r})',"- Run it => package.json:3",mode=mode)
c,o=st("03","npm run dev, then npm run migrate");ok("a command nobody defined",c!=0 and "says 'npm run migrate', and no file of this project defines migrate" in o and "defines dev" not in o,o)
c,o=st("03","Run pnpm install, then pnpm dev and make build. Make sure it works.");ok("commands that exist, and plain words",c==0,o)
for n_,(t,good) in enumerate([("Then you make changes to the price",1),("just read it",1),("Checks that make sense",1),("npm or yarn before you start",1),("pnpm prisma migrate dev",1),("yarn vitest",1),("yarn workspace web build:css",1),("composer run lint-all",1),("composer global require x",1),("bun run server/api.js",1),("bun run server/gone.js",0),("just serve",1),("just gone",0),("make two",1),("make gone",0),("1. make gone",0),("2) make build",1),("make build && make gone",0),("npm run dev.",1),("npm run gone.",0),("task ship-it",1),("composer run gone",0),("npm run db:seed -- --all",1)]):
    c,o=st("03",t);ok("start: "+t,(c==0)==bool(good),o)
c,o=st("03","yarn nosuchtool");ok("a tool it doesn't know is only a question",c==0 and "LOOK" in o and "nosuchtool" in o,o)
c,o=st("04","npm run whatever",mode="operations");ok("other modes are free",c==0,o)
# --- product: ways in that nobody mentions
c,o=pub("05",'K("blue","cart","Pay for an order","x"),K("blue","doc","Read the blog","x")',"- Pay for an order => server/api.js:4\n- Read the blog => site/src/routes/",mode="product");ok("ways in left out are named",c==0 and "ways in that no proof line names" in o and "page /cart/[id] (web/app/(shop)/cart/[id]/page.tsx:1)" in o and "post /pay" not in o and "get /orders/:id (server/api.js:2)" in o and "/blog" not in o,o)
done()
