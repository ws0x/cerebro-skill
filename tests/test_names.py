"""PHP, Kotlin and Java facts, and rules about who may use whom: python -X utf8 tests/test_names.py"""
from common import *
git("init","-q")
w("app/Http/Cart.php","<?php\nnamespace App\\Http;\nuse App\\Models\\{Order, User as Person};\nuse App\\Support\\Money;\n// use App\\Ghost\\Never;\n# don't\nabstract class Cart extends Base { use Helps; function a(){ return new Order('use App\\Ghost\\Never;'); } }\n")
w("app/Http/Base.php","<?php\nnamespace App\\Http;\nclass Base {}\n");w("app/Http/Helps.php","<?php\nnamespace App\\Http;\ntrait Helps {}\n")
w("app/Models/Order.php","<?php\nnamespace App\\Models;\nclass Order { function m(): \\App\\Support\\Money {} }\n");w("app/Models/User.php","<?php\nnamespace App\\Models;\nfinal class User {}\n")
w("app/Support/Money.php","<?php\nnamespace App\\Support;\nfinal readonly class Money {}\n");w("app/Ghost/Never.php","<?php\nnamespace App\\Ghost;\nclass Never {}\n")
w("theme/functions.php","<html>it's</html><?php\nrequire_once get_template_directory() . '/inc/mail.php';\nrequire __DIR__ . '/vendor/autoload.php';\nsend_mail('x');\n");w("theme/inc/mail.php","<?php\nfunction send_mail($a) {}\n");w("theme/index.php","<?php get_template_part('parts/header'); ?>\n<p>don't</p>\n<?= send_mail(1) ?>\n");w("theme/parts/header.php","<p>hi</p>\n")
J="android/app/src/main/java/com/firm/shop/"
w(J+"ui/cart/CartScreen.kt",'package com.firm.shop.ui.cart\n\nimport com.firm.shop.data.CartRepo\nimport com.firm.shop.domain.*\nimport com.firm.shop.util.asMoney\nimport androidx.compose.runtime.Composable\n\n@Composable\nfun CartScreen(repo: CartRepo, p: Price) { val s = "Ghost" /* Ghost() */\n Row1(); p.x.asMoney() }\n')
w(J+"ui/cart/Row1.kt","package com.firm.shop.ui.cart\n\n@Composable\ninternal fun Row1() {}\n");w(J+"data/CartRepo.kt","package com.firm.shop.data\nimport com.firm.shop.data.CartRepo.Companion.KEY\nimport com.firm.shop.ui.cart.CartScreen\nclass CartRepo { companion object { const val KEY = 1 } }\n")
w(J+"domain/Price.kt","package com.firm.shop.domain\n\ndata class Price(val x: Int)\n");w(J+"domain/Ghost.kt","package com.firm.shop.domain\nobject Ghost\n");w(J+"util/Ext.kt","package com.firm.shop.util\n\nfun <T> List<T>.nope() = 1\nfun Int.asMoney(): String = \"\"\n")
w(J+"data/Old.java","package com.firm.shop.data;\nimport static com.firm.shop.domain.Price.x;\npublic final class Old { CartRepo r; }\n")
w("android/app/src/test/java/com/firm/shop/CartTest.kt","package com.firm.shop\nclass CartTest\n");w("android/app/src/androidTest/java/com/firm/shop/UiCheck.kt","package com.firm.shop\nclass UiCheck\n")
git("add","-A");git("commit","-qm","1");c,o=run("facts.py");L=o.split("LINKS")[1].split("PARTS THAT")[0]
Q="android/app/.../"
for name,line in [("php use, group and alias","app/Http -> app/Models: 2"),("php use","app/Http -> app/Support: 1"),("php full name","app/Models -> app/Support: 1"),("php require and function call","theme -> theme/inc: 2"),("wordpress template part","theme -> theme/parts: 1"),("kotlin import",f"{Q}ui/cart -> {Q}data: 1"),("kotlin star import, not from a string or comment",f"{Q}ui/cart -> {Q}domain: 1"),("kotlin extension",f"{Q}ui/cart -> {Q}util: 1"),("java static import",f"{Q}data -> {Q}domain: 1")]: ok(name,line in L,o)
ok("php comment and string are no use","app/Ghost" not in L,L);ok("kotlin and java tests left out","2 test files" in o,o);ok("all three are covered","NOT covered" not in o,o)
ok("folders in a circle",f"{Q}data -> {Q}ui/cart -> {Q}data" in o,o)
R=lambda r: run("facts.py","--never",r)
c,o=R("app/Http -> app/Models");ok("broken rule names the files",c==0 and "app/Http/Cart.php -> app/Models/Order.php" in o.split("PARTS (")[0],o)
c,o=R("android/app/.../data -> android/app/.../ui");ok("rule with short names","CartRepo.kt -> android/app/.../ui/cart/CartScreen.kt" in o,o)
c,o=R("app/Models -> app/Http");ok("kept rule",c==0 and "Broken by\n  none found" in o,o)
c,o=R("app/Nope -> app/Http");ok("a folder that is not there",c!=0 and "STOP: write a rule" in o,o)
c,o=run("facts.py","app","--depth","1");ok("scope",c==0 and "app/Http" in o and "android" not in o,o)
done()
