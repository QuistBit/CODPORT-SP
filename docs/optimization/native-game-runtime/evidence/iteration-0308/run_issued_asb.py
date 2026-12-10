"""Compose the issued native spatial request with the saved real-resource ASB fixture."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

from build_candidate import msvc_environment
import run_pose_phase as phase

ROOT = phase.ROOT
BASE = ROOT / "build/native-game-runtime"
FIXTURE = BASE / "iteration-0304/plain-final"
HOST = "src/game/gsc_host/"
replace = phase.change


def load_resource_driver():
    path = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0304/run_asb_query.py"
    spec = importlib.util.spec_from_file_location("e0306_asb", path)
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    return driver.prior.prior


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def body(text, name, prefix="static int "):
    return phase.definition(text, prefix + name + "(")


def replace_body(text, name, proposed, prefix="static int "):
    return replace(text, body(text, name, prefix), body(proposed, name, prefix))


def actor_fixture(directory, tests):
    for path in FIXTURE.glob("*.inc"):
        text = path.read_text(encoding="utf-8")
        text = text.replace((ROOT / (HOST + "g_cod1_actor_pose_read.h")).as_posix(),
                            (directory / (HOST + "g_cod1_actor_pose_read.h")).as_posix())
        write(tests / path.name, text)
    for name in (HOST + "g_cod1_actor_pose_read.h", HOST + "g_cod1_actor_pose_read.inc"):
        write(directory / name, phase.files[name])
    shutil.copy2(ROOT / "src/game/g_cod1_actor_read_phase.h", directory / "src/game")
    file = tests / "eye_face_setanim.inc"
    text = file.read_text(encoding="utf-8")
    keep = []
    for line in text.splitlines(keepends=True):
        if line.startswith('#include "') and line.rstrip().endswith('/gsc_animation_catalog.inc"'):
            continue
        if line.startswith(("int MapCommandSessionTake(", "int R243CommandSessionTake(")):
            keep.append(line.split("{", 1)[0].rstrip() + ";\n")
        else:
            keep.append(line)
    write(file, "".join(keep))
    file = tests / "query_context_actual.inc"
    text = file.read_text(encoding="utf-8")
    # Keep only unused historical fixture state for compiling its helpers.
    # No Session body or phase producer is supplied by the Actor resource unit.
    write(file, text[:text.index("int gsc_session_r237_frame_buckets_selected(")])
    file = tests / "eye_face_frame.inc"
    write(file, file.read_text(encoding="utf-8").split('#include "' +
          (ROOT / (HOST + "g_cod1_actor_pose_read.inc")).as_posix())[0])
    file = tests / "eye_head_face_fixture.inc"
    phase.rewrite(file, [('#include "asb_actual.inc"',
         '#include "../src/game/gsc_host/g_cod1_actor_pose_read.inc"\n#include "asb_actual.inc"')])
    file = tests / "source_support.inc"
    text = file.read_text(encoding="utf-8")
    write(file, text[:text.index("static void SourceWorld(")])
    file = tests / "asb_actual.inc"
    text = file.read_text(encoding="utf-8")
    source = phase.files[HOST + "g_cod1_actor_face_frame.inc"]
    prefix = "static C1FaceFrameCall *"
    original = body(text, "ActorFaceFrameRead", prefix)
    patch = "\n".join(body(source, name, prefix)
                      for name in ("ActorFaceFrameBorrow", "ActorFaceFrameRead", "ActorFaceFrameReadPose"))
    text = replace(text, original, patch)
    write(file, replace_body(text, "ActorScriptedSampleFullRead",
                             phase.files[HOST + "g_cod1_actor_scripted_frame.inc"]))
    file = tests / "eye_face_eye.inc"
    source = phase.files[HOST + "g_cod1_actor_look_host.inc"]
    text = file.read_text(encoding="utf-8")
    old = "typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeSnapshot;"
    start, end = source.index("typedef struct {\n cod1ActorRecord_t actor;gentity_t body;"), source.index("static int ActorEyeSnapshots(")
    completion = source.index("static int ActorEyeComplete(", start)
    phase.rewrite(tests / "eye_face_look_layout.inc", [(old, source[start:completion])])
    text = replace(text, "static int ActorEyeSnapshots(", source[completion:end] + "static int ActorEyeSnapshots(")
    for name in ("ActorEyeInvoke", "ActorLookPrepareQuery"):
        text = replace_body(text, name, source)
    write(file, text)
    write(tests / "matrix_actor.c", """
