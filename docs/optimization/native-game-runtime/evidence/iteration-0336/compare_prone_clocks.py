"""Compare available per-owner prone leaf clocks without inferring an unobserved call."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re

NAMES={141:"Davis",220:"Lawrence",221:"Mantarro",222:"Murphy",223:"Elder",224:"Ambrose",225:"Cline"}
LEAVES={
    "229":"crouchrun2prone_straight","230":"crouchrun2prone_left","231":"crouchrun2prone_right",
    "256":"prone_crawl","257":"prone_crawl2aim","268":"prone_aim2crawl",
    "273":"crouch2prone_gunsupport","274":"stand2prone_onehand",
    "282":"prone_shootfeet_straight45up","284":"prone_shootfeet_straight45down",
}
RECORD=re.compile(rb"\[E0333 POSTURE_COMMIT\] owner=(\d+)/(\d+) host=(\d+) before=(\d+) after=(\d+) first=(\d+) second=(\d+) rev_before=(\d+) rev_after=(\d+)")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def leaf_evidence(samples):
    active=[(tick,phase,goal,weight) for tick,phase,goal,weight in samples if goal>0 or weight>0]
    progress=[(tick,phase) for tick,phase,_,weight in active if 0<phase<1 and weight>0]
    if not active:
        return None
    return dict(observed_active_rows=len(active),first_active_ms=active[0][0],last_active_ms=active[-1][0],
        progressing_rows=len(progress),first_progress=progress[0] if progress else None,
        last_progress=progress[-1] if progress else None,
        phase_range=[min(row[1] for row in active),max(row[1] for row in active)],
        adjacent_tick_backsteps=[[before[0],after[0],before[1],after[1]]
            for before,after in zip(active,active[1:])
            if after[0]-before[0]==50 and after[1]<before[1]-.02 and before[3]>0 and after[3]>0])


def port(wire,session_log):
    rows=[json.loads(line) for line in wire.open(encoding="utf-8")]
    owners=defaultdict(list)
    for row in rows:
        for actor in row["actors"]:
            if actor["tree_tick"]==row["host_ms"]:
                owners[actor["slot"]].append((row["host_ms"],actor))
    accepted=defaultdict(list)
    for match in RECORD.finditer(session_log.read_bytes()):
        slot,gen,host,before,after,first,second,lo,hi=map(int,match.groups())
        if slot in owners:
            accepted[slot].append(dict(generation=gen,host_ms=host,tree_before_ms=before,tree_after_ms=after,
                leaves=[first,second],revision_before=lo,revision_after=hi))
    result={}
    for slot,name in NAMES.items():
        snapshots=owners[slot]
        generations=sorted(set((actor["generation"],actor["serial"]) for _,actor in snapshots))
        captured={}
        for ordinal,clip in LEAVES.items():
            samples=[]
            for tick,actor in snapshots:
                node=actor["nodes"][ordinal]
                samples.append((tick,node["phase"],node["goal"],node["weight"]))
            entry=leaf_evidence(samples)
            if entry is not None:
                captured[clip]=entry
        moving=captured["crouchrun2prone_straight"]["first_progress"]
        settled=captured["crouch2prone_gunsupport"]["first_progress"]
        assert moving and settled and moving[0]<settled[0]
        result[name]=dict(slot=slot,captured_rows=len(snapshots),generation_serial=generations,
            clips=captured,delta_first_progress_ms=settled[0]-moving[0],accepted_posture_commands=accepted[slot])
    return dict(sha256=digest(wire),frame_range_ms=[rows[0]["host_ms"],rows[-1]["host_ms"]],
        polls_with_coherent_actor_rows=len(rows),sidedness="server controller dense tree; captured once per observed host tick",actors=result)


def original(paths):
    results={}
    for path in paths:
        records=defaultdict(lambda:defaultdict(list))
        visible=defaultdict(list)
        count=0
        with gzip.open(path,"rt",encoding="utf-8") as source:
            for line in source:
                row=json.loads(line)
                for actor in row.get("actors",[]):
                    name=actor["name"]
                    if name not in NAMES.values():
                        continue
                    count+=1
                    leaves=actor.get("pose",{}).get("client_leaves")
                    if leaves is None and isinstance(actor.get("clock_only"),dict):
                        leaves=actor["clock_only"].get("client_leaves")
                    if leaves is None:
                        continue
                    tick=row["game_ms"]
                    visible[name].append(tick)
                    for _,leaf,phase,_,_,goal,weight in leaves:
                        if leaf in LEAVES.values():
                            records[name][leaf].append((tick,phase,goal,weight))
        results[path.name]=dict(compressed_sha256=digest(path),all_named_actor_rows=count,
            sidedness="client bank only, primarily retained when the three pose bones were current",
            actors={name:dict(effective_client_leaf_reads=len(visible[name]),
                  clips={clip:leaf_evidence(samples) for clip,samples in records[name].items()})
                  for name in NAMES.values()})
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port_samples",type=Path)
    parser.add_argument("port_console",type=Path)
    parser.add_argument("original_samples",type=Path,nargs="+")
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    evidence=dict(scope="Sampled state. No exact count of command entries, restarts or final drawing. "
        "Original client observations with visibility and port server samples are distinct boundaries.",
        original=original(args.original_samples),port=port(args.port_samples,args.port_console))
    args.out.write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    for actor,info in evidence["port"]["actors"].items():
        print(actor,info["delta_first_progress_ms"],len(info["accepted_posture_commands"]),
              [len(info["clips"][clip]["adjacent_tick_backsteps"]) for clip in ("crouchrun2prone_straight","crouch2prone_gunsupport")])


if __name__=="__main__":
    main()
