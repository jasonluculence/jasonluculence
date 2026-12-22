"""Use Relay's published ASGI interface and a temporary SQLite case."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,time,statistics
from fastapi.testclient import TestClient
from server import app

results={}
with TemporaryDirectory() as tmp:
    os.environ["APP_DB"]=str(Path(tmp)/"relay.db")
    with TestClient(app) as c:
        for start in range(0,10000,500):
            batch=[dict(id=f"event-{j:05}",ts="2026-12-01T00:00:00Z",actor="operator",
                        asset="asset-"+str(j%40),level="high" if j%5==0 else "low",
                        kind="release") for j in range(start,start+500)]
            assert c.post("/api/import",json=batch).json()=={"added":500}
        assert c.post("/api/import",json=batch).json()=={"added":0}
        first=c.get("/api/page").json()
        assert first["matching"]==10000 and len(first["rows"])==50
        paths={"full":"/api/events","page":"/api/page","unchanged":"/api/page?since="+first["rev"],
               "filtered":"/api/page?q=asset-10&level=high"}
        for key,url in paths.items():
            c.get(url).raise_for_status()
            results[key]=dict(ms=[],response_bytes=[])
        for trial in range(12):
            keys=list(paths)
            for key in keys[trial%4:]+keys[:trial%4]:
                start=time.perf_counter()
                r=c.get(paths[key])
                duration=(time.perf_counter()-start)*1000
                r.raise_for_status()
                if key=="unchanged": assert r.json()=={"unchanged":True}
                if key=="filtered": assert r.json()["matching"]==250
                results[key]["ms"].append(duration)
                results[key]["response_bytes"].append(len(r.content))
        for key in paths:
            results[key]["median_ms"]=statistics.median(results[key]["ms"])
        def save(i):
            with TestClient(app) as other:
                return other.post("/api/review",json=dict(event="event-00001",version=0,
                    analyst=str(i),note="Concurrent review",state="closed")).status_code
        with ThreadPoolExecutor(8) as pool:
            statuses=list(pool.map(save,range(8)))
        assert sorted(statuses)==[200]+[409]*7, statuses
        changed=c.get(paths["unchanged"]).json()
        assert changed["stats"]["closed"]==1 and changed["rev"]!=first["rev"]
        results["review_statuses"]=statuses
        results["events"]=first["matching"]
Path("measured-relay.json").write_text(json.dumps(results)+"\n")
