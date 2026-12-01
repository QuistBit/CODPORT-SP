"""Relink a single observed tr_main.obj on the existing 0/1 fixed-view host."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess

def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("source",type=Path);ap.add_argument("dest",type=Path)
    args=ap.parse_args();src=args.source.resolve();dst=args.dest.resolve();here=Path(__file__).resolve().parent
    dst.mkdir(exist_ok=False,parents=True)
    for name in ["src","input","training-r57-accept"]:shutil.copytree(src/name,dst/name)
    fe=dst/"src/renderer/tr_cod1_turret_actor_frontend.inc"
    s=fe.read_text(encoding="utf8")
    s=once(s,"static void QA_RunActorSurfaces(",(here/"ordinary-witness.inc").read_text()+"\nstatic void QA_RunActorSurfaces(")
    s=once(s,"    if(!tr.viewParms.isPortal && LODQA_On()) QA_CountGeometry","    QA_RecordPublishedGeometry(snapshot);\n    if(!tr.viewParms.isPortal && LODQA_On()) QA_CountGeometry")
    fe.write_text(s,encoding="utf8")
    for tool,rsp,items in [
        ("cl","tr_main",["src/renderer/tr_main.c","tr_main.obj"]),
        ("lib","renderer",["renderer.lib","tr_main.obj"]),
        ("link","wolf",["renderer.lib","input/WolfSP.exe","wolf.map"])]:
        code=(src/(rsp+".rsp")).read_text(encoding="utf-16")
        for name in items:code=once(code,str(src/name),str(dst/name))
        path=dst/(rsp+".rsp");path.write_text(code,encoding="utf-16")
        with (dst/(rsp+".log")).open("w") as log:subprocess.run([tool,"@"+str(path)],cwd=dst,stdout=log,stderr=subprocess.STDOUT,check=True)
    receipt=json.loads((src/"receipt.json").read_bytes())
    receipt["fixed_observer"]=receipt["modules"]["WolfSP.exe"]
    receipt["modules"]["WolfSP.exe"]=hashlib.sha256((dst/"input/WolfSP.exe").read_bytes()).hexdigest()
    receipt["ordinary_witness"]="CODPORT_COMPACT_ORDINARY; r_privateLodCapture=0, r_privateLodCount=-1; nonempty CODPORT_LOD_SCENE"
    (dst/"receipt.json").write_text(json.dumps(receipt,indent=2))
    print(receipt["modules"])
