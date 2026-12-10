"""Verify closed GetEye refusal without a native owner and preserve open ASB reads."""
import importlib.util
import sys

import proposal_sources as proposal

ROOT = proposal.ROOT
BASE = proposal.DOCS / "iteration-0309"
sys.path.insert(0, str(BASE))
sys.modules["proposal_sources"] = proposal.prior
spec = importlib.util.spec_from_file_location("e0311_asb_route", BASE / "recheck_issued_asb.py")
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
sys.modules["proposal_sources"] = proposal
sys.path.remove(str(BASE))

asb = earlier.asb
old_session_fixture = asb.session_fixture
old_actor_fixture = asb.actor_fixture
asb.phase.files = proposal.all_sources()
change = proposal.change


def session_fixture(directory, tests):
    old_session_fixture(directory, tests)
    origin = earlier.origin
    name = proposal.HOST + "g_cod1_training_turret_host.inc"
    old = proposal.prior.all_sources()[name]
    new = asb.phase.files[name]
    start = '#include "../cod1_gsc/gsc_spatial_borrow.h"\n#include "../g_cod1_spatial_borrow.h"'
    end = "static const GscSpatialNativeHost*GscTestTurretSpatialHost("
    block = lambda text: text[text.index(start):text.index(end)]
    origin.phase.rewrite(directory / "src/game/gsc_host/bridge_component.inc", [
        (block(old), block(new)),
        ("level.time=origin+logical;bridgeEnabled=1;", "level.time=origin+logical;level.previousTime=origin;bridgeEnabled=1;"),
    ])
    file = directory / "tools/tests/actor_main_owned_test.c"
    text = file.read_text(encoding="utf-8")
    start = text.index(" CHECK(result.ok&&result.status==TASK_EVENT&&!spatialCalls);")
    end = text.index(" CHECK(gsc_session_destroy", start)
    old = text[start:end]
    text = text[:start] + """ if(openMode){
""" + old + """ }else{
  CHECK(!result.ok&&spatialCalls==1&&strstr(result.error,"spatial native refused"));
  actor_matrix_check(0);
  CHECK(actor_bridge_expired()&&!actor_main_has_spatial(session));
  printf("CLOSED_ASB_OWNER_REQUIRED stack=%d owned=%d calls=%d status=%d\\\\n",stack,own,spatialCalls,result.ok);
 }
""".replace("\\\\n", "\\n") + text[end:]
    start = text.index(" CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,0));")
    stop = text.index("\nint main(void){", start)
    text = text[:start] + """ {
  cod1SpatialControllerRead_t origin;
  GscSpatialDispatch*d=runtime->spatial_dispatch;
  CHECK(G_Cod1GscSpatialControllerRead(q,current,context,&origin));
  CHECK(origin.controller.actor_serial==actor.serial&&origin.runtime==runtime->array_token);
  CHECK(state_ref_equal(&origin.controller.owner,&actor.owner));
  CHECK(d&&gsc_runtime_spatial_request_receipt(runtime,d->input,sizeof(*d->input),spatial_dispatch_current,d,&savedReceipt));
  savedInput=d->input;savedContext=d;
 }
 ++spatialCalls;
 return actor_matrix_probe(q,out,error,cap,current,context,0);
}
""" + text[stop:]
    text = change(text, " actor_matrix_cleanup();", """ for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned){
  openMode=0;transportMode=0;wakeProbe=1;retireAfterQuery=0;bridgeOrigin=owned?16200:750;
  (void)run(stack,owned,FIRST_ENTRY);++closedCases;
 }
 CHECK(closedCases==4);
 printf("CLOSED_ASB_OWNER_RESULT cases=%d qualified_origin=4 refused_without_native_owner=4\\\\n",closedCases);
 actor_matrix_cleanup();""".replace("\\\\n", "\\n"))
    text = change(text, " int stack,owned,scenario,cases=0;", " int stack,owned,scenario,cases=0,closedCases=0;")
    asb.write(file, text)


def actor_fixture(directory, tests):
    old_actor_fixture(directory, tests)
    file = tests / "asb_actual.inc"
    text = file.read_text(encoding="utf-8")
    source = asb.phase.files[proposal.HOST + "g_cod1_actor_controller_animation.inc"]
    start = "typedef struct {\n int busy,cancelled,checking,vm_running"
    end = "static int ActorControllerAnimationDeny("
    layout = lambda s: s[s.index(start):s.index(end)]
    text = change(text, layout(text), layout(source))
    loco = (ROOT / (proposal.HOST + "g_cod1_actor_locomotion_select.inc")).read_text(encoding="utf-8")
    helpers = ['#include "g_cod1_actor_scripted_prefix.h"']
    helpers.extend(asb.body(loco, name) for name in ("ActorLocomotionControllerCurrent", "ActorLocomotionAnimationScope"))
    helpers.extend(asb.body(source, name) for name in ("ActorControllerAnimationScope", "ActorControllerAnimationPoseWindow"))
    text = change(text, "static int ActorScriptedSampleFullRead(", "\n".join(helpers) + "\nstatic int ActorScriptedSampleFullRead(")
    asb.write(file, text)
    earlier.origin.phase.rewrite(tests / "eye_face_face_functions.inc", [
        (" if(c->sourcePose<0)goto done;",
         " if(c->sourcePose<0||(read&&read->readIteration&&c->sourcePose))goto done;"),
    ])
    earlier.origin.phase.rewrite(tests / "matrix_actor.c", [
        (" efMatrixValid=0;memset(&efFacts,0,sizeof(efFacts));", """ if(scenario==0){
  CHECK(EFQuery(0,1)&&efMatrixValid&&!memcmp(efMatrix,matrixExpected,64));
  memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 }
 efMatrixValid=0;memset(&efFacts,0,sizeof(efFacts));"""),
        (" if(scenario==4)cod1FaceFrames[0].done=0;",
         """ if(scenario==4)cod1FaceFrames[0].done=0;
 if(scenario==0){cod1FaceFrames[0].done=0;cod1FaceFrames[0].open=1;}"""),
        (" if(scenario==4){", " if(scenario==4||scenario==0){"),
    ])


asb.session_fixture = session_fixture
asb.actor_fixture = actor_fixture
if __name__ == "__main__":
    asb.main()
