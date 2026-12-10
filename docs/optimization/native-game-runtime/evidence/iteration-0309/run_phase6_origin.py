"""Contrast the actual issued closed drain with phase6's automatic tail."""
import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import sys

import proposal_sources as proposal

ROOT = proposal.ROOT
BASE = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0308"
sys.modules["proposal_sources"] = proposal.prior
spec = importlib.util.spec_from_file_location("e0310_phase_runner", BASE / "run_pose_phase.py")
phase = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phase)
sys.modules["proposal_sources"] = proposal

files = proposal.all_sources()
phase.runner.sources = lambda: {Path(k).name:v for k,v in files.items() if k.startswith(proposal.VM)}


def bridge(directory):
    phase.bridge(directory)
    unit = directory / "src/game/gsc_host/bridge_component.inc"
    name = proposal.GAME + "g_cod1_training_turret_host.inc"
    old = proposal.prior.all_sources()[name]
    new = files[name]
    start = '#include "../cod1_gsc/gsc_spatial_borrow.h"\n#include "../g_cod1_spatial_borrow.h"'
    end = "static const GscSpatialNativeHost*GscTestTurretSpatialHost("
    block = lambda text: text[text.index(start):text.index(end)]
    phase.rewrite(unit, [
        (block(old), block(new)),
        ("bridgeEnabled=1;bridgeForeignCount=0;", "bridgeEnabled=1;bridgeForeignCount=0;level.previousTime=origin;level.framenum=600;"),
        (" ++bridgeForeignCount;return 1;", """ {cod1SpatialControllerRead_t out,sentinel;
  memset(&out,0x71,sizeof(out));sentinel=out;
  assert(!G_Cod1GscSpatialControllerRead(l->physical,GscTestSpatialCurrent,l,&out));
  assert(!memcmp(&out,&sentinel,sizeof(out)));}
 ++bridgeForeignCount;return 1;"""),
        (" assert(!gscTestSpatialActive);\n assert(!G_Cod1GscSpatialRequestCurrent(NULL,NULL,NULL));return 1;", """ assert(!gscTestSpatialActive);
 {cod1SpatialControllerRead_t out;assert(!G_Cod1GscSpatialControllerRead(NULL,NULL,NULL,&out));}
 assert(!G_Cod1GscSpatialRequestCurrent(NULL,NULL,NULL));return 1;"""),
    ], """
int actor_bridge_controller_probe(const GscSpatialNativeRequest*q,int(*f)(void*),void*x,uint64_t runtime,int phase6){
 cod1SpatialControllerRead_t out,sentinel;
 GscSpatialNativeRequest copy=*q;GscTestSpatialLease*l=gscTestSpatialActive;
 int previousTime=level.previousTime,frame=level.framenum;
 memset(&out,0x71,sizeof(out));sentinel=out;
 assert(G_Cod1GscSpatialRequestCurrent(q,f,x));
 assert(!G_Cod1GscSpatialControllerRead(&copy,f,x,&out));
 assert(!G_Cod1GscSpatialControllerRead(q,f,NULL,&out));
 assert(!G_Cod1GscSpatialControllerRead(q,f,x,(cod1SpatialControllerRead_t*)(void*)l));
 ++level.previousTime;
 assert(!G_Cod1GscSpatialControllerRead(q,f,x,&out));
 level.previousTime=previousTime;
 ++level.framenum;
 assert(!G_Cod1GscSpatialControllerRead(q,f,x,&out));
 level.framenum=frame;
 assert(!memcmp(&out,&sentinel,sizeof(out)));
 if(!phase6){
   assert(!G_Cod1GscSpatialControllerRead(q,f,x,&out));
   assert(!memcmp(&out,&sentinel,sizeof(out)));
   return 1;
 }
 assert(G_Cod1GscSpatialControllerRead(q,f,x,&out));
 assert(out.generation==8&&out.runtime==runtime&&out.now==level.time&&out.previousTime==level.time-1&&out.gameFrame==600);
 assert(out.controller.actor_serial==9&&out.controller.catalog_identity==23&&out.controller.previous_ms==0&&out.controller.bucket_ms==0);
 assert(out.controller.owner.epoch==q->receiver.epoch&&out.controller.owner.slot==q->receiver.slot&&
        out.controller.owner.generation==q->receiver.generation);
 return 1;
}
""")
    for path in (name, "src/game/g_cod1_spatial_borrow.h"):
        (directory / path).write_text(files[path], encoding="utf-8", newline="\n")

    test = directory / "tools/tests/actor_main_owned_test.c"
    text = test.read_text(encoding="utf-8")
    main_at = text.index("int main(void){")
    text = text[:main_at] + """
int main(void){
 int stack,owned,scenario,cases=0;
 for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned)for(scenario=0;scenario<4;++scenario){
  int issued=scenario==0||scenario==2;
  Observation o;
  tailMode=scenario==1;openMode=scenario==3;transportMode=1+(scenario==2);
  if(openMode)transportMode=0;
  wakeProbe=!openMode;bridgeOrigin=owned?16200:750;retireAfterQuery=0;
  controllerProbe=0;
  o=run(stack,owned,FIRST_ENTRY);proofWatch=0;
  CHECK(controllerProbe==issued);
  CHECK(spatialCalls==1&&o.ok==(scenario!=2));
  if(!openMode)CHECK(notifyCalls==1&&runCalls==!tailMode);
  if(scenario==2)CHECK(!retireAfterQuery);
  printf("CLOSED_CONTROLLER_ORIGIN stack=%d owned=%d mode=%d provenance=%d status=%d\\\\n",
    stack,owned,scenario,controllerProbe,o.ok);++cases;
 }
 printf("PHASE6_QUERY_ORIGIN cases=%d direct=4 tail=4 late_retire=4 open=4 GAME_pose=UNQUALIFIED\\\\n",cases);
 return 0;
}
""".replace("\\\\n", "\\n")
    test.write_text(text, encoding="utf-8", newline="\n")
    phase.rewrite(test, [
        ("int actor_bridge_is_active(void);", """int actor_bridge_is_active(void);
int actor_bridge_controller_probe(const GscSpatialNativeRequest*,int(*)(void*),void*,uint64_t,int);
static int tailMode,controllerProbe;"""),
        (" ++runCalls;proofWatch=1;runResult=api->run_current(api->context);proofWatch=0;",
         """ if(tailMode){CHECK(!runtime->r243_spatial_bucket_step);proofWatch=1;return 1;}
 ++runCalls;proofWatch=1;runResult=api->run_current(api->context);proofWatch=0;
 CHECK(!runtime->r243_spatial_bucket_step);"""),
        (" CHECK(gsc_session_destroy(session,why,sizeof(why)));", """ if(actor_main_live(session))CHECK(!runtime->r243_spatial_bucket_step);
 CHECK(actor_bridge_expired()&&!actor_main_has_spatial(session));
 proofWatch=0;
 CHECK(gsc_session_destroy(session,why,sizeof(why)));
 runtime=NULL;"""),
        ("  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));",
         """  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));
  CHECK(actor_bridge_controller_probe(q,current,context,runtime->array_token,0));
  CHECK(!runtime->spatial_dispatch->receipt.controller.actor_serial);"""),
        (" CHECK(runtime->r243_source_step_active&&runtime->r243_source_step_api&&runtime->r243_source_step_owner);",
         """ CHECK(actor_bridge_controller_probe(q,current,context,runtime->array_token,!tailMode));
 if(tailMode){
  CHECK(!runtime->r243_source_step_active&&!runtime->r243_spatial_bucket_step&&!runtime->spatial_dispatch->receipt.controller.actor_serial);
 }else{
  CHECK(runtime->r243_source_step_active&&runtime->r243_source_step_api&&runtime->r243_source_step_owner);
  CHECK(runtime->spatial_dispatch->receipt.controller.actor_serial==actor.serial);
  ++controllerProbe;
 }"""),
        ("  copy=savedReceipt;++copy.dispatch;", """  if(!tailMode){
   copy=savedReceipt;++copy.controller.actor_serial;
   CHECK(!gsc_runtime_spatial_request_current(runtime,&copy,d->input,spatial_dispatch_current,d));
   ++runtime->r243_previous_host_ms;
   CHECK(!gsc_runtime_spatial_request_current(runtime,&savedReceipt,d->input,spatial_dispatch_current,d));
   --runtime->r243_previous_host_ms;
  }
  copy=savedReceipt;++copy.dispatch;"""),
    ])


