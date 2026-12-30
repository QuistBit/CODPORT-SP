"""Classify witnessed prone operations in saved original and E0333 Training runs."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re

COMMIT = re.compile(
    r"\[E0333 POSTURE_COMMIT\] owner=(\d+/\d+) host=(\d+) before=(\d+) after=(\d+) "
    r"first=(\d+) second=(\d+) rev_before=(\d+) rev_after=(\d+) probe=(-?\d+) prone_tick=(-?\d+)"
)
PLACED = re.compile(r"\[Training\] (\w+) placed owner=(\d+/\d+)\b")
ENTER_LEAVES = frozenset(("crouch2prone_gunsupport","crouchrun2prone_straight",
                          "crouchrun2prone_left","crouchrun2prone_right","stand2prone"))
FOOT_LEAVES = frozenset(("prone_shootfeet_straight45up","prone_shootfeet_straight45down"))


def hash_bytes(contents):
    return dict(bytes=len(contents),sha256=hashlib.sha256(contents).hexdigest())


def port(console):
    data=console.read_bytes()
    text=data.decode(errors="replace")
    names={lease:name for name,lease in PLACED.findall(text)}
    rows=defaultdict(list)
    for row in COMMIT.finditer(text):
        lease=row[1]
        host,before,after,first,second,oldrev,newrev,probe,part=map(int,row.groups()[1:])
        assert first==282 and second==284 and oldrev+1==newrev
        assert before==after and host-before in (0,50)
        rows[lease].append(dict(host_ms=host,tree_ms=before,prone_tick=part,
                                previous_revision=oldrev,new_revision=newrev,ground_query=probe))
    output={}
    assert len(rows)==7
    for lease,operations in rows.items():
        assert lease in names
        by_tick=Counter(row["host_ms"] for row in operations)
        output[names[lease]]=dict(lease=lease,accepted_calls=len(operations),
            unique_host_ticks=len(by_tick),repeated_host_ticks=sorted(k for k,v in by_tick.items() if v>1),
            previous=sum(row["host_ms"]-row["tree_ms"]==50 for row in operations),
            current=sum(row["host_ms"]==row["tree_ms"] for row in operations),operations=operations)
    return dict(log=hash_bytes(data),owners=dict(sorted(output.items())),
                scope="accepted GSC UPDATE_PRONE writes to two one-frame foot pose leaves; no transition leaf, caller PC or client publication sampled here")


def original(capture):
    packed=capture.read_bytes()
    data=gzip.decompress(packed)
    records=data.splitlines()
    metadata=json.loads(records[0])
    owners={}
    for line in records[1:]:
        row=json.loads(line)
        for actor in row.get("actors",()):
            owner=owners.setdefault(actor["name"],dict(slot=actor["slot"], actor_samples=0,
                pose_samples=0, state_stacks=set(), feet_hits=[], enter_hits=[], crawl_samples=0))
            assert owner["slot"]==actor["slot"]
            owner["actor_samples"]+=1
            owner["state_stacks"].add(json.dumps(actor["stack"],separators=(",",":")))
            pose=actor.get("pose")
            if not pose:
                continue
            owner["pose_samples"]+=1
            active={}
            for ordinal,name,phase,old_phase,cycle,goal,current in pose["client_leaves"]:
                if current>0:
                    active[name]=(ordinal,round(phase,5),cycle,round(current,5))
            when=dict(game_ms=row["game_ms"],render_ms=row["render_ms"],tree=pose["tree"])
            if FOOT_LEAVES.issubset(active):
                owner["feet_hits"].append(row["game_ms"])
            if ENTER_LEAVES.intersection(active):
                owner["enter_hits"].append(dict(**when,leaves={key:active[key] for key in ENTER_LEAVES if key in active}))
            if "prone_crawl" in active:
                owner["crawl_samples"]+=1
    for owner in owners.values():
        owner["distinct_observed_stacks"]=[json.loads(s) for s in sorted(owner.pop("state_stacks"))]
        feet=owner.pop("feet_hits")
        owner["both_feet_samples"]=len(feet)
    return dict(archive=hash_bytes(packed),original_module_hashes=metadata["binaries_sha256"],
        owners=dict(sorted(owners.items())),
        scope="passive original wire-route samples after publication; samples do not determine exact Think, GSC, transition start/restart, or server/client ownership counts")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original",type=Path)
    parser.add_argument("dense",type=Path)
    parser.add_argument("sparse",type=Path)
    files=parser.parse_args()
    print(json.dumps(dict(original_wire=original(files.original),
        port_dense=port(files.dense),port_sparse=port(files.sparse),
        asset_nodes={273:dict(name="crouch2prone_gunsupport",frames=26,notetracks=1),
                    282:dict(name="prone_shootfeet_straight45up",frames=1,notetracks=0),
                    284:dict(name="prone_shootfeet_straight45down",frames=1,notetracks=0)}),
        indent=2))
