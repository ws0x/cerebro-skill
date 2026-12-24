"""Run every test file side by side: python -X utf8 tests/run.py"""
import pathlib,subprocess,sys
here=pathlib.Path(__file__).parent;files=sorted(here.glob("test_*.py"))
jobs=[(f,subprocess.Popen([sys.executable,"-X","utf8",str(f)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8")) for f in files]
bad=0
for f,j in jobs:
    out=j.communicate()[0];bad+=j.returncode!=0;print(f"== {f.name}\n{out if j.returncode else chr(10).join(l for l in out.splitlines() if 'pass' in l or 'skipped' in l)}")
sys.exit(bad>0)