#define COD1_GSC_TEST_WIP 1
#define COD1_TOWER_GREETING 1
#define R243ActorFloatExactCallCurrent MatrixUnusedActorFloatExactCallCurrent
#define R243ActorFloatNativeBuffersCurrent MatrixUnusedActorFloatNativeBuffersCurrent
#define R243ActorFloatValidationRefCurrent MatrixUnusedActorFloatValidationRefCurrent
#define R243ActorFloatSessionHostTimeCurrent MatrixUnusedActorFloatSessionHostTimeCurrent
#include "source_support.inc"
static unsigned matrixCalls;
static float matrixExpected[16];
static C1FaceFrame savedFrame;
static uint64_t savedGraph;
void actor_matrix_prepare(int origin,GscEntityExecutionCertificate*certificate){
 static int loaded;
 C1GARecord*r;C1FaceFrame*f;cod1ActorLease_t lease;
 if(!loaded){SourceAssets();loaded=1;}
 EFWorld(1);r=cod1GenericActors;f=cod1FaceFrames;
 CHECK(C1AGT14_Clear(cod1GenericDefinitions,r->nodes,C1GA_COUNT,0,0));
 CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,1647,1,0,1,0));
 r->nodes[1647].phase=.25f;ActorXAnimRetire(0);r->revision++;r->tick=origin+1;
 f->selected=f->scripted=f->done=1;f->tick=r->tick;f->gameFrame=600;f->frame=8;
 cod1LocoResources.root=ActorGenericOrdinal("walk_and_run_loops");
 cod1LocoResources.transitionRoot=ActorGenericOrdinal("crouch2crouchrun");
 level.time=r->tick;level.previousTime=r->tick-50;level.framenum=600;
 CHECK(ActorScriptedReady(77)&&ActorSourcePoseSelection(r)==0&&ActorFaceFrameClosure(r));
 CHECK(EFQuery(0,1)&&efMatrixValid);
 memcpy(matrixExpected,efMatrix,sizeof(matrixExpected));ActorFaceTagReset();
 memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));matrixCalls=0;
 CHECK(ActorGoalLease(&cod1Actors[0].owner,&lease));certificate->owner=lease.entity;certificate->serial=lease.serial;
}
void actor_matrix_seal(uint64_t runtime,int scenario){
 cod1GenericActors[0].runtime=runtime;cod1FaceFrames[0].runtime=runtime;
 if(scenario==4)cod1FaceFrames[0].done=0;
 savedFrame=cod1FaceFrames[0];savedGraph=EFWorldState();
}
int actor_matrix_probe(const GscSpatialNativeRequest*q,GscSpatialNativeResult*out,char*e,size_t size,int(*f)(void*),void*x,int scenario){
 GscSpatialNativeResult before=*out;
 int ok;
 efMatrixValid=0;memset(&efFacts,0,sizeof(efFacts));
 ok=ActorEyeInvoke(NULL,q,out,e,size,f,x);
 ++matrixCalls;
 CHECK(!actorFaceActive45&&!cod1FaceFrameOperation&&!cod1ActorLookOperation.readStage);
 CHECK(EFWorldState()==savedGraph&&!memcmp(&savedFrame,cod1FaceFrames,sizeof(savedFrame)));
 if(scenario==4){
  CHECK(!ok&&!cod1ActorEyes[0].valid&&!memcmp(&before,out,sizeof(before))&&!efFacts.faceCalls);
  return 0;
 }
 CHECK(ok&&out->kind==GSC_SPATIAL_RESULT_VECTOR&&!memcmp(out->vector,matrixExpected+12,12));
 if(matrixCalls==1){
  CHECK(efFacts.faceCalls==1&&efMatrixValid&&!memcmp(efMatrix,matrixExpected,64));
  CHECK(!cod1ActorEyes[0].valid);
 }else{
  CHECK(matrixCalls==2&&scenario==1&&cod1ActorEyes[0].valid&&!efFacts.faceCalls&&!efMatrixValid);
 }
 return 1;
}
void actor_matrix_retire_resources(void){++cod1ScriptedResources.revision;}
void actor_matrix_check(int scenario){
 CHECK(matrixCalls==(scenario==1?2:1));
 CHECK(cod1ActorEyes[0].valid==(scenario==1));
 if(scenario==1)CHECK(!memcmp(cod1ActorEyes[0].origin,matrixExpected+12,12));
}
void actor_matrix_cleanup(void){
 ActorFaceFrameWorkspaceClear();ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);
 C1AFU14_Free(&efBank);C1ASB14_Free(&cod1ScriptedResources.bank);
 C1AR14_Free(sourceRoot);C1AB14_Free(sourceBody);memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));
 for(unsigned i=0;i<5;i++)C1AR14_Free(saRoots[i]);
 free(saATR);CHECK(!efLive);
}
""")


def session_fixture(directory, tests):
    shutil.copytree(ROOT / "src/game/cod1_gsc", directory / "src/game/cod1_gsc")
    shutil.copytree(ROOT / "src/qcommon", directory / "src/qcommon")
    for path in (ROOT / "src/game").glob("*.h"):
        shutil.copy2(path, directory / "src/game" / path.name)
    for name, text in phase.files.items():
        write(directory / name, text)
    # E0310 phase runner's generated VM/Session inputs are already copied and
    # exercised in plain and ASan, with exact hashes in their receipts.
    phase_build = BASE / "iteration-0308/phase-plain-v2"
    assert (phase_build / "receipt.json").is_file()
    target = directory / "tools/tests"
    shutil.copytree(phase_build / "tools/tests", target)
    rel = "src/game/gsc_host/bridge_component.inc"
    shutil.copy2(phase_build / rel, directory / rel)
    phase.rewrite(directory / rel, [("level_locals_t level;", ""),
        ("uint64_t G_Cod1EntityMapEpoch(void){return bridgeEpoch;}", ""),
        ("assert(!gscTestSpatialActive);memset(&level,0,sizeof(level));", "assert(!gscTestSpatialActive);")])
    file = target / "actor_main_owned_test.c"
    text = file.read_text(encoding="utf-8")
    text = text[:text.index("int main(void){")] + """
