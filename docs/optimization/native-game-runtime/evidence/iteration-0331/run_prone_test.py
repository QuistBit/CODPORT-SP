"""Run exact candidate Core and ActorProneApply with the pinned phase fixture."""
import argparse
from pathlib import Path
import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import types
import zipfile

ROOT=Path.cwd()
WORK=Path(__file__).resolve().parent
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
BASE=ROOT/"build/native-game-runtime/iteration-0301/candidate-final"
sys.path.insert(0,str(ROOT/"tools/tests"))
from run_actor_look_phase_test import base as phase_base
from native_game_eye_face_assets import prepare_assets
from native_game_setanim_assets import archive_receipt,PIN

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--main",type=Path,required=True)
parser.add_argument("--asan",action="store_true")
args=parser.parse_args()
out=args.out.resolve()
assert out.parent==WORK and not out.exists()
out.mkdir()
old=json.loads((BASE/"report.json").read_bytes())
assert old["status"]=="PASS"
for path in BASE.glob("*.inc"):
    shutil.copyfile(path,out/path.name)
config=runpy.run_path(str(WORK/"build_prone_command.py"))
candidate=config["all_sources"]()
function=phase_base.base.function


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


core=candidate[config["CORE"]]
p=out/"setanim_ActorGenericTransactionCore.inc"
f=function(core,"static int ActorGenericTransactionCore(")
p.write_text(f+"\n",encoding="utf-8")
g=function(core,"static int ActorGenericTransaction(")
(out/"setanim_ActorGenericTransaction.inc").write_text(g+"\n",encoding="utf-8")
p=out/"phase_fixture.inc"
text=p.read_text()
a='int(*mutate)(C1GARecord*,void*),void *user){int ok;SAD_ENTER(SAD_RESIDUAL);'
b='ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user);'
assert text.count(a)==text.count(b)==1
p.write_text(text.replace(a,a.replace("void *user)","void *user,int vmAnimationCommand)")).replace(b,b.replace("mutate,user);","mutate,user,vmAnimationCommand);")),encoding="utf-8")
prone=candidate[config["PRONE"]]
p=out/"prone_apply_actual.inc"
typedef=prone[prone.index("typedef struct {c1apr14State_t"):prone.index("static void ActorProneRead")]
apply=function(prone,"static int ActorProneApply(")
p.write_text('#include "bg_cod1_active_prone14.h"\n'+typedef+apply+"\n",encoding="utf-8")
os.environ["CODPORT_PROPOSAL_ROOT"]=str(ROOT)
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:{})
runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"))["msvc_environment"]()
cmd=old["steps"][0]["command"]
source=WORK/"prone_command_test.c"
patched=["cl.exe"]
for i,item in enumerate(cmd[1:],1):
    if item.endswith("phase_operation_test.c"):
        patched.append(str(source))
    elif item.startswith("/Fe:"):
        patched.append("/Fe:"+str(out/"prone.exe"))
    else:
        patched.append(item.replace(str(BASE),str(out)))
if args.asan:
    patched[1:1]=["/fsanitize=address","/Zi"]
comp=subprocess.run(patched,cwd=out,capture_output=True)
(out/"compile.log").write_bytes(comp.stdout+comp.stderr)
if comp.returncode:
    raise SystemExit(comp.returncode)
report=dict(status="running",asan=args.asan,source_bodies=dict(core=digest(f),transaction=digest(g),prone_apply=digest(apply)),
            prepared_phase_fixture_sha256=digest((BASE/"phase_fixture.inc").read_text(encoding="utf-8")),resource_inputs=[])
with prepare_assets(args.main,out,report) as inputs:
    clips={"xanim/prone_painb_holdhead":280,"xanim/prone_shootfeet_straight45up":282,"xanim/prone_shootfeet_straight45down":284}
    archive_pins={x["name"]:x for x in json.loads(PIN.read_text())["original_pk3"]}
    read={}
    for archive in sorted(args.main.glob("pak*.pk3"),reverse=True):
        if not clips:break
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                key=name.casefold()
                if key not in clips:continue
                blob=z.read(name)
                local=f"prone-{clips.pop(key)}.clip"
                (inputs/local).write_bytes(blob)
                read[local]=dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
                                 **archive_receipt(archive,archive_pins))
    assert not clips
    report["prone_clips"]=read
    result=subprocess.run([out/"prone.exe"],cwd=inputs,capture_output=True)
    (out/"run.log").write_bytes(result.stdout+result.stderr)
    report["exit_code"]=result.returncode
    report["output"]=result.stdout.decode(errors="replace").strip()
    if result.returncode:
        report["status"]="failed"
        (out/"prone-result.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        raise SystemExit(result.returncode)
assert report["output"].startswith("PRONE_COMMAND_RESULT cases=12")
report["status"]="passed"
(out/"prone-result.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(report["output"])
