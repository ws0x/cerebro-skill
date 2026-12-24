"""What the save checks for the modes tests and incident: python -X utf8 tests/test_modes.py"""
from saved import *
w("t/pay.test.ts","describe('pay',()=>{\n  it('charges once',()=>{\n    expect(charge()).toBe(1)\n  })\n  it.skip('refunds',()=>{\n    expect(refund()).toBe(1)\n  })\n})\ndescribe.skip('old',()=>{\n  it('is off',()=>{\n    expect(1).toBe(1)\n  })\n})\nit('after',()=>{\n  expect(2).toBe(2)\n})\n")
w("t/test_a.py","import pytest\n\ndef test_on():\n    assert pay() == 1\n\n@pytest.mark.skip(reason='x')\ndef test_off():\n    assert pay() == 2\n\ndef helper():\n    return 1\n");w("t/test_b.py","import pytest\npytestmark = pytest.mark.skip\ndef test_b():\n    assert 1\n")
w("t/a_test.go","package a\nfunc TestOn(t *testing.T) {\n\tif x != 1 { t.Fatal() }\n}\nfunc TestOff(t *testing.T) {\n\tt.Skip(\"later\")\n\tif x != 1 { t.Fatal() }\n}\n")
w("t/T.java","class T {\n  @Test\n  void on(){ assertEquals(1,x); }\n  @Disabled\n  @Test\n  void off(){ assertEquals(1,x); }\n}\n");w("t/lib.rs","fn x(){}\n#[test]\nfn on(){ assert_eq!(1,1); }\n#[test]\n#[ignore]\nfn off(){ assert_eq!(1,1); }\n");w("src/pay.ts","export const pay=1\n")
G_='K("green","check","Paid once","x")'
c,o=pub("03",G_,"- Paid once => t/pay.test.ts:3",mode="tests");ok("green needs CI",c!=0 and "no CI file" in o,o)
w(".github/workflows/ci.yml","on: push\n");git("add","-A");git("commit","-qm","t")
ROWS=[("a test that runs","t/pay.test.ts:3",1),("a skipped test","t/pay.test.ts:6",0),("inside a skipped group","t/pay.test.ts:11",0),("after a skipped group","t/pay.test.ts:15",1),("the code, no test","src/pay.ts:1",0),("a file without a line","t/pay.test.ts",0),("one good of two","src/pay.ts:1, t/pay.test.ts:3",1),
 ("python","t/test_a.py:4",1),("python, skipped","t/test_a.py:8",0),("python, whole file skipped","t/test_b.py:4",0),("go","t/a_test.go:3",1),("go, skipped","t/a_test.go:7",0),("java","t/T.java:3",1),("java, disabled","t/T.java:6",0),("rust","t/lib.rs:3",1),("rust, ignored","t/lib.rs:6",0),("only a day","ran all tests, green (24 Dec 2026)",0)]
for (name,p,good),(c,o) in each(ROWS,lambda n,x: pub("03",G_,"- Paid once => "+x[1],mode="tests",at=aside(n))): ok("green by "+name,(c==0)==bool(good) and (good or "is green, but its proof" in o),o)
c,o=pub("03",'K("yellow","warn","Refund","skipped"),K("red","warn","Stock","nothing")',"- Refund => t/pay.test.ts:6\n- Stock => src/pay.ts:1",mode="tests");ok("yellow and red are free",c==0,o)
c,o=pub("04",G_,"- Paid once => src/pay.ts:1",mode="data");ok("green in other modes too",c==0,o)
c,o=pub("05",'K("red","fire","Deploy","x")',"- Deploy => src/pay.ts:1",mode="incident");w("src/pay.ts","export const pay=2\n");c,o=run("project.py");ok("an incident is never refreshed","TST-05" in o and "a snapshot of what happened" in o,o)
done()
