"""Run with python evidence/verify.py from the recheck branch root."""
import hashlib
import json
import math
from pathlib import Path
from statistics import median
from collections import Counter

folder = Path("evidence")
checks = json.loads((folder/"jobs.json").read_text())
raw = {}
for run in checks["jobs"]:
    assert run["status"] == "success"
    for filename, expected in run["checksums"].items():
        data = (folder/filename).read_bytes()
        assert hashlib.sha256(data).hexdigest() == expected, filename
        raw[filename] = json.loads(data)
assert len(raw)==8, sorted(raw)
print("Verified raw file checksums",len(raw))

fixed=raw["measured.json"]
cases=fixed["rows"]
assert len(cases)==len({row[0] for row in cases})==120
assert Counter(row[2] for row in cases).most_common()[0][1]==20
assert len({r[1].split(" #")[0] for r in cases})==30
correct=[sum(r[2]==r[j] for r in cases) for j in (3,4)]
gains=sum(r[3]!=r[2]==r[4] for r in cases)
losses=sum(r[3]==r[2]!=r[4] for r in cases)
stats=fixed["summary"]
assert [stats["gains"],stats["regressions"]]==[gains,losses]
assert [stats["pass_rate"][k] for k in ("baseline","candidate")]==[x/120 for x in correct]
print("Fixed menu correct",correct,"gains and losses",gains,losses)

delta=Counter()
for _,request,target,a,b in cases:
    delta[request.split(" #")[0]]+=int(b==target)-int(a==target)
print("Phrasings with a net gain, net loss or tie",sum(d>0 for d in delta.values()),sum(d<0 for d in delta.values()),sum(d==0 for d in delta.values()))
print("Both wrong",sum(a!=t and b!=t for _,_,t,a,b in cases),"both correct",sum(a==t==b for _,_,t,a,b in cases))

rotated=raw["measured-rotation.json"]
orders=rotated["rotations"]
assert rotated["environment"]["revision"]==fixed["environment"]["revision"]
assert len(orders)==6
for j,order in enumerate(orders):
    base=orders[0]["menu"]
    assert order["menu"]==base[j:]+base[:j]
    assert len(order["rows"])==120
    for row,ref in zip(order["rows"],cases,strict=True):
        assert row[:2]==[ref[0],ref[2]] and all(p in base for p in row[2:])
    print("First option", order["menu"][0], "correct", [sum(row[k]==row[1] for row in order["rows"]) for k in [2,3]])
for k in (2,3):
    first=sum(row[k]==o["menu"][0] for o in orders for row in o["rows"])
    score=sum(row[k]==row[1] for o in orders for row in o["rows"])
    stable=sum(len({o["rows"][i][k] for o in orders})==1 for i in range(120))
    print("Variant",k-2,"first option /720",first,"correct /720",score,"same tool across rotations /120",stable)

trials=[raw[f"measured-{n}.json"] for n in range(1,4)]
for level in ["1","2","4"]:
    rates,tail=[],[]
    for t in trials:
        assert t["environment"]["revision"]==fixed["environment"]["revision"]
        assert set(t["runs"])=={"1","2","4"}
        run=t["runs"][level]
        rows=run["samples"]
        assert len(rows)==12
        assert all(0<=r["first_ms"]<=r["total_ms"]<=run["wall_seconds"]*1000+.01 and 0<r["tokens"]<=16 for r in rows)
        rate=sum(r["tokens"] for r in rows)/run["wall_seconds"]
        p95=sorted(r["total_ms"] for r in rows)[math.ceil(.95*len(rows))-1]
        assert math.isclose(rate,run["tokens_per_second"])
        assert math.isclose(p95,run["p95_total_ms"])
        rates.append(rate)
        tail.append(p95)
    print(level,"concurrent, median tok/s",median(rates),"worst trial p95 ms",max(tail))

relay=raw["measured-relay.json"]
assert relay["events"]==10000 and sorted(relay["review_statuses"])==[200]+[409]*7
for kind in ["full","page","unchanged","filtered"]:
    x=relay[kind]
    assert len(x["ms"])==len(x["response_bytes"])==12
    assert median(x["ms"])==x["median_ms"]
    print(kind,"median ms",median(x["ms"]),"body bytes",median(x["response_bytes"]))

lease=raw["measured-lease.json"]
assert len(lease["trials"])==6 and sum(r["jobs"] for r in lease["trials"])==900
assert lease["abandoned"]["attempts"]==2 and lease["abandoned"]["state"]=="done"
for count in (1,4):
    rates=[r["jobs"]/r["wall_seconds"] for r in lease["trials"] if r["workers"]==count]
    assert len(rates)==3
    print(count,"workers, median jobs/s",median(rates))
print("Recovery seconds",lease["recovery_seconds"])

thermal=raw["measured-thermal.json"]
load=[r["cpu"] for r in thermal["rows"] if thermal["load_start"]+3<=r["at"]<thermal["load_end"] and r["cpu"] is not None]
assert load==thermal["load_pct"]
print("Baseline and loaded CPU medians",median(thermal["baseline_pct"]),median(load))
print("Observed sensors",sorted(k for k in thermal["rows"][0] if k!="at" and any(r[k] is not None for r in thermal["rows"])))

# Optional verification against the original commits. The evidence workflow
# checks out these trees without executing their application code.
if Path("sources").exists():
    import subprocess
    count=0
    for repo,meta in json.loads((folder/"sources.json").read_text()).items():
        path=Path("sources")/repo
        def git(*args):
            return subprocess.check_output(["git","-C",str(path),*args],text=True).strip()
        assert git("rev-parse","HEAD")==meta["sha"]
        tree={}
        for line in git("ls-tree","-r","HEAD").splitlines():
            prefix,name=line.split("\t",1)
            tree[name]=prefix.split()[-1]
        assert tree==meta["files"],repo
        count+=len(tree)
    print("Pinned Git file paths and object IDs verified",count)
    original=json.loads(Path("sources/agent-eval/results/routing.json").read_text())
    assert original["rows"]==fixed["rows"]
    print("All 240 original routing decisions reproduced")
    for n,t in enumerate(trials,1):
        previous=json.loads(Path(f"sources/inference-bench/results/trial-{n}.json").read_text())
        assert previous["config"]==t["config"]
        for trial in (previous,t):
            scores={}
            for level,run in trial["runs"].items():
                scores[level]=sum(r["tokens"] for r in run["samples"])/run["wall_seconds"]
            print("Trial",n,trial["environment"]["cpu"],"peak throughput level",max(scores,key=scores.get))
