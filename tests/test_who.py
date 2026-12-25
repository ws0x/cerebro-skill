"""Who uses what, in every language facts.py follows, and what it admits it can't see: python -X utf8 tests/test_who.py"""
from saved import *
sys.path.insert(0,str(SK/"scripts"))
FILES={
# Go
"go/go.mod":"module example.com/shop\n\ngo 1.22\n","go/main.go":'package main\n\nimport (\n\t"fmt"\n\tpay "example.com/shop/internal/billing"\n)\n\nfunc main() { fmt.Println(pay.Charge(1)); start() }\n',"go/start.go":"package main\n\nfunc start() {}\n",
"go/internal/billing/charge.go":"package billing\n\n// Refund is elsewhere\nfunc Charge(n int) int { return n }\n","go/internal/billing/refund.go":"package billing\n\nfunc Refund(n int) int { return Charge(-n) }\n","go/internal/billing/charge_test.go":'package billing\n\nimport "testing"\n\nfunc TestCharge(t *testing.T) { Charge(1) }\n',
# C#
"cs/Program.cs":"using Shop.Billing;\nnamespace Shop;\npublic class Program { static void Main() { new Invoice().Send(); } }\n","cs/Billing/Invoice.cs":"namespace Shop.Billing\n{\n    public sealed class Invoice { public void Send() { Clock.Now(); } }\n}\n","cs/Clock.cs":"namespace Shop;\ninternal static class Clock { public static int Now() => 1; }\n","cs/Other.cs":"namespace Elsewhere;\npublic class Invoice2 { /* Invoice */ }\n",
# Rust
"rs/Cargo.toml":'[package]\nname = "my-shop"\n',"rs/src/main.rs":"mod pay;\nuse crate::pay::{card::charge, Money};\nfn main() { charge(); }\n","rs/src/pay/mod.rs":"pub mod card;\npub struct Money;\n","rs/src/pay/card.rs":"use super::Money;\npub fn charge() { crate::log::note(); }\n","rs/src/log.rs":"pub fn note() {}\n",
"rw/pay/Cargo.toml":'[package]\nauthors = ["a", "b"]\nname = "pay-core"\n',"rw/pay/src/lib.rs":"pub mod price;\npub fn go() {}\n","rw/pay/src/price.rs":"pub fn price() {}\n#[cfg(test)]\nmod tests {\n    use super::*;\n    fn t() { super::price(); }\n}\n","rw/cli/Cargo.toml":'[package]\nname = "cli"\n[dependencies]\nname = "no"\n',"rw/cli/src/main.rs":"fn main() { pay_core::price::price(); }\n",
"g2/go.mod":"module g2\n","g2/load.go":"package g2\n\nvar (\n\tLimit = 3\n)\n\nfunc load() {\n\terr = nil\n}\n","g2/save.go":"package g2\n\nfunc save() error { err := x(); return err }\n","g2/use.go":"package g2\n\nfunc use() int { return Limit }\n",
"cs/Tools/Clock2.cs":"namespace Acme.Tools;\npublic class Clock2 {}\n","cs/Full.cs":"namespace Elsewhere;\nclass Full { object x = Acme.Tools.Clock2.Now(); }\n",
"rb/app/models/customer.rb":"class Customer\n  has_many :orders\n  belongs_to :company\nend\n","rb/app/models/company.rb":"class Company\nend\n",
# Dart
"app/pubspec.yaml":"name: shop_app\n","app/lib/main.dart":"import 'package:flutter/material.dart';\nimport 'package:shop_app/cart/cart.dart';\nimport 'gone.dart';\n","app/lib/cart/cart.dart":"import '../price.dart';\npart 'cart.g.dart';\n","app/lib/price.dart":"int price() => 1;\n","app/lib/cart/cart.g.dart":"//\n",
# Ruby
"rb/app/models/order.rb":"class Order < ApplicationRecord\n  after_create { OrderMailer.paid(self) }\nend\n","rb/app/mailers/order_mailer.rb":"class OrderMailer\nend\n","rb/lib/tax.rb":"require_relative 'rates'\nmodule Tax\nend\n","rb/lib/rates.rb":"RATES = {}\n",
# Swift, C
"ios/Cart.swift":"struct Cart { let price: Price }\n","ios/Price.swift":"public struct Price {}\n","c/main.c":'#include <stdio.h>\n#include "util/log.h"\nint main(){}\n',"c/util/log.h":"void log(void);\n",
# JavaScript: the ways a link used to get lost
"web/package.json":'{"name":"web","imports":{"#db/*":"./src/db/*.ts"},"dependencies":{"stripe":"1","left-pad":"1","tailwindcss":"3"}}',"web/tailwind.config.js":"module.exports={plugins:[require('tailwindcss')]}\n","web/src/db/client.ts":"export const db=1\n","web/src/a.ts":"import {db} from '#db/client'\nimport Stripe from 'stripe'\n",
"kit/svelte.config.js":"export default {}\n","kit/src/lib/db.ts":"export const db=1\n","kit/src/routes/page.svelte":"<script>\nimport {db} from '$lib/db'\nimport {page} from '$app/stores'\n</script>\n",
"vite/vite.config.ts":"import path from 'path'\nexport default {resolve:{alias:{'@': path.resolve(__dirname, './src')}}}\n","vite/src/x.ts":"export const x=1\n","vite/src/y.ts":"import {x} from '@/x'\n",
"mono/tsconfig.base.json":'\ufeff{"compilerOptions":{"baseUrl":".","paths":{"@shared/*":["libs/shared/*"]}}}',"mono/apps/one/tsconfig.json":'{"extends":"../../tsconfig.base.json"}',"mono/apps/one/index.ts":"import {s} from '@shared/s'\n","mono/libs/shared/s.ts":"export const s=1\n",
"bom/a.ts":"\ufeffimport {b} from './b'\n","bom/b.ts":"export const b=1\n","odd/package.json":'{"name":["x"],"imports":[],"dependencies":[]}',
"lost/tsconfig.json":'{}',"lost/src/ui/a.ts":"import {b} from '@/nowhere/b'\n","lost/src/db/b.ts":"export const b=1\n",
# Python
"backend/app/main.py":"\ufefffrom app.services.pay import pay\n","backend/app/services/pay.py":"def pay(): pass\n",
"src/build/step.ts":"export const step=1\n","src/run.ts":"import {step} from './build/step'\n","dist/out.js":"var a\n","x.scala":"object X\n",
"tests/run.test.ts":"import '../src/run'\n","README.md":"The billing `charge` and refund.\n","jobs.yml":"run: refund --all\n",
}
for f,t in FILES.items(): w(f,t)
git("add","-A");git("commit","-qm","all")
import facts
p=facts.Project(P);uses=lambda n: sorted(p.graph[n])
for n,want in {"go/main.go":["go/internal/billing/charge.go","go/start.go"],"go/internal/billing/refund.go":["go/internal/billing/charge.go"],"cs/Program.cs":["cs/Billing/Invoice.cs"],"cs/Billing/Invoice.cs":["cs/Clock.cs"],"cs/Other.cs":[],
    "rs/src/main.rs":["rs/src/pay/card.rs","rs/src/pay/mod.rs"],"rs/src/pay/mod.rs":["rs/src/pay/card.rs"],"rs/src/pay/card.rs":["rs/src/log.rs","rs/src/pay/mod.rs"],"app/lib/main.dart":["app/lib/cart/cart.dart"],"app/lib/cart/cart.dart":["app/lib/price.dart"],
    "rb/app/models/order.rb":["rb/app/mailers/order_mailer.rb"],"rb/lib/tax.rb":["rb/lib/rates.rb"],"rw/pay/src/price.rs":[],"rw/pay/src/lib.rs":["rw/pay/src/price.rs"],"rw/cli/src/main.rs":["rw/pay/src/price.rs"],"g2/save.go":[],"g2/use.go":["g2/load.go"],"cs/Full.cs":["cs/Tools/Clock2.cs"],"rb/app/models/customer.rb":["rb/app/models/company.rb","rb/app/models/order.rb"],"ios/Cart.swift":["ios/Price.swift"],"c/main.c":["c/util/log.h"],
    "web/src/a.ts":["web/src/db/client.ts"],"kit/src/routes/page.svelte":["kit/src/lib/db.ts"],"vite/src/y.ts":["vite/src/x.ts"],"mono/apps/one/index.ts":["mono/libs/shared/s.ts"],"bom/a.ts":["bom/b.ts"],"backend/app/main.py":["backend/app/services/pay.py"],"src/run.ts":["src/build/step.ts"]}.items():
    ok("links of "+n,uses(n)==want,str(uses(n)))
