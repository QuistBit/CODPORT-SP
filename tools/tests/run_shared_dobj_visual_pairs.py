"""Replay archived pose pairs against native CGAME with locally installed original assets."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile
import sys
import struct

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from build_windows import run

def arguments(path):
    return [x.replace('"','') for x in re.findall(r'(?:[^"\s]+|"[^"]*")+',path.read_text(encoding="utf-16"))]

def build(out, production):
    inputs=out/"inputs"
    shutil.copytree(production/"obj/inputs/src",inputs/"src")
    unit="src/cgame/cg_ents.c"
    source=inputs/unit
    with source.open("ab") as dst:
        dst.write(('\n#include "'+Path(__file__).with_name("shared_dobj_visual_pairs.inc").as_posix()+'"\n').encode("utf-8"))
    target=json.loads((ROOT/"tools/windows-x86.json").read_text())["cgame"]
    group,=[g for g in target["compile"] if unit in g["sources"]]
    headers=json.loads((ROOT/"tools/windows-headers.json").read_text()).get(group.get("headers"),{})
    for header,name in headers.items():
        shutil.copyfile(ROOT/name,inputs/header)
    flags=["/I"+str(inputs/x[2:]) if x.startswith("/I") else x for x in group["flags"]]
    run("cl.exe",flags+["/I"+str(inputs/"src/cgame"),str(source)],out,"pairs-compile")
    raw=arguments(production/"obj/cgame/link.rsp")
    excluded=("/out:","/map:","/pdb:","/implib:","/def:","/subsystem:","/entry:")
    flags=[x for x in raw if x.lower()!="/dll" and not x.lower().startswith(excluded)]
    flags=[str(out/"cg_ents.obj") if Path(x).name=="cg_ents.obj" else x for x in flags]
    exe=out/"pose-pairs.exe"
    run("link.exe",flags+["/SUBSYSTEM:CONSOLE","/STACK:16777216","/OUT:"+str(exe)],out,"pairs-link")
    return exe

AVERY_INPUTS={
    "producer-second-ASAN/actual-avery-face-wires.bin":"0fb47e14eeb4d34b54f3417e6a0dfc01d917add1c19cb51c9c37edde38e5a8d0",
    "producer-second-ASAN/actual-avery-face-tags.bin":"e31e86d07579769e824a6d8f3be6a4991e41cdbf587dbb1835859ffef1051cc7",
    "consumer-second-ASAN/joined-native-goldens.bin":"4181541c20c797526a761c66d3de25151e2d6f2570b74f32a4907f8175bac45d",
}

def replay(out,exe,main,pairs,avery,mounted):
    if hashlib.sha256(pairs.read_bytes()).hexdigest()!="b85168b96520858c9168e0ef8ab430f7691a300ada8072ad39d13fab822cbe9d":
        raise ValueError("Unexpected archived 723I input")
    placement=ROOT/"docs/optimization/evidence/native-actor-runtime/stage-4/presentation/retail-placement.json"
    observations=json.loads(placement.read_bytes())
    with (out/"retail-placement.bin").open("wb") as dest:
        for c in observations["cases"]:
            dest.write(struct.pack("<19f",*c["a"],*c["b"],c["fraction"],*c["placement"]))
    paths=sorted(main.glob("*.pk3"))
    archives=[zipfile.ZipFile(p) for p in paths]
    try:
        files={}
        for archive in archives:
            files.update({n.lower():(archive,n) for n in archive.namelist()})
        command=[str(exe),str(pairs)]
        if avery:
            for name,digest in AVERY_INPUTS.items():
                path=avery.resolve()/name
                if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
                    raise ValueError(f"Unexpected R237 capture: {name}")
                command.append(str(path))
        if mounted:
            path=mounted.resolve()/"look-CG-renderer-first/goldens.bin"
            if hashlib.sha256(path.read_bytes()).hexdigest()!="ae7e56a76ca89fd9ec0f9cb78c06ae1ae785bbf0806f6cb7a502212bf2c89ab7":
                raise ValueError("Unexpected R232 mounted Look capture")
            if not avery:
                command.extend(["-"]*3)
            command.append(str(path))
            path=mounted.resolve()/"unmounted-CG-renderer-fenced/goldens.bin"
            if hashlib.sha256(path.read_bytes()).hexdigest()!="6cfae39283c897d210c060a89ed2b193b19a229ce1cf127359385cf6c7140d1d":
                raise ValueError("Unexpected R232 unmounted Look capture")
            command.append(str(path))
        proc=subprocess.Popen(command,cwd=out,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,text=True)
        try:
            for line in proc.stdout:
                if not line.startswith("asset "):
                    print(line.rstrip(),flush=True)
                    continue
                name=line[6:].strip()
                lower=name.lower()
                if not re.fullmatch(r"(?:(?:xanim|xmodel|xmodelparts)/[a-z0-9_.-]+|localizedstrings/english/[a-z0-9_.-]+)",lower):
                    raise ValueError(name)
                if lower in files:
                    archive,actual=files[lower];data=archive.read(actual);path=out/name
                    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
                proc.stdin.write("\n");proc.stdin.flush()
            if proc.wait()!=0:
                raise RuntimeError("Native CGAME replay failed")
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
    finally:
        for archive in archives:archive.close()

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production",type=Path,required=True,help="Current x86 build directory with cgame objects")
    parser.add_argument("--main",type=Path,required=True,help="Original main directory containing PK3s")
    parser.add_argument("--pairs",type=Path,required=True,help="Archived 723I pairs.bin")
    parser.add_argument("--avery-archive",type=Path,help="Optional R237 directory containing both producer and native consumer captures")
    parser.add_argument("--mounted-archive",type=Path,help="Optional R232 directory containing both original mounted and unmounted renderer captures")
    parser.add_argument("--scratch",type=Path,help="Optional empty directory to retain build logs locally")
    args=parser.parse_args()
    if args.scratch:
        work=args.scratch.resolve();work.mkdir(exist_ok=False)
        replay(work,build(work,args.production.resolve()),args.main.resolve(),args.pairs.resolve(),args.avery_archive,args.mounted_archive)
    else:
        with tempfile.TemporaryDirectory() as directory:
            work=Path(directory)
            replay(work,build(work,args.production.resolve()),args.main.resolve(),args.pairs.resolve(),args.avery_archive,args.mounted_archive)