int main(void){
 int stack,owned,scenario,cases=0;
 for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned)for(scenario=1;scenario<=4;++scenario){
  openMode=scenario;transportMode=0;wakeProbe=0;retireAfterQuery=0;bridgeOrigin=owned?16200:750;
  (void)run(stack,owned,FIRST_ENTRY);++cases;
 }
 actor_matrix_cleanup();
 printf("ISSUED_ASB_RESULT cases=%d same_tick_cache=4 late_discards=8 unready_rows=4\\n",cases);
 return 0;
}
"""
    start = text.index(" if(openMode){\n  CHECK(result.ok")
    end = text.index(" CHECK(gsc_session_destroy", start)
    text = text[:start] + """ CHECK(result.ok&&result.status==TASK_EVENT&&!spatialCalls);
 wakeProbe=1;
 {
  int ok=actor_main_open_eye(session,&actor.owner,bridgeOrigin+51,why,sizeof(why));
  CHECK(actor_bridge_expired()&&!actor_main_has_spatial(session));
  actor_matrix_check(openMode);
  if(openMode==1)CHECK(ok&&spatialCalls==2);
  if(openMode==2)CHECK(ok&&openRetired==1&&spatialCalls==1);
  if(openMode==3)CHECK(!ok&&openRetired==1&&strstr(why,"lost its GAME owner"));
  if(openMode==4)CHECK(!ok&&strstr(why,"spatial native refused"));
  printf("ISSUED_ASB stack=%d owned=%d case=%d calls=%d status=%d\\n",stack,own,openMode,spatialCalls,ok);
 }
""" + text[end:]
    write(file, text)
    phase.rewrite(file, [
        ("void G_Printf(const char *fmt,...){(void)fmt;}", """