def receipt(directory, asan, exit_code, recovered_metadata=False):
    stdout = (directory / "run.stdout.log").read_bytes()
    stderr = (directory / "run.stderr.log").read_bytes()
    assert exit_code == 0 and not stderr
    expected = b"PHASE6_QUERY_ORIGIN cases=16 direct=4 tail=4 late_retire=4 open=4 GAME_pose=UNQUALIFIED"
    assert expected in stdout
    sha = lambda data: hashlib.sha256(data).hexdigest()
    exe = directory / "controller-eye.exe"
    proof = dict(asan=asan, cases=16, exit_code=exit_code,
                 binary=dict(sha256=sha(exe.read_bytes()), bytes=exe.stat().st_size), stdout=stdout.decode(),
                 generated_component_sha256=sha((directory / "src/game/gsc_host/bridge_component.inc").read_bytes()),
                 sources={p:sha(t.encode()) for p,t in files.items()},
                 scope="Actual VM/Session notify and current-bucket task execution; actual GAME physical request adapter. GAME controller/Actor/provider authored diagnostic leaf.")
    (directory / "receipt.json").write_text(json.dumps(proof, indent=2) + "\n", encoding="utf-8")


phase.runner.write_bridge = bridge
phase.runner.save_receipt = receipt
if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="build-game":
        del sys.argv[1]
        runpy.run_path(str(BASE / "build_candidate.py"), run_name="__main__")
    else:
        phase.runner.main()
