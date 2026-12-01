"""Relink a private V2 Stage 6 observer using its recorded historical per-TU source/flags."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

COMMON = "src/qcommon/common.c"
SERVER = "src/server/sv_main.c"
TICKS = "src/server/sv_tick_profile.inc"
RECORDER = "src/win32/actor_owner_observer.c"

REFERENCE_V2_SOURCE = {
    "src/qcommon/common.c": "c576dd371c5d59643c4f2fe87d858b36212e9bcff2098e1037739d9a90f4c336",
    "src/server/sv_main.c": "96b919dae7da26ae73ffc1edb5f9a5f1e9d661fe73bbf2b55164c56058db32bc",
    "src/server/sv_tick_profile.inc": "cd39d3822dc2800811bcf1479d886e6f0a4b35e78ee5f1839b1890a365e73375",
    "src/win32/actor_owner_observer.c": "162d3d214a71ef6897fef94a00dcaeb5a13538ed41cd158feb282cafe4418564"
}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def args(p):
    txt=p.read_text(encoding="utf-16")
    f=ctypes.windll.shell32.CommandLineToArgvW
    f.argtypes=(ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_int));f.restype=ctypes.POINTER(ctypes.c_wchar_p)
    count=ctypes.c_int()
    ptr=f(txt,ctypes.byref(count))
    try:return [ptr[j] for j in range(count.value)]
    finally:ctypes.windll.kernel32.LocalFree(ctypes.cast(ptr,ctypes.c_void_p))

def run(exe,job,items,out):
    rsp=out/(job+".rsp");rsp.write_text(subprocess.list2cmdline(items),encoding="utf-16")
    with (out/(job+".log")).open("wb") as log:
        subprocess.run([exe,"@"+str(rsp)],cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("v2",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();v=a.v2.resolve();o=a.out.resolve();o.mkdir(exist_ok=False,parents=True)
    base=json.loads((v/"receipt.json").read_text())
    assert base["qpc_format_version"]==2
    for name,h in base["modules"].items():assert sha(v/"input"/name)==h
    patched=o/"patched"
    sources={}
    for name in (COMMON,SERVER,TICKS,RECORDER):
        src=v/"patched"/name;dest=patched/name
        assert hashlib.sha256(src.read_bytes().replace(b"\r\n",b"\n")).hexdigest()==REFERENCE_V2_SOURCE[name],name
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
        sources[name]={"v2":sha(src)}
    patch = Path(__file__).with_name("route_v3.patch")
    # Run outside the caller's worktree, even when their private build lives
    # under a real checkout. The patch must affect only these four private files.
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(patched.parent))
    subprocess.run(["git","apply","--unidiff-zero","--check",str(patch)],cwd=patched,env=env,check=True)
    subprocess.run(["git","apply","--unidiff-zero",str(patch)],cwd=patched,env=env,check=True)
    for name in sources:sources[name]["v3"]=sha(patched/name)
    for job,rel in [("common",COMMON),("sv_main",SERVER),("recorder",RECORDER)]:
        flags=args(v/(job+".rsp"))
        obj="actor_owner_observer.obj" if job=="recorder" else job+".obj"
        old=v/"patched"/rel if job=="recorder" else v/"units"/job/rel
        if job=="recorder":new=patched/rel
        else:
            stage=o/"units"/job
            shutil.copytree(v/"units"/job,stage)
            new=stage/rel
            assert sha(new)==sources[rel]["v2"]
            shutil.copyfile(patched/rel,new)
            if job=="sv_main":
                assert sha(stage/TICKS)==sources[TICKS]["v2"];shutil.copyfile(patched/TICKS,stage/TICKS)
        for old_arg,new_arg in [(str(old),str(new)),("/Fo"+str(v/obj),"/Fo"+str(o/obj))]:
            assert flags.count(old_arg)==1,(job,old_arg)
            flags[flags.index(old_arg)]=new_arg
        run("cl",job,flags,o)
    (o/"input").mkdir()
    flags=args(v/"wolf.rsp")
    for old,new in [(str(v/name),str(o/name)) for name in ("common.obj","sv_main.obj","actor_owner_observer.obj")]+[
        ("/OUT:"+str(v/"input/WolfSP.exe"),"/OUT:"+str(o/"input/WolfSP.exe")),
        ("/MAP:"+str(v/"wolf.map"),"/MAP:"+str(o/"wolf.map"))]:
        assert flags.count(old)==1,old
        flags[flags.index(old)]=new
    run("link","wolf",flags,o)
    for name in base["modules"]:
        if name!="WolfSP.exe":shutil.copyfile(v/"input"/name,o/"input"/name)
    state=o/"training-r57-accept/state";state.mkdir(parents=True)
    for name in ("state.json","game.map"):shutil.copyfile(v/"training-r57-accept/state"/name,state/name)
    output={n:sha(o/"input"/n) for n in base["modules"]}
    assert output["WolfSP.exe"]!=base["modules"]["WolfSP.exe"] and all(
        output[n]==h for n,h in base["modules"].items() if n!="WolfSP.exe")
    mapdata=(o/"wolf.map").read_text(encoding="latin1");assert re.search(r"\s_ActorTrace\s",mapdata)
    receipt={"qpc_format_version":3,"v2_receipt_sha256":sha(v/"receipt.json"),"v2_modules":base["modules"],
             "modules":output,"source":sources,"compiler_input":{n:sha(o/(n+".rsp")) for n in ["common","sv_main","recorder","wolf"]},
             "untouched_v2_objects":{n:sha(v/n) for n in ["renderer.lib","win_wndproc.obj","sv_init.obj"]},
             "marker_args":{"28":"logical SV time of completed due step","29":{"1":"here.","2":"got2carbine"}}}
    receipt["overlay_sha256"] = sha(patch)
    (o/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(output,indent=2))
if __name__=="__main__":
    main()
