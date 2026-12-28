#!/usr/bin/env python3
"""Capture actual actor_benchmark drops. Never use these runs as timing samples."""
import argparse
import hashlib
import math
import os
from pathlib import Path
import re
import subprocess
import sys

import bench

CASES = {
    # scenario, count, WeaponDef, radiantName, registered model, clip size, total range [min,max)
    "combat": (2, "kar98k", "weapon_kar98k", "xmodel/weapon_kar98", 5, 15, 25),
    "damage": (1, "m1garand", "weapon_m1garand", "xmodel/weapon_m1garand", 8, 72, 104),
}
DURATION = 8000
USE_DURATION = 20000
SERIAL = 781
TR_GRAVITY = 6  # ABI of the port, not the native drop physics kind.

def command(args, folder, case):
    raw = bench.command(args, folder, case, CASES[case][0])
    pairs = [raw[i:i+3] for i in range(1, len(raw)-2, 3)]
    if not all(len(pair) == 3 and pair[0] == "+set" for pair in pairs):
        raise ValueError("unexpected Actor Benchmark command")
    cfg = {key:value for _,key,value in pairs if key != "com_speeds"}
    # Both are CVAR_TEMP with these defaults. Reserve two command slots for
    # camera opt-in and clean captures without suppressing console.log.
    cfg.pop("sv_gscTickProfile",None)
    if cfg.pop("sv_fps",None)!="20":
        raise ValueError("the drop observer requires 20 Hz server steps")
    cfg.update(ab_dropTrace="2", rt_trace="2", rt_serial=str(SERIAL),
               con_notifytime="0", ab_dropView=str(int(args.near)))
    if args.pickup:
        # Keep the ordinary view and reserve the last command slot for USE.
        cfg.pop("ab_dropView")
        cfg["ab_dropUse"]="1"
    cmd = [raw[0], *(s for k,v in cfg.items() for s in ("+set",k,v)), *raw[-2:]]
    encoding = "mbcs" if os.name == "nt" else "utf8"
    if len(cfg)+2 > 32 or len(subprocess.list2cmdline(cmd[1:]).encode(encoding)) >= 1024:
        raise ValueError("console limit exceeded; shorten runtime and out paths")
    return cmd

def jpeg(path, size):
    """Check JPEG structure and receipt dimensions, not the pictured content."""
    data = path.read_bytes()
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        raise ValueError("missing JPEG boundary")
    i, dims = 2, None
    while i < len(data)-4 and data[i] == 255:
        if data[i+1] == 255:
            i += 1
            continue
        tag, n = data[i+1], int.from_bytes(data[i+2:i+4], "big")
        if n < 2 or i+n+2 > len(data)-2:
            raise ValueError("invalid JPEG segment")
        if tag in (192,193,194) and n >= 8:
            dims = (int.from_bytes(data[i+7:i+9], "big"), int.from_bytes(data[i+5:i+7], "big"))
        if tag == 218 and dims == tuple(size) and i+n+2 < len(data)-2:
            return hashlib.sha256(data).hexdigest()
        i += n+2
    raise ValueError("missing JPEG image or dimension mismatch")

def vector(s, count=3):
    p = tuple(float(v) for v in s.split(","))
    if len(p) != count or not all(math.isfinite(v) for v in p):
        raise ValueError("invalid coordinates")
    return p

def same(a,b):
    return all(abs(x-y) <= .005 for x,y in zip(vector(a),vector(b)))

def parse(text, prefix):
    for line,raw in enumerate(text.splitlines()):
        if raw.startswith(prefix):
            row=dict(re.findall(r"([a-zA-Z]+)=(\S+)",raw[len(prefix):]))
            row["_line"]=line
            yield row

