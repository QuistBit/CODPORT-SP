#!/usr/bin/env python3
"""Compare an ordinary Actor camera and a diagnostic resting-item camera, offline."""
import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import sys

import drop_capture as cap

def require(check, why):
    if not check:
        raise ValueError(why)

def load(root):
    data=json.loads((root/"drops.json").read_bytes())
    require(data.get("unchanged") is True,"modules or archives changed during capture")
    require(data.get("seed")==2003 and data["resolution"]==[960,540],"comparison needs 960x540, seed 2003")
    require({"WolfSP.exe","cgamex86.dll","qagamex86.dll","uix86.dll"}==set(data["files"]),
            "incomplete binary identity")
    ids=[row["case"] for row in data["cases"]]
    require(ids and len(ids)==len(set(ids)) and set(ids)<=set(cap.CASES),"unrecognized cases")
    return data,ids

def config(row):
    cmd=row["command"]
    require(cmd[-2:]==["+spmap","actor_benchmark"] and len(cmd)%3==0,"unexpected command")
    cfg={}
    for i in range(1,len(cmd)-2,3):
        prefix,k,v=cmd[i:i+3]
        require(prefix=="+set" and k not in cfg,"duplicate or malformed cvar")
        cfg[k]=v
    for key in ("fs_homepath","con_notifytime"):
        cfg.pop(key,None)
    cfg.setdefault("sv_fps","20")
    cfg.setdefault("sv_gscTickProfile","0")
    if "r_glDriver" in cfg:
        driver=PureWindowsPath(cfg["r_glDriver"])
        require(driver==PureWindowsPath(cmd[0]).with_name("opengl32.dll"),"external GL driver")
        cfg["r_glDriver"]=driver.name.lower()
    near=cfg.pop("ab_dropView","0")
    require(near in ("0","1","2"),"invalid camera mode")
    require(not any(k.lower() in ("cg_fov","r_highloddist","r_mediumloddist","r_lowloddist",
                                  "r_lodbias","r_cod1actorlod","r_cod1actorlodscale","r_lodviewdist") for k in cfg),
            "camera-only comparison excludes FOV and LOD overrides")
    return int(near),cfg

def evidence(root, case, near):
    folder=root/f"{case}-{cap.CASES[case][0]:02d}"
    start=json.loads((folder/"launch.json").read_bytes())
    actual,cfg=config(start)
    require(bool(actual)==near,"camera mode mismatch")
    main=folder/"main"
    for name in ("actor_benchmark.bsp","actor_benchmark.gsc"):
        require(hashlib.sha256((main/"maps"/name).read_bytes()).hexdigest()==start["maps"][name],"changed map")
    text=(main/"console.log").read_bytes().decode("latin1")
    gl=sorted({s for s in text.splitlines() if s.startswith(("GL_VENDOR:","GL_RENDERER:","GL_VERSION:"))})
    require(len(gl)==3,"missing or inconsistent GL identity")
    cfg["GL_identity"]=gl
    rec=cap.summarize(text,case,main,(960,540),actual)
    if near:
        require(rec["complete"] is True and not rec["issues"],"close observation incomplete: "+str(rec["issues"]))
    else:
        require(rec["issues"]==["no-resting-material"] and set(rec["renderer_routes"])=={"lod-culled"},
                "baseline needs the native distance rejection and no other failure")
    ent=rec["drop"]["ent"]
    raw=list(cap.parse(text,"[ABDrop] "))
    snaps={}
    for row in raw:
        if row.get("stage")!="server" or row.get("ent")!=ent:
            continue
        tick=int(row["tick"])
        packet=tuple(row[k] for k in ("item","model","marked","visible","start","move","still","xyz"))
        require(snaps.setdefault(tick,packet)==packet,"two different snapshots at the same tick")
    handles=sorted({int(r["handle"]) for r in raw if r.get("stage")=="client" and r.get("ent")==ent})
    require(len(handles)==1 and handles[0]>0,"unstable registrations")
    simulation=tuple(row for row in text.splitlines() if re.match(
        r"^\[ActorBench\] (?:sample|actions|witnesses|leader) ",row))
    require(simulation,"no benchmark receipts")
    return rec,cfg,start["maps"],simulation,handles,snaps

def compare(ordinary, near):
    data,ids=load(ordinary)
    newer,keys=load(near)
    require(set(ids)==set(keys) and data["software"]==newer["software"],"incompatible runs")
    different=sorted(k for k in data["files"] if data["files"][k]!=newer["files"][k])
    out=dict(different_modules=different,identical_modules=not different,
             visual="NOT_TESTED",pickup="NOT_TESTED",cases=[])
    for case in sorted(ids):
        a,b=(evidence(path,case,view) for path,view in ((ordinary,False),(near,True)))
        for k,what in enumerate(("options","map digests","simulation","model handle"),1):
            require(a[k]==b[k],case+" changed "+what)
        for key in ("drop","rest","client_routes","npc_fire","damage_hit"):
            require(a[0][key]==b[0][key],case+" changed "+key)
        overlap=sorted(a[5].keys() & b[5].keys())
        require(all(a[5][tick]==b[5][tick] for tick in overlap),case+" changed snapshot")
        flight=sum(a[5][tick][5]==str(cap.TR_GRAVITY) for tick in overlap)
        rest=sum(a[5][tick][6]=="1" for tick in overlap)
        require(flight and rest,case+" missing shared flight or rest tick")
        out["cases"].append(dict(case=case,near=b[0]["near"],actor_state_records=len(a[3]),same_model_handle=a[4][0],
                                 common_ticks=len(overlap),flight_ticks=flight,rest_ticks=rest,
                                 game_throw=a[0]["drop"],ground=a[0]["rest"],camera=b[0]["view"],
                                 material_receipts=b[0]["material_receipts"]))
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ordinary",type=Path)
    p.add_argument("near",type=Path)
    args=p.parse_args()
    result=compare(args.ordinary,args.near)
    print(json.dumps(result,indent=2))
    sys.exit(0 if result["identical_modules"] else 2)