ok("a missing file is counted, a package is not",p.lost.get("app/lib/main.dart")==["gone.dart"] and p.lost.get("lost/src/ui/a.ts")==["@/nowhere/b"] and not {"kit/src/routes/page.svelte","web/src/a.ts"}&set(p.lost),str(p.lost));ok("results of a build are left out","dist/out.js" not in p.code)
rows=[(),("--who","go/internal/billing/charge.go"),("--who","src/build/step.ts"),("--who","README.md"),("--who","nope.ts"),("--never","lost/src/ui -> lost/src/db"),("--never","bom -> src"),("go",),("--who","go/internal/billing")]
O={a:o for a,(c,o) in each(rows,lambda n,a: run("facts.py",*a))}
o=O[()];ok("what it can't follow is named","NOT covered: 1 .scala files" in o,o);ok("packages nobody imports","left-pad  (web/package.json)" in o and "stripe  (" not in o and "tailwindcss  (" not in o,o)
o=O[rows[1]];a,_,rest=o.partition("THROUGH THOSE");ok("who: directly","go/main.go" in a and "refund.go" in a and "charge_test.go" not in a,o);ok("who: tests","charge_test.go" in rest.partition("TESTS THAT REACH IT")[2],o);ok("who: the same name elsewhere","README.md" in rest,o);ok("who: says what it can't see","is no proof" in o,o)
o=O[rows[2]];ok("who: tests through others","tests/run.test.ts  (through others)" in o,o)
o=O[rows[3]];ok("who: a file that isn't code","no code file" in o and "Traceback" not in o,o);o=O[rows[4]];ok("who: no such file","STOP: there is no file or folder nope.ts" in o,o)
ok("a rule isn't called clean when imports are missing","CAN'T BE SURE: 1 imports in lost/src/ui were not found, such as @/nowhere/b" in O[rows[5]],O[rows[5]]);ok("a clean rule","CAN'T BE SURE" not in O[rows[6]] and "none found" in O[rows[6]],O[rows[6]])
o=O[rows[8]];ok("who: a folder","(2 files)" in o and "go/main.go" in o and "  go/internal/billing/refund.go" not in o.partition("THROUGH")[0],o)
c,o=run("facts.py","src/lib",cwd=P/"kit");ok("a folder given from where the user is","STOP" not in o and "kit/src/lib" in o,o)
# --- impact: a direct user that nobody names stops the save
def impact(num,proof,cards='K("yellow","code","Price","x"),K("blue","code","Runs","x")'): return pub(num,cards,proof,mode="impact")
BASE="- Price => src/build/step.ts:1\n"
c,o=impact("03",BASE+"- Runs => README.md:1");ok("impact names its thing",c!=0 and "- The change => " in o,o)
T_="- The change => src/build/step.ts:1\n"
c,o=impact("03",T_+BASE+"- Runs => README.md:1");ok("a forgotten user stops the save",c!=0 and "src/run.ts uses it" in o and "Not affected" in o,o)
c,o=impact("03",T_+BASE+"- Runs => README.md:1\n- Not affected: src/run.ts => src/run.ts:1 takes only the type");ok("or is excused",c==0,o)
draft=T/"draft.md";draft.write_text(T_+BASE+"- Runs => src/run.ts:1\n- Not affected: bom/a.ts => bom/a.ts:1\n","utf-8");script("draft",'d.zrow(0,"blue","A",[K("yellow","code","Price","x"),K("blue","code","Runs","x")])')
c,o=run("proof.py",draft);ok("proof.py doesn't ask to remove what the save demands",c==0 and "STILL TO DO" not in o,o)
c,o=impact("04",T_+BASE+"- Runs => src/run.ts:1");ok("or has its card",c==0,o)
c,o=impact("05",T_+BASE+"- Runs => src/");ok("or its folder",c==0,o)
c,o=impact("06","- The change => jobs.yml:1\n"+BASE+"- Runs => src/run.ts:1");ok("a setting has no importers",c==0,o)
done()