void actor_matrix_prepare(int,GscEntityExecutionCertificate*);
void actor_matrix_cleanup(void);
void actor_matrix_seal(uint64_t,int);
void actor_matrix_retire_resources(void);
void actor_matrix_check(int);
int actor_matrix_probe(const GscSpatialNativeRequest*,GscSpatialNativeResult*,char*,size_t,int(*)(void*),void*,int);
"""),
        (" if(openMode==2&&runtime->spatial_dispatch", " if((openMode==2||openMode==3)&&runtime->spatial_dispatch"),
        ("if(!openRetired){++generation;++openRetired;}",
         "if(!openRetired){if(openMode==2)++generation;else actor_matrix_retire_resources();++openRetired;}"),
        ("serial==9&&e->epoch==77", "serial==actor.serial&&e->epoch==actor.owner.epoch"),
        ("q->entity.slot==8&&q->entity.generation", "q->entity.slot==actor.owner.slot&&q->entity.generation"),
        ("memset(&actor,0,sizeof(actor));actor.owner.epoch=77;actor.owner.slot=8;actor.owner.generation=2;\n actor.serial=9;actor.current=cert_current;",
         "memset(&actor,0,sizeof(actor));actor_matrix_prepare(bridgeOrigin,&actor);generation=actor.owner.generation;\n actor.current=cert_current;"),
        ("x = self geteye(); wait 0.05;", "x = self geteye(); y = self geteye(); wait 0.05;"),
        ("CHECK(actor_main_bind_spatial(session,&host));}r->started=1;",
         "CHECK(actor_main_bind_spatial(session,&host));}r->started=1;actor_matrix_seal(r->array_token,openMode);"),
        ("""  int*cookie=malloc(sizeof(*cookie));CHECK(cookie);*cookie=308;++spatialCalls;
  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));
  CHECK(G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,cookie,sizeof(*cookie)));
  CHECK(!G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,cookie,sizeof(*cookie)));
  memset(out,0,sizeof(*out));out->kind=openMode==3?GSC_SPATIAL_RESULT_INT:GSC_SPATIAL_RESULT_VECTOR;
  out->vector[0]=123;
  return 1;""", """  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));
  ++spatialCalls;
  return actor_matrix_probe(q,out,error,cap,current,context,openMode);"""),
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    directory = args.build_dir.resolve()
    assert directory.is_relative_to(BASE)
    directory.mkdir()
    tests = directory / "resource"
    session_fixture(directory, tests)
    actor_fixture(directory, tests)
    msvc_environment()
    resource_driver = load_resource_driver()
    cmd = ["cl", "/nologo", "/std:c11", "/Od", "/Gy", "/MT", "/fp:precise",
           "/D_CRT_SECURE_NO_WARNINGS",
           "/DLP_PROPOSED=1", "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game/gsc_host"),
           "/I" + str(ROOT / "src/qcommon"), "/I" + str(ROOT / "src/game"), "/showIncludes"]
    if args.asan:
        cmd.insert(1, "/fsanitize=address")
    exe = directory / "issued-asb.exe"
    cmd.extend([str(tests / "matrix_actor.c"), *[str(directory / "tools/tests" / (name + ".c"))
               for name in ("actor_main_owned_test", "actor_main_owned_session", "bridge_component")],
               str(directory / "src/game/cod1_gsc/gsc_native_imports.c"),
               "/Fe:" + str(exe), "/link", "/OPT:REF", "/STACK:8388608", "/INCREMENTAL:NO"])
    compiled = subprocess.run(cmd, cwd=directory, capture_output=True)
    (directory / "compile.log").write_bytes(compiled.stdout + compiled.stderr)
    compiled.check_returncode()
    report = {"asan": args.asan, "command": cmd, "resource_inputs": []}
    with resource_driver.prepare_assets(args.main, directory, report) as inputs:
        result = subprocess.run([exe], cwd=inputs, capture_output=True)
    (directory / "run.stdout.log").write_bytes(result.stdout)
    (directory / "run.stderr.log").write_bytes(result.stderr)
    print(result.stdout.decode(errors="replace"));print(result.stderr.decode(errors="replace"))
    result.check_returncode()
    assert not result.stderr and b"ISSUED_ASB_RESULT cases=16" in result.stdout
    report.update(stdout=result.stdout.decode(), binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
                  proposal_inputs={name: hashlib.sha256(text.encode()).hexdigest() for name, text in phase.files.items()})
    write(directory / "report.json", json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