def observe_pickup(result, rows, renderer, clients, main, size, leader, text):
    """Report only a matched, single real USE edge, exchange, event and raise."""
    issues=result["issues"]
    result["pickup_observed"]=False
    stages=("walk","cursor","press","exchange","release","ready","event","equipped","summary")
    records={key:[row for row in rows if row.get("stage")==key] for key in stages}
    if any(row.get("stage")=="refused" for row in rows):
        issues.append("use-refused")
    for key,seq in records.items():
        if len(seq)!=1:
            issues.append("expected-one-"+key)
    result["use"]={key:[{k:v for k,v in row.items() if not k.startswith("_")} for row in seq]
                   for key,seq in records.items()}
    # Keep these angles separate. The predicted state may use a newer usercmd,
    # and the rendered view includes camera motion. Neither implies a failed USE.
    result["aim_delta_degrees"]={}
    for key in ("cursor","equipped"):
        if len(records[key])!=1:
            continue
        row=records[key][0]
        try:
            server=vector(row["serverAim"],2)
            result["aim_delta_degrees"][key]={
                target:tuple(round((v-u+180.0)%360.0-180.0,3)
                             for u,v in zip(server,vector(row[target],2)))
                for target in ("predictedAim","cameraAim")}
        except (KeyError,ValueError):
            issues.append("invalid-"+key+"-angles")
    if not all(len(seq)==1 for seq in records.values()) or len(leader)!=1:
        return
    walk,cursor,press,swap,release,ready,event,equip,summary=(records[key][0] for key in stages)
    drop=result["drop"]
    weapon=drop["wp"]
    source=drop["ent"]
    out=swap["ent"]
    edge=int(press["tick"])
    landed=walk["target"]
    def require(ok,label):
        if not ok:
            issues.append(label)
    require(all(walk[k]==drop[k] for k in ("ent","gen","wp","item","model")) and
            any(c["still"]=="1" and same(c["xyz"],landed) for c in clients),"use-source")
    require(int(walk["tick"])==bench.BEGIN+5600 and int(leader[0]["moved"])>0 and
            int(summary["walked"])>0 and summary["walked"]==leader[0]["inputs"] and
            math.dist(vector(walk["xyz"]),vector(press["xyz"]))>1000 and
            0<float(press["range"])<=72,"use-approach")
    require(cursor["hint"]==press["hint"] and int(cursor["hint"])>0 and
            cursor["ent"]==source and cursor["value"]==press["value"]==drop["item"] and
            cursor["active"]==press["old"]==walk["old"] and
            cursor["wp"]==press["wp"]==weapon and
            int(walk["tick"])<int(cursor["tick"])<edge,"use-hint")
    require(walk["_line"]<cursor["_line"]<press["_line"]<swap["_line"]<release["_line"]<ready["_line"]
            and swap["_line"]<event["_line"]<equip["_line"]<summary["_line"] and
            edge==int(swap["tick"])==int(summary["pressed"]) and
            int(release["tick"])==edge+50 and
            summary["edges"]==summary["releases"]=="1" and summary["ready"]=="1",
            "use-button-order")
    require(swap["source"]==source and int(out)>0 and out!=source and int(swap["gen"])>0 and
            swap["old"]==walk["old"] and swap["wp"]==weapon and swap["held"] in ("0",weapon) and
            swap["class"].lower()=="weapon_fg42" and swap["world"].lower()=="xmodel/weapon_fg42" and
            swap["oldClip"]==walk["oldClip"] and swap["oldReserve"]==walk["oldReserve"] and
            0<int(swap["oldClip"])<=20 and 0<=int(swap["oldReserve"])<=120 and
            same(swap["xyz"],landed),"use-exchange")
    require(not any(r.get("stage")=="server" and r["ent"]==source and int(r["tick"])>=edge for r in rows),
            "old-item-still-published")
    require(event["wp"]==weapon and event["item"]==drop["item"] and event["ammoOnly"]=="0" and
            event["owned"]=="1" and edge<=int(event["tick"])<=int(equip["tick"]),"pickup-event")
    require(ready["weapon"]==release["requested"]==weapon and
            walk["slot"]==press["slot"]==ready["slot"] and int(ready["slot"]) in (1,2) and
            int(ready["tick"])==int(summary["raised"]) and
            int(release["tick"])<=int(ready["tick"])<=int(equip["tick"]) and
            equip["predicted"]==equip["selected"]==equip["weapon"]==weapon,"weapon-switch")
    require(all(r["clip"]==drop["clip"] and r["reserve"]==drop["reserve"]
                for r in (swap,ready,event,equip)),"use-ammo")
    require(equip["ent"]==out and equip["old"]==swap["old"] and equip["item"]==swap["item"] and
            equip["model"]==swap["model"] and equip["defined"].lower()==swap["world"].lower(),
            "replacement-definition")
    listed=re.findall(r"(?m)^\s*"+re.escape(out)+r":ET_ITEM\s+(\S+)",text)
    require(listed and all(name.lower()==swap["class"].lower() for name in listed),"replacement-class")
    offered={}
    shown=[]
    for row in rows:
        if row.get("ent")!=out or row.get("stage") not in ("server","client"):
            continue
        if row["_line"]<=swap["_line"] or int(row["tick"])<edge:
            continue
        good=all(row[k]==swap[k] for k in ("item","model","marked")) and row["still"]=="1" and row["move"]=="0"
        if row["stage"]=="server":
            require(good and row["visible"]=="1" and same(row["xyz"],landed),"replacement-snapshot")
            offered[row["tick"]]=row
        else:
            packet=offered.get(row["tick"])
            world=swap["world"].lower() if int(swap["model"])>0 else "-"
            require(good and packet and same(row["base"],packet["xyz"]) and same(row["xyz"],landed) and
                    row["route"]=="weapon-world" and row["world"].lower()==world and
                    row["submitted"]=="1" and int(row["handle"])>0 and row["handle"]==equip["handle"],
                    "replacement-client")
            shown.append(row)
    require(offered and shown and any(row["frame"]==equip["frame"] and row["tick"]==equip["tick"]
                                     for row in shown),"missing-replacement")
    def material(c,until):
        return any(r.get("stage")=="renderer" and r.get("ent")==c["ent"] and r.get("serial")==str(SERIAL)
                   and c["_line"]<r["_line"]<until and r.get("route")=="surface"
                   and r["tick"]==c["frame"] and r["handle"]==c["handle"] and same(r["xyz"],c["xyz"])
                   and r.get("default")=="0" and int(r["material"])>=0 and r.get("shader","-")!="-"
                   for r in renderer)
    require(any(material(c,math.inf) for c in shown),"replacement-material")
    for mode,ent,observed in (("hint",source,clients),("equip",out,shown)):
        label=f"abdrop_{ent}_{mode}"
        rel=f"screenshots/{label}.jpg"
        req=[r for r in rows if r.get("stage")=="request" and r.get("label")==label and r.get("ent")==ent]
        saved=[r for r in renderer if r.get("stage")=="capture" and r.get("path")==rel]
        if len(req)!=1 or len(saved)!=1:
            issues.append(mode+"-request-or-receipt")
            continue
        receipt=saved[0]
        window=[c for c in observed if req[0]["_line"]<c["_line"]<receipt["_line"]]
        if not window:
            issues.append(mode+"-no-client-at-capture")
            continue
        c=window[-1]
        require(int(c["frame"])>=int(req[0]["frame"]) and c["still"]=="1" and
                max(vector(c["fade"],2))<=.001 and
                (int(c["tick"])<edge if mode=="hint" else int(c["tick"])>=int(ready["tick"]))
                and (int(receipt["w"]),int(receipt["h"]))==tuple(size),mode+"-frame")
        try:
            sha=jpeg(main/rel,size)
        except (OSError,ValueError):
            issues.append(mode+"-jpeg")
            continue
        result["shots"].append(dict(path=rel,frame=int(c["frame"]),tick=int(c["tick"]),sha256=sha,
                                    still=1,fade=vector(c["fade"],2),
                                    material_same_frame=material(c,receipt["_line"])))
    if not issues:
        result["pickup_observed"]=True
        result["pickup"]="PARTIAL"


