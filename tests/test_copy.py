"""Is this copy of the project the current one: python -X utf8 tests/test_copy.py"""
from saved import *
# --- is this copy current
def copy(cwd=P): return next((l for l in run("project.py",cwd=cwd)[1].splitlines() if l.startswith("Copy:")),"none")
ok("no server","not on a server" in copy(),copy())
git("add","-A");git("commit","-qm","m4");srv=T/"srv.git";subprocess.run(["git","clone","-q","--bare",str(P),str(srv)],check=True);git("remote","add","origin",str(srv));ok("same as the server","same as the server" in copy(),copy())
git("commit","-q","--allow-empty","-m","mine");ok("ahead is fine","has everything" in copy(),copy())
def push(folder,*force): subprocess.run(["git","-C",str(folder),"push","-q",*force,str(srv),"HEAD:"+subprocess.run(["git","-C",str(srv),"symbolic-ref","--short","HEAD"],capture_output=True,text=True).stdout.strip()],check=True,capture_output=True)
two_=T/"two";subprocess.run(["git","clone","-q",str(srv),str(two_)],check=True);gc=["git","-C",str(two_),"-c","user.name=t","-c","user.email=t@t.t"];subprocess.run([*gc,"commit","-q","--allow-empty","-m","theirs"],check=True);push(two_)
before=subprocess.run(["git","for-each-ref"],cwd=P,capture_output=True,text=True).stdout;ok("behind","BEHIND: the server's main branch has 1 commit" in copy(),copy())
ok("this copy is left alone",before==subprocess.run(["git","for-each-ref"],cwd=P,capture_output=True,text=True).stdout)
subprocess.run([*gc,"checkout","-q","--orphan","fresh"],check=True);subprocess.run([*gc,"commit","-q","--allow-empty","-m","another app"],check=True);push(two_,"--force");ok("replaced by another project","ASK FIRST" in copy(),copy())
git("remote","set-url","origin",str(T/"nowhere.git"));ok("no answer is said","NOT COMPARED" in copy(),copy())
done()
