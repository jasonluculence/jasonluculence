"""One machine and a temporary SQLite DB. Time drain after enqueue."""
from contextlib import closing
from pathlib import Path
import json,os,subprocess,sys,tempfile,time,sqlite3
from scheduler import Queue

results=[]
with tempfile.TemporaryDirectory() as tmp:
    for trial,count in enumerate([1,4,4,1,1,4]):
        path=os.path.join(tmp,str(trial)+".db")
        q=Queue(path)
        for i in range(150):
            q.submit("job-"+str(i),[i,3,4],priority=i%3)
        start=time.monotonic()
        children=[]
        try:
            for _ in range(count):
                children.append(subprocess.Popen([sys.executable,"worker.py","--watch"],env={**os.environ,"APP_DB":path}))
            with closing(sqlite3.connect(path)) as db:
                while time.monotonic()-start < 60:
                    if db.execute("select count(*) from jobs where state='done'").fetchone()[0]==150:
                        break
                    time.sleep(.02)
                duration=time.monotonic()-start
                completed=db.execute("select id,result,attempts from jobs where state='done'").fetchall()
                assert len(completed)==150 and all(json.loads(r)==int(k[4:])**2+25 and a==1 for k,r,a in completed)
                assert db.execute("select count(*) from lifecycle where action='done'").fetchone()[0]==150
                results.append(dict(workers=count,wall_seconds=duration,jobs=len(completed),rate=150/duration))
        finally:
            for p in children:
                p.terminate()
                p.wait(timeout=10)
    dbfile=tmp+"/abandoned.db"
    q=Queue(dbfile)
    q.submit("abandoned",[3,4])
    start=time.monotonic()
    # A separate process obtains a lease and exits without reporting a result.
    subprocess.run([sys.executable,"-c","from scheduler import Queue; import sys; assert Queue(sys.argv[1]).claim('abandoned-worker')",dbfile],check=True)
    child=subprocess.Popen([sys.executable,"worker.py","--watch"],env={**os.environ,"APP_DB":dbfile})
    try:
        while time.monotonic()-start < 50:
            final=q.status("abandoned")
            if final["state"]=="done":break
            time.sleep(.1)
        elapsed=time.monotonic()-start
        assert final["state"]=="done" and final["attempts"]==2 and json.loads(final["result"])==25
    finally:
        child.terminate()
        child.wait(timeout=10)
Path("measured-lease.json").write_text(json.dumps(dict(trials=results,abandoned=final,recovery_seconds=elapsed))+"\n")
