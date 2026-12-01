"""Check ordinary Training compact surface receipts and the shared client mode independently."""
import csv,gzip,hashlib,json,re
from pathlib import Path
here=Path(__file__).resolve().parent;j=json.loads((here/'receipt.json').read_bytes())
for name,h in j["archive"].items():assert hashlib.sha256((here/name).read_bytes()).hexdigest()==h
with gzip.open(here/'console.jsonl.gz','rt') as f:rows=list(map(json.loads,f))
log='\n'.join(s for _,s in rows)
settings={'g_cod1SharedDObj':1,'cg_cod1SharedDObjRender':1,'cg_cod1SharedDObjCompare':0,'g_cod1NativeAnimTree':1,'g_cod1NativeDObj':1,'r_privateLodCount':-1,'r_privateActorCompact':1,'r_cod1ActorLod':1}
for k,v in settings.items():
    assert f'"{k}" is:"{v}^7"' in log
assert 'z:        got2carbine' in log and j["result"]["ok"]
assert "Moody gave the next range instruction" in j["result"]["steps"]
with gzip.open(here/'ordinary-surfaces.csv.gz','rt') as f:surfaces=list(csv.DictReader(f))
assert surfaces and all(int(r["surfaces"])>0 and r["queueIdentity"]==r["queueEntity"]==r["compact"]==r["surfaces"] and r["expanded"]=="0" for r in surfaces)
cohort={141,220,221,222,223,224,225}
assert cohort<={int(r["owner"]) for r in surfaces if not int(r["portal"])}
poses=[];counter=[]
for line in log.splitlines():
    if line.startswith('[shared presentation]') and 'reason=command ' in line:
        counter.append(dict(re.findall(r'(\w+)=([^ ]+)',line)))
    if line.startswith('[shared pose]') and 'reason=command ' in line:
        poses.append(dict(re.findall(r'(\w+)=([^ ]+)',line)))
assert len(poses)==len(counter)>=2 and all(int(p["submittedShared"])>0 for p in poses)
assert all(int(x["render"])==1 and int(x["compared"])==0 for x in counter)
print('shared submissions, fallbacks, refusals:',[(p["submittedShared"],c["renderFallback"],c["renderRefused"]) for p,c in zip(poses,counter)])
print("seven course owners verified, distinct observed rows",len(surfaces))
