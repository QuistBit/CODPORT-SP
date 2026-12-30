"""Verify the new native-frame receipt and final completion on actual VM/Session calls."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import proposal_sources as proposal

ROOT = proposal.ROOT
BASE = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0307"
sys.modules["proposal_sources"] = proposal.prior
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("e0309_runner", BASE / "run_session_bridge.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
sys.path.pop(0)
sys.modules["proposal_sources"] = proposal
from bridge_fixture import definition

base_bridge = runner.write_bridge
files = proposal.all_sources()
runner.sources = lambda: {Path(k).name: v for k, v in files.items() if k.startswith("src/game/cod1_gsc/")}
change = proposal.change


def rewrite(path, replacements, extra=""):
    text = path.read_text(encoding="utf-8")
    for old, new in replacements:
        text = change(text, old, new)
    path.write_text(text + extra, encoding="utf-8", newline="\n")


def bridge(directory):
    base_bridge(directory)
    unit = directory / "src/game/gsc_host/bridge_component.inc"
    old = proposal.prior.game_sources()["src/game/gsc_host/g_cod1_training_turret_host.inc"]
    new = files["src/game/gsc_host/g_cod1_training_turret_host.inc"]
    begin = '#include "../cod1_gsc/gsc_spatial_borrow.h"\n#include "../g_cod1_spatial_borrow.h"'
    end = "static const GscSpatialNativeHost*GscTestTurretSpatialHost("
    block = lambda text: text[text.index(begin):text.index(end)]
    frame = (ROOT / "src/game/gsc_host/g_cod1_native_thread_frame.inc").read_text(encoding="utf-8")
    cursor = (ROOT / "src/game/gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    cursor = cursor[cursor.index("enum { GSC_FRAME_BEGIN"):cursor.index("static void GscTestDrop( void ) {")]
    phase = frame[frame.index("enum { NATIVE_BEGIN"):frame.index("static int GscTestNativeFrameAdvance(")]
    rewrite(unit, [(block(old), block(new)),
        ("static int bridgeEnabled=1,bridgeForeignCount;",
         "static int bridgeEnabled=1,bridgeForeignCount,gscTestStopRequested,gscTestCompleted;\n" + cursor)],
        phase + """
void actor_bridge_open_frame(int now,uint64_t generation){
 level.previousTime=level.time;level.time=now;level.framenum=601;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=NATIVE_CURRENT;
 gscFrameCursor.sessionId=gscTestId;gscFrameCursor.generation=generation;
}
int actor_bridge_is_active(void){return gscTestSpatialActive!=NULL;}
int actor_bridge_phase_probe(const GscSpatialNativeRequest*q,int(*f)(void*),void*x,uint64_t runtime,int open){
 cod1ActorReadPhase_t out,sentinel;GscSpatialNativeRequest copy=*q;int time;
 memset(&out,0x71,sizeof(out));sentinel=out;
 assert(G_Cod1GscSpatialRequestCurrent(q,f,x));
 assert(!G_Cod1GscSpatialActorReadPhase(&copy,f,x,runtime,&out));
 assert(!G_Cod1GscSpatialActorReadPhase(q,f,x,runtime+1,&out));
 assert(!memcmp(&out,&sentinel,sizeof(out)));
 if(!open){
  assert(!G_Cod1GscSpatialActorReadPhase(q,f,x,runtime,&out));
  assert(!memcmp(&out,&sentinel,sizeof(out)));
  return 1;
 }
 ++gscFrameCursor.generation;
 assert(!G_Cod1GscSpatialActorReadPhase(q,f,x,runtime,&out));
 --gscFrameCursor.generation;
 gscFrameCursor.stage=GSC_FRAME_POST;
 assert(!G_Cod1GscSpatialActorReadPhase(q,f,x,runtime,&out));
 gscFrameCursor.stage=GSC_FRAME_NATIVE;
 ++level.framenum;
 assert(!G_Cod1GscSpatialActorReadPhase(q,f,x,runtime,&out));
 --level.framenum;
 time=level.previousTime;++level.previousTime;
 assert(!G_Cod1GscSpatialActorReadPhase(q,f,x,runtime,&out));
 level.previousTime=time;
 assert(!memcmp(&out,&sentinel,sizeof(out)));
 assert(G_Cod1GscSpatialActorReadPhase(q,f,x,runtime,&out));
 assert(out.gameFrame==601&&out.generation==9&&out.logical==51&&out.now==level.time&&
        out.previousTime==level.time-50&&out.epoch==77&&out.nativeStage==NATIVE_CURRENT);
 return 1;
}
""")
    for name in ("src/game/gsc_host/g_cod1_training_turret_host.inc", "src/game/g_cod1_spatial_borrow.h"):
        (directory / name).write_text(files[name], encoding="utf-8", newline="\n")

    test = directory / "tools/tests/actor_main_owned_test.c"
    text = test.read_text(encoding="utf-8")
    main_at = text.index("int main(void){")
    text = text[:main_at] + """
