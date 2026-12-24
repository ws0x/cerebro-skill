"""Run the test files side by side: python -X utf8 tests/run.py [names, such as: names proof]"""
import concurrent.futures,os,pathlib,subprocess,sys,time
here=pathlib.Path(__file__).parent;files=sorted(here.glob("test_*.py"))
if pick:=sys.argv[1:]:
    if lost:=[p for p in pick if not (here/f"test_{p}.py").is_file()]: sys.exit(f"STOP: no test called {', '.join(lost)}. There are: {', '.join(f.stem[5:] for f in files)}")
    files=[here/f"test_{p}.py" for p in pick]
def one(f):
    t=time.time();r=subprocess.run([sys.executable,"-X","utf8",str(f)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8");return f,r.returncode,r.stdout,time.time()-t
bad=0
with concurrent.futures.ThreadPoolExecutor(max(4,(os.cpu_count() or 4))) as pool:
    for job in concurrent.futures.as_completed([pool.submit(one,f) for f in files]):
        f,code,out,took=job.result();bad+=code!=0;print(f"== {f.name}, {took:.0f} s\n{out if code else chr(10).join(l for l in out.splitlines() if 'pass' in l or 'skipped' in l)}",flush=True)
sys.exit(bad>0)
