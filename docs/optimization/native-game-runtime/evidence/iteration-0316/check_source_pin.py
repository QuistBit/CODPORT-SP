"""Test the published SourcePose projection without fabricating a phase owner."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import source_pose_sources as proposal

ROOT=proposal.ROOT
BASE=ROOT/"build/native-game-runtime"
FIXTURE=BASE/"iteration-0304/plain-final"
sys.path.insert(0,str(proposal.DOCS/"iteration-0308"))
from build_candidate import msvc_environment

spec=importlib.util.spec_from_file_location("e0305_resources",proposal.DOCS/"iteration-0303/run_source_query.py")
resources=importlib.util.module_from_spec(spec)
spec.loader.exec_module(resources)
sig=resources.prior.cache.abi.function


def write(path,text):
    path.write_text(text,encoding="utf-8",newline="\n")


def pin(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main",required=True,type=Path)
    parser.add_argument("--build-dir",required=True,type=Path)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    path=args.build_dir.resolve()
    assert path.is_relative_to(BASE)
    path.mkdir()
    for source in FIXTURE.glob("*.inc"):
        shutil.copyfile(source,path/source.name)

    selected=proposal.all_sources()
    for name in ("g_cod1_spatial_borrow.h","cod1_gsc/gsc_spatial_borrow.h"):
        header=path/name
        header.parent.mkdir(exist_ok=True)
        write(header,selected["src/game/"+name])
    generated=path/"source_pose_actual.inc"
    includes=generated.read_text(encoding="utf-8").split("static int ",1)[0]
    extra=["ActorSourcePoseCollectRead","ActorSourcePoseCollect","ActorSourcePoseSelectionRead","ActorSourcePoseSelection"]
    bodies=[sig(selected[proposal.SOURCE],"static int "+name+"(") for name in extra]
    write(generated,includes+"\n".join(bodies)+"\n")

    layout=selected[proposal.LAYOUT].split("typedef struct {",1)[1].split("} C1ActorPoseRead;",1)[0]
    predicate=sig(selected[proposal.POSE],"static int ActorPoseReadSourceCurrent(")
    private_header=path/"source_pin.inc"
    write(private_header,'#include "g_cod1_spatial_borrow.h"\n#define C1ActorPoseRead C1ActorPoseRead316\n'
                  +"typedef struct {"+layout+"} C1ActorPoseRead;\n"+predicate+"\n#undef C1ActorPoseRead\n")
    program=(Path(__file__).parent/"source_pin_test.c").resolve()
    exe=path/"source-pin.exe"
    dependencies=path/"dependencies.json"
    msvc_environment()
    cmd=["cl","/nologo","/std:c11","/Od","/Gy","/MT","/fp:precise","/D_CRT_SECURE_NO_WARNINGS",
         "/DLP_PROPOSED=1","/DQUERY_CONTEXT_CANDIDATE=1","/DCOD1_GSC_TEST_WIP=1","/DCOD1_TOWER_GREETING",
         *("/I"+str(d) for d in (path,ROOT/"src/game/cod1_gsc",ROOT/"src/game/gsc_host",
                                 ROOT/"src/qcommon",ROOT/"src/game")),
         str(program),"/sourceDependencies",str(dependencies),"/Fe:"+str(exe),
         "/link","/OPT:REF","/STACK:8388608","/INCREMENTAL:NO"]
    if args.asan:
        cmd.insert(1,"/fsanitize=address")
    build=subprocess.run(cmd,cwd=path,capture_output=True)
    (path/"compile.log").write_bytes(build.stdout+build.stderr)
    build.check_returncode()
    if args.asan:
        runtime=Path(shutil.which("cl")).parent/"clang_rt.asan_dynamic-i386.dll"
        shutil.copyfile(runtime,path/runtime.name)
    report=dict(asan=args.asan,binary=pin(exe), inputs={
        p.name:pin(p) for p in (generated,private_header,program)},resource_inputs=[])
    dep_map=json.loads(dependencies.read_text(encoding="utf-8-sig"))["Data"]
    canonical=lambda p: str(Path(p).resolve()).casefold()
    assert canonical(dep_map["Source"])==canonical(program)
    assert all(canonical(p) in {canonical(x) for x in dep_map["Includes"]} for p in (generated,private_header))
    with resources.assets(args.main,path,report) as inputs:
        run=subprocess.run([exe],cwd=inputs,capture_output=True)
    (path/"stdout.log").write_bytes(run.stdout)
    (path/"stderr.log").write_bytes(run.stderr)
    run.check_returncode()
    assert not run.stderr and b"SOURCE_PIN_RESULT" in run.stdout
    report["stdout"]=run.stdout.decode().strip()
    write(path/"report.json",json.dumps(report,indent=2)+"\n")
    print(report["stdout"])


if __name__=="__main__":
    main()