def summarize(text, case, main, size, near=0, pickup=False):
    """Fail closed on recycled identities, missing receipts or unpaired frames."""
    duration=USE_DURATION if pickup else DURATION
    if near not in (0,1,2) or (pickup and near):
        raise ValueError("unexpected drop camera mode")
    count,name,classname,world,mag,lo,hi = CASES[case]
    result = dict(case=case,count=count,visual="NOT_TESTED",pickup="NOT_TESTED",
                  weapon=name,issues=[],shots=[],complete=False)
    issues=result["issues"]
    rows=list(parse(text,"[ABDrop] "))
    phases=lambda stage:[r for r in rows if r.get("stage")==stage]
    renderer=list(parse(text,"[render_test] "))
    deaths=list(parse(text,"[464 owned MAIN] "))
    samples=list(parse(text,"[ActorBench] sample "))
    if len(re.findall(r"(?m)^\[ActorBench\] begin ",text)) != 1 or \
       "[ActorBench] begin time=1050 seed=2003" not in text or \
       "[ActorBench] pregame start=1 pause=0 catcher=0" not in text or \
       f"[ActorBench] end time={bench.BEGIN+duration}" not in text:
        issues.append("benchmark-lifetime")
    if len(samples)<2 or samples[0].get("live")!=str(count) or samples[-1].get("died")!="1":
        issues.append("population-or-death-count")
    leader=list(parse(text,"[ActorBench] leader "))
    witness=list(parse(text,"[ActorBench] witnesses "))
    actions=list(parse(text,"[ActorBench] actions "))
    if (len(leader)!=1 or leader[0].get("steps")!=str(duration//50) or
        (int(leader[0]["inputs"])<=0 if pickup else leader[0].get("inputs")!="0")):
        issues.append("invalid-player-command-sequence")
    if len(actions)!=1 or len(witness)!=1:
        issues.append("missing-actor-actions")
    else:
        result["npc_fire"]=int(actions[0]["fireevents"])
        result["damage_hit"]=int(witness[0]["hit"])
        if (case=="combat" and not result["npc_fire"]) or (case=="damage" and not result["damage_hit"]):
            issues.append("missing-npc-fire-or-damage")
    if bench.ERROR.search(text.encode("latin1","replace")) or "[R233 DROP]" in text:
        issues.append("script-or-drop-error")
    game=phases("game")
    if phases("none") and game:
        issues.append("extra-none-request")
    if len(game)!=1:
        issues.append("none-request" if phases("none") else "missing-or-ambiguous-throw")
        return result
    g=game[0]
    ent=g["ent"]
    if not re.fullmatch(r"[1-9]\d{0,3}",ent) or not 1<=int(g["item"])<256 or \
       not 1<=int(g["model"])<256 or int(g["gen"])<1 or int(g["ogen"])<1:
        raise ValueError("invalid allocation or model")
    result["drop"]={k:g[k] for k in ("owner","ogen","tick","ent","gen","name","hand","wp","item",
                                    "model","class","world","clip","reserve","xyz")}
    if g["marked"]!="1" or g["linked"]!="1" or g["enabled"]=="0" or g["live"]!="0" or \
       g["name"].lower()!=name or g["class"].lower()!=classname or g["world"].lower()!=world or \
       g["hand"] not in ("left","right") or g["tick"]!=g["start"]:
        issues.append("unexpected-throw")
    if not (0<=int(g["clip"])<mag and int(g["reserve"])>=0 and lo<=int(g["reserve"])+int(g["clip"])<hi):
        issues.append("ammo-distribution")
    found=[d for d in deaths if d.get("source")=="animscripts/death" and d.get("owner")==g["owner"]
           and abs(int(d["tick"])+bench.BEGIN-int(g["tick"]))<=200]
    if len(found)!=1:
        issues.append("unpaired-death-script")
    listed=re.findall(r"(?m)^\s*"+ent+r":ET_ITEM\s+(\S+)",text)
    if not listed or any(k.lower()!=classname for k in listed):
        issues.append("missing-or-different-live-class")
    if phases("skip") or any(r["stage"]=="capture" and "reason" in r for r in renderer):
        issues.append("capture-refused")
    def key(r):
        return tuple(r[k] for k in ("tick","ent","item","model","marked","start","move","still"))
    servers={}
    for s in phases("server"):
        if s["ent"]!=ent:
            continue
        if s["visible"]!="1" or any(s[k]!=g[k] for k in ("item","marked","model")):
            issues.append("server-identity-or-visibility")
            continue
        if key(s) in servers and not same(s["xyz"],servers[key(s)]["xyz"]):
            issues.append("ambiguous-snapshot")
        servers[key(s)]=s
    if not servers:
        issues.append("no-admitted-snapshot")
    clients=[]
    for c in phases("client"):
        if c["ent"]!=ent:
            continue
        s=servers.get(key(c))
        if not s or not g["_line"]<s["_line"]<c["_line"] or not same(c["base"],s["xyz"]):
            issues.append("unpaired-client")
            continue
        if c["world"].lower()!=world or c["route"]!="weapon-drop" or c["submitted"]!="1" or int(c["handle"])<1:
            issues.append("model-or-client-submission")
            continue
        clients.append(c)
    if not clients:
        issues.append("no-matching-client-record")
    if not any(int(c["move"])==TR_GRAVITY and c["still"]=="0" and c["start"]==g["start"]
               and same(c["base"],g["xyz"]) for c in clients):
        issues.append("missing-flight")
    resting=[c for c in clients if c["move"]=="0" and c["still"]=="1"]
    if not resting:
        issues.append("missing-rest")
    else:
        result["rest"]=vector(resting[-1]["xyz"])
    result.update(snapshots=len(servers),client_frames=len(clients))
    surfaces=[]
    result["renderer_routes"]={}
    result["client_routes"]=sorted(set(c["route"] for c in phases("client") if c["ent"]==ent))
    for r in renderer:
        if r.get("stage")!="renderer" or r.get("ent")!=ent or r.get("serial")!=str(SERIAL):
            continue
        route=r.get("route","unknown")
        result["renderer_routes"][route]=result["renderer_routes"].get(route,0)+1
        if route!="surface":
            continue
        paired=[c for c in clients if c["_line"]<r["_line"] and c["frame"]==r["tick"] and
                c["handle"]==r["handle"] and same(c["xyz"],r["xyz"])]
        if not paired:
            issues.append("unpaired-renderer")
        elif r.get("default")!="0" or int(r["material"])<0 or r.get("shader","-")=="-":
            issues.append("missing-material")
        else:
            surfaces.append((paired[-1],r))
    result["material_receipts"]=len(surfaces)
    if not any(c["still"]=="1" for c,_ in surfaces):
        issues.append("no-resting-material")
    views=phases("view")
    result["near"]=int(near)
    if not near:
        if views:
            issues.append("unexpected-drop-camera")
    elif len(views)!=1 or views[0].get("ent")!=ent:
        issues.append("missing-or-duplicate-drop-camera")
    else:
        v=views[0]
        anchor=vector(v["target"])
        eye=vector(v["eye"])
        pitch=math.radians(65)
        expected=(anchor[0]+(28 if near==2 else 0),anchor[1]-64*math.cos(pitch),anchor[2]+64*math.sin(pitch))
        fov=vector(v["fov"],2)
        result["view"]=dict(target=anchor,eye=eye,fov=fov,angles=vector(v["angles"]),
                            tick=int(v["tick"]),frame=int(v["frame"]))
        if (math.dist(expected,eye)>.005 or vector(v["angles"])!=(65.,90.,0.)
            or not all(0.<a<180. for a in fov)
            or not any(c["frame"]==v["frame"] and c["tick"]==v["tick"] and
                       v["_line"]<c["_line"] and same(c["xyz"],v["target"]) for c in resting)
            or any(not same(c["xyz"],v["target"]) for c in resting)):
            issues.append("wrong-drop-camera")
        if not any(c["still"]=="1" and r.get("lod")=="0" and same(r["xyz"],v["target"])
                   and v["_line"]<c["_line"] and int(r["tick"])>=int(v["frame"]) for c,r in surfaces):
            issues.append("missing-near-lod")
    requests=phases("request")
    for mode in ("throw","ground","late"):
        label=f"abdrop_{ent}_{mode}"
        rel=f"screenshots/{label}.jpg"
        req=[r for r in requests if r.get("label")==label and r.get("ent")==ent]
        saved=[r for r in renderer if r.get("stage")=="capture" and r.get("path")==rel]
        if len(req)!=1 or len(saved)!=1 or req[0]["_line"]>=saved[0]["_line"]:
            issues.append(f"{mode}-request-or-receipt")
            continue
        receipt=saved[0]
        observed=[c for c in clients if req[0]["_line"]<c["_line"]<receipt["_line"]]
        if not observed:
            issues.append(f"{mode}-no-client-at-capture")
            continue
        c=observed[-1]
        if int(c["frame"])<int(req[0]["frame"]):
            issues.append(f"{mode}-stale-frame")
        if mode!="throw" and (c["still"]!="1" or max(vector(c["fade"],2))>.001):
            issues.append(f"{mode}-still-fading-or-moving")
        if (int(receipt["w"]),int(receipt["h"]))!=tuple(size):
            issues.append(f"{mode}-dimensions")
        try:
            sha=jpeg(main/rel,size)
        except (OSError,ValueError):
            issues.append(f"{mode}-jpeg")
            continue
        # Static materials are sampled less often than CG frames. Never
        # borrow an earlier surface or one printed after the JPEG receipt.
        in_frame=any(source is c and r["_line"]<receipt["_line"] for source,r in surfaces)
        result["shots"].append(dict(path=rel,frame=int(c["frame"]),tick=int(c["tick"]),
                                    sha256=sha,still=int(c["still"]),fade=vector(c["fade"],2),
                                    material_same_frame=in_frame))
    # A usercmd could produce a separate acquisition. Record an event, never infer one.
    if phases("event"):
        result["events"]=[{k:v for k,v in e.items() if not k.startswith("_")} for e in phases("event")]
    if pickup:
        observe_pickup(result,rows,renderer,clients,main,size,leader,text)
    elif any(phases(key) for key in ("walk","press","release","exchange","ready","equipped","summary")):
        issues.append("unexpected-use")
    result["issues"]=sorted(set(issues))
    result["complete"]=not issues
    return result

def options(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("port","game","out"):
        p.add_argument("--"+name,required=True,type=lambda s:Path(s).resolve())
    p.add_argument("--case",nargs="+",choices=CASES,default=list(CASES))
    p.add_argument("--resolution",type=bench.resolution,default=(960,540))
    p.add_argument("--timeout",type=int,default=300)
    p.add_argument("--source",default="unknown")
    view=p.add_mutually_exclusive_group()
    view.add_argument("--pickup",action="store_true",help="walk, aim, use once, release and select via usercmd")
    view.add_argument("--near",nargs="?",const=1,default=0,type=int,choices=(1,2),
                   help="observe a resting weapon directly (1) or shift the eye 28 units on X (2)")
    for name in ("software","visible","prepare-only"):
        p.add_argument("--"+name,action="store_true")
    args=p.parse_args(argv)
    if args.timeout<5 or len(set(args.case))!=len(args.case):
        p.error("choose unique cases and a timeout of at least five seconds")
    if any(args.out.is_relative_to(x) for x in (args.game,args.port)):
        p.error("use an output directory outside both installations")
    return argparse.Namespace(**vars(args),duration=(USE_DURATION if args.pickup else DURATION)-1000,warmup=1000,profile=0,
                              seed=2003,cap=60,commands="fixed",clock_offset=0)

def run(args):
    targets={case:args.out/f"{case}-{CASES[case][0]:02d}" for case in args.case}
    cmds={case:command(args,folder,case) for case,folder in targets.items()}
    if args.prepare_only:
        for cmd in cmds.values():
            print(subprocess.list2cmdline(cmd))
        return 0
    if os.name!="nt":
        raise RuntimeError("run the x86 port on Windows")
    before=bench.identify(args.port)
    pk3=bench.assets(args.game)
    if args.software and not (args.port/"opengl32.dll").is_file():
        raise ValueError("--software needs the runtime's opengl32.dll")
    args.out.mkdir(parents=True,exist_ok=False)
    report=dict(source=args.source,files=before,resolution=args.resolution,
                software=args.software,seed=args.seed,cases=[])
    for case,folder in targets.items():
        folder.mkdir()
        bench.install(folder/"main")
        names={p.name:bench.digest(p) for p in (folder/"main/maps").iterdir()}
        for name,digest in names.items():
            existing=args.port/"main/maps"/name
            if existing.exists() and bench.digest(existing)!=digest:
                raise ValueError("installed actor_benchmark differs from this generator")
        bench.store(folder/"launch.json",dict(command=cmds[case],maps=names))
        try:
            text=bench.execute(args,folder,cmds[case])
            rec=summarize(text,case,folder/"main",args.resolution,args.near,args.pickup)
        except (OSError,RuntimeError,ValueError,KeyError,AssertionError) as err:
            print(f"{case}: {err}",file=sys.stderr)
            rec=dict(case=case,complete=False,visual="NOT_TESTED",pickup="NOT_TESTED",issues=[type(err).__name__])
        report["cases"].append(rec)
        report["unchanged"]=before==bench.identify(args.port) and pk3==bench.assets(args.game)
        bench.store(args.out/"drops.json",report)
        print(case,rec["complete"],rec["issues"])
        if not report["unchanged"]:
            raise ValueError("modules or archives changed during capture")
    return 0 if all(r["complete"] for r in report["cases"]) else 1

if __name__=="__main__":
    sys.exit(run(options()))
