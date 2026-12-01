"""Verify accepted pipeline surface types in an ordinary, unfrozen Training run."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def collect(run,stage,dest):
    dest.mkdir(parents=True,exist_ok=True)
    console=run/"profile/main/rtcwconsole.log"
    log=console.read_text(encoding="cp1252",errors="replace")
    names="Davis|Lawrence|Mantarro|Murphy|Elder|Ambrose|Cline"
    placed=re.findall(r"(?m)^\[Training\] (?:"+names+r") placed owner=\d+/\d+[^\r\n]*",log)
    controls=("r_smp","r_swapInterval","r_privateLodCount","r_privateLodCapture","r_privateActorCompact")
    readback={k:re.findall(r'(?m)^"'+k+r'" is:"(-?\d+)\^7"',log) for k in controls}
    expected=json.loads((stage/"receipt.json").read_bytes())["modules"]
    assert expected==json.loads((run/"modules.json").read_bytes())
    assert all(digest(stage/"input"/k)==v for k,v in expected.items())
    status=json.loads((run/"result.json").read_bytes())
    assert status["ok"] and status["exit"]==0
    origin={}
    for key in ("ordinary-surfaces.csv","runtime-markers.jsonl"):
        original=(run/key).read_bytes()
        canonical=original.replace(b"\r\n",b"\n")
        (dest/key).write_bytes(canonical)
        origin[key]={"original":hashlib.sha256(original).hexdigest(),"lf":hashlib.sha256(canonical).hexdigest()}
    (dest/"receipt.json").write_text(json.dumps(dict(origin=origin,modules=expected,
        result_sha256=digest(run/"result.json"),exit=status["exit"],ok=status["ok"],
        launch_settings=json.loads((run/"runtime-settings.json").read_bytes()),readback=readback,
        console_sha256=digest(console),placed=placed,
        frozen_scene_reads=log.count("[LOD QA reloaded]"),scene_stores=log.count("[LOD QA] captured real world")),indent=2)+"\n",encoding="utf8")

def analyse(folder):
    receipt=json.loads((folder/"receipt.json").read_bytes())
    for name,h in receipt["origin"].items():
        assert hashlib.sha256((folder/name).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==h["lf"]
    primary=dict(r_smp="0",r_swapInterval="0",r_privateLodCount="-1",r_privateLodCapture="0",r_privateActorCompact="1")
    for k,v in primary.items():assert receipt["readback"][k] and set(receipt["readback"][k])=={v}
    assert receipt["ok"] and receipt["exit"]==0 and receipt["frozen_scene_reads"]==receipt["scene_stores"]==0
    with (folder/"ordinary-surfaces.csv").open() as stream:rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(stream)]
    assert rows and all(r["surfaces"]==r["queueIdentity"]==r["queueEntity"]==r["compact"]>0 and not r["expanded"] for r in rows)
    landmarks=[json.loads(v)[1] for v in (folder/"runtime-markers.jsonl").read_bytes().splitlines()]
    required=["foley_obstacle03","foley_obstacle04","first M1 confirmed by original script","second M1 confirmed by original script",
              "us_intro server and script","client acknowledged the first briefing voice","us_intro client produced a frame"]
    assert all(x in landmarks for x in required)
    assert sorted(landmarks.index(x) for x in required)==[landmarks.index(x) for x in required]
    names={}
    for placement in receipt["placed"]:
        m=re.search(r"\[Training\] (\w+) placed owner=(\d+)/(\d+)",placement)
        name,entity,gen=m.groups()
        hits=[r for r in rows if r["owner"]==int(entity) and r["generation"]==int(gen) and r["portal"]==0]
        assert hits;names[name]=hits[0]
    assert len(names)==7
    return dict(rows=len(rows),owners=sorted({r["owner"] for r in rows}),versions=sorted({r["version"] for r in rows}),
                surfaces_in_observed_submissions=sum(r["surfaces"] for r in rows),portal_rows=sum(bool(r["portal"]) for r in rows),
                runners=names,verified_route=required)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output",type=Path)
    ap.add_argument("--collect",nargs=2,metavar=("RUN","OBSERVER_STAGE"),type=Path)
    a=ap.parse_args()
    if a.collect:collect(*a.collect,a.output)
    actual=analyse(a.output)
    if a.collect:(a.output/"result.json").write_text(json.dumps(actual,indent=2)+"\n",encoding="utf8")
    else:assert actual==json.loads((a.output/"result.json").read_bytes())
    print(f"ordinary Training: {actual['rows']} queued identity witnesses, {len(actual['runners'])} runners, first briefing voice received")
