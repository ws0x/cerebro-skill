"""Shared by the test files: a throwaway project, a diagrams folder, and ways to run the scripts there."""
import concurrent.futures,json,os,pathlib,shutil,subprocess,sys,tempfile,re
SK=pathlib.Path(__file__).resolve().parent.parent/"skills"/"cerebro";KIT=str(SK/"kit")
sys.dont_write_bytecode=True;hold=tempfile.TemporaryDirectory(ignore_cleanup_errors=True);T=pathlib.Path(hold.name).resolve();P=T/"proj";D=T/"dia";P.mkdir();D.mkdir()
env={k:v for k,v in os.environ.items() if not k.startswith("CEREBRO_") or k=="CEREBRO_BROWSER"}|{"CEREBRO_HOME":str(T/"home")};bad=0;n=0;BROWSER=os.environ.get("CEREBRO_BROWSER")
def run(s,*a,cwd=P,more={}):
    r=subprocess.run([sys.executable,"-I",str(SK/"scripts"/s),*map(str,a)],cwd=cwd,env=env|more,capture_output=True,text=True,encoding="utf-8");return r.returncode,r.stdout+r.stderr
def git(*a): subprocess.run(["git","-c","user.name=t","-c","user.email=t@t.t",*a],cwd=P,check=True,capture_output=True)
def ok(name,c,out=""):
    global bad,n;n+=1
    if not c: bad+=1;print("FAIL",name,"\n",out[-900:])
def w(p,t): f=P/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(t,encoding="utf-8")
def script(name,code,at=None):
    p=(at or T)/f"{name}.py";p.write_text(f'from kit import *\nd=D(1)\n{code}\nd.save("{name}.excalidraw")\n',"utf-8");return p
def each(rows,job):
    """The same job for every row, some side by side, because starting programs is slow. Only for jobs that don't touch each other's files."""
    with concurrent.futures.ThreadPoolExecutor(min(6,os.cpu_count() or 1)) as pool: return list(zip(rows,pool.map(job,range(len(rows)),rows)))
def aside(n):
    """A copy of the diagrams folder for one row of each()."""
    to=T/f"aside {n}";shutil.rmtree(to,ignore_errors=True);shutil.copytree(D,to/"dia");return to
def done():
    print(f"{n-bad} of {n} pass");hold.cleanup();sys.exit(bad>0)