int main(void){
 int stack,owned,scenario,cases=0;
 for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned){
  openMode=0;transportMode=1;wakeProbe=1;bridgeOrigin=750;retireAfterQuery=0;
  CHECK(run(stack,owned,FIRST_ENTRY).ok);
  CHECK(spatialCalls==1&&!completionCopies&&!completionDiscards);
  printf("CLOSED_PHASE_REFUSED stack=%d owned=%d\\n",stack,owned);++cases;
  for(scenario=1;scenario<=4;++scenario){
   openMode=scenario;transportMode=0;wakeProbe=0;retireAfterQuery=0;bridgeOrigin=owned?16200:750;
   (void)run(stack,owned,FIRST_ENTRY);++cases;
  }
 }
 printf("POSE_PHASE_COMPLETION cases=%d open=16 closed=4 actor_matrix=UNQUALIFIED\\n",cases);
 return 0;
}
"""
    test.write_text(text, encoding="utf-8", newline="\n")
    rewrite(test, [
        ("static int bridgeOrigin=750;", """
#include "../../src/game/g_cod1_spatial_borrow.h"
int actor_main_open_eye(GscSession*,const GscEntityRef*,int,char*,size_t);
int actor_main_has_spatial(GscSession*);
int actor_bridge_is_active(void);
int actor_bridge_phase_probe(const GscSpatialNativeRequest*,int(*)(void*),void*,uint64_t,int);
static int bridgeOrigin=750,openMode,completionCopies,completionDiscards,completionCalls,openRetired;
static int complete_probe(void*payload,const GscSpatialNativeResult*result){
 int*cookie=payload;
 if(*cookie!=308)abort();
 ++completionCalls;free(cookie);
 if(!result){++completionDiscards;return 0;}
 if(result->kind!=GSC_SPATIAL_RESULT_VECTOR||result->vector[0]!=123)abort();
 if(openMode==4)return 0;
 ++completionCopies;return 1;
}
"""),
        ("probe_foreign_receipt();if(retireAfterQuery)", """probe_foreign_receipt();
 if(openMode==2&&runtime->spatial_dispatch&&runtime->spatial_dispatch->complete&&
    runtime->spatial_dispatch->checking&&!actor_bridge_is_active()&&!actor_main_has_spatial(session)){
  if(!openRetired){++generation;++openRetired;}
 }
 if(retireAfterQuery)"""),
        ("proofWatch=spatialProofs=foreignProofRefusals=expiredProofRefusals=0;", """proofWatch=spatialProofs=foreignProofRefusals=expiredProofRefusals=0;
 completionCopies=completionDiscards=completionCalls=openRetired=0;"""),
        (" CHECK(gsc_session_destroy(session,why,sizeof(why)));", """ if(openMode){
  CHECK(result.ok&&result.status==TASK_EVENT&&!spatialCalls);
  wakeProbe=1;
  int ok=actor_main_open_eye(session,&actor.owner,bridgeOrigin+51,why,sizeof(why));
  fprintf(stdout,"OPEN_PHASE stack=%d owned=%d case=%d status=%d copies=%d discards=%d retired=%d error=%s\\n",
    stack,own,openMode,ok,completionCopies,completionDiscards,openRetired,why);
  fflush(stdout);
  CHECK(spatialCalls==1&&completionCalls==1);
  CHECK(completionCopies==(openMode==1)&&completionDiscards==(openMode==2||openMode==3));
  CHECK(openRetired==(openMode==2));
  if(openMode==1)CHECK(ok);
  if(openMode==3)CHECK(!ok&&strstr(why,"wrong vector kind"));
  if(openMode==4)CHECK(!ok&&strstr(why,"lost its GAME owner"));
  CHECK(actor_bridge_expired()&&!actor_main_has_spatial(session));
 }
 CHECK(gsc_session_destroy(session,why,sizeof(why)));"""),
        (" CHECK(runtime->r243_source_step_active&&", """ if(openMode){
  int*cookie=malloc(sizeof(*cookie));CHECK(cookie);*cookie=308;++spatialCalls;
  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));
  CHECK(G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,cookie,sizeof(*cookie)));
  CHECK(!G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,cookie,sizeof(*cookie)));
  memset(out,0,sizeof(*out));out->kind=openMode==3?GSC_SPATIAL_RESULT_INT:GSC_SPATIAL_RESULT_VECTOR;
  out->vector[0]=123;
  return 1;
 }
 CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,0));
 CHECK(!G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,&spatialCalls,sizeof(spatialCalls)));
 CHECK(runtime->r243_source_step_active&&"""),
    ])

    session = directory / "tools/tests/actor_main_owned_session.c"
    rewrite(session, [], """
int actor_main_has_spatial(GscSession*s){return s&&s->spatial_dispatch!=NULL;}
int actor_main_open_eye(GscSession*s,const GscEntityRef*owner,int now,char*error,size_t cap){
 extern void actor_bridge_open_frame(int,uint64_t);
 uint64_t frame=0;int woken=0;
 GscEventValue payload={0};
 s->r237_frame_buckets_enabled=s->event_payloads_enabled=1;
 payload.kind=GSC_EVENT_STRING;strcpy(payload.string,"payload");
 if(!gsc_session_r237_frame_begin(s,31,now,&frame,error,cap))return 0;
 actor_bridge_open_frame(now,frame);
 if(!gsc_session_notify_entity_with_payload(s,31,owner,"eye_probe",&payload,1,&woken,error,cap)||woken!=1)return 0;
 return gsc_session_r237_run_current_bucket(s,31,frame,error,cap);
}
""")


def receipt(directory, asan, exit_code, recovered_metadata=False):
    stdout = (directory / "run.stdout.log").read_bytes()
    stderr = (directory / "run.stderr.log").read_bytes()
    assert exit_code == 0 and not stderr
    assert b"POSE_PHASE_COMPLETION cases=20 open=16 closed=4 actor_matrix=UNQUALIFIED" in stdout
    sha = lambda data: hashlib.sha256(data).hexdigest()
    exe = directory / "controller-eye.exe"
    result = dict(asan=asan, exit_code=exit_code,
                  binary=dict(sha256=sha(exe.read_bytes()), bytes=exe.stat().st_size),
                  stdout=stdout.decode(), stderr=stderr.decode(),
                  new_phase_compilation="Actual G_Cod1GscActorReadPhase and physical wrapper, controlled GAME cursor/level/profile, actual Session scheduler opens VM host frame",
                  staged_completion="Authored completion payload until a real actor/ASB composition exists",
                  generated_inputs={str(p.relative_to(directory)): sha(p.read_bytes()) for p in
                    sorted((directory / "tools/tests").glob("*"))},
                  proposal_inputs={name: sha(text.encode()) for name, text in files.items()})
    (directory / "receipt.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


runner.write_bridge = bridge
runner.save_receipt = receipt
if __name__ == "__main__":
    runner.main()
