"""Verify native-notify and script-notify chains across three frame contexts."""
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path.cwd()
DOCS = ROOT / "docs/optimization/native-game-runtime/evidence"
E0311 = DOCS / "iteration-0309"
sys.path.insert(0, str(E0311))
spec = importlib.util.spec_from_file_location("e0311_phase_origin", E0311 / "run_phase6_origin.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
phase = prior.phase
runner = phase.runner
rewrite = phase.rewrite


def build_fixture(directory):
    prior.bridge(directory)
    unit = directory / "src/game/gsc_host/bridge_component.inc"
    rewrite(unit, [
        (" assert(out.controller.owner.epoch==q->receiver.epoch&&out.controller.owner.slot==q->receiver.slot&&\n        out.controller.owner.generation==q->receiver.generation);",
         " assert(out.controller.owner.epoch==77&&out.controller.owner.slot==8&&out.controller.owner.generation==2);"),
    ])
    session = directory / "tools/tests/actor_main_owned_session.c"
    rewrite(session, [
        ('owner,"eye_probe",&payload','owner,"fixture_note",&payload'),
    ])
    test = directory / "tools/tests/actor_main_owned_test.c"
    text = test.read_text(encoding="utf-8")
    keep_from = text.index("int main(void){")
    text = text[:keep_from] + """
int main(void){
 int stack,owned,scenario,cases=0;
 for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned)for(scenario=0;scenario<4;++scenario){
  Observation observation;
  fixtureMode=scenario;tailMode=scenario==1;openMode=scenario==2;
  transportMode=1;wakeProbe=!openMode;bridgeOrigin=owned?16200:750;retireAfterQuery=0;
  controllerProbe=0;eyeTask=0;
  observation=run(stack,owned,FIRST_ENTRY);proofWatch=0;
  if(!observation.ok)fprintf(stderr,"fixture scenario=%d error=%s\\n",scenario,observation.error);
  CHECK(observation.ok&&eyeTask&&spatialCalls==3&&threadResolves==1);
  CHECK(controllerProbe==(scenario==0||scenario==3 ? 3 : 0));
  CHECK(notifyCalls==(scenario==0||scenario==1) && runCalls==(!tailMode));
  printf("LOOK_QUEUE stack=%d owned=%d mode=%d eye_calls=%d issued_receipts=%d scope_slot=8 task_slot=14 other_slot=22\\n",
    stack,owned,scenario,spatialCalls,controllerProbe);
  ++cases;
 }
 printf("LOOK_QUEUE_RESULT cases=%d issued_from_note=4 automatic_tail=4 open=4 issued_from_MAIN=4\\n",cases);
 return 0;
}
"""
    test.write_text(text, encoding="utf-8", newline="\n")
    rewrite(test, [
        ("static int tailMode,controllerProbe;",
         "static int tailMode,controllerProbe,fixtureMode,threadResolves;\nstatic uint64_t eyeTask;"),
        ("static int lookup_refuse(void*u,const char*n,const char*f,GscEntityRef*o,int*found,char*e,size_t c){(void)u;(void)n;(void)f;(void)o;(void)found;(void)e;(void)c;abort();return 0;}",
         """static const GscEntityRef peer={77,14,4},other={77,22,6},controller={77,8,2};
static int lookup_probe(void*u,const char*n,const char*f,GscEntityRef*o,int*found,char*e,size_t c){
 (void)u;(void)e;(void)c;
 if(strcmp(f,"targetname"))return 0;
 if(!strcmp(n,"peer"))*o=peer;
 else if(!strcmp(n,"comparison"))*o=other;
 else if(!strcmp(n,"controller"))*o=controller;
 else return 0;
 *found=1;return 1;
}"""),
        ("return serial==9&&e->epoch==77&&e->generation==(uint32_t)generation;",
         "return (serial==9&&state_ref_equal(e,&controller))||(serial==15&&state_ref_equal(e,&peer));"),
        ("(void)user;mark('v');++validateCalls;return e->epoch==77&&e->generation==(uint32_t)generation;",
         "(void)user;mark('v');++validateCalls;\n return state_ref_equal(e,&controller)||state_ref_equal(e,&peer)||state_ref_equal(e,&other);"),
        ("static void mark(char c){CHECK(orderLength+1<sizeof(order));order[orderLength++]=c;order[orderLength]=0;}",
         "static void mark(char c){(void)c;}"),
        ("static int select_main(", """static int thread_target(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*out,char*err,size_t cap){
 (void)u;(void)err;(void)cap;
 if(!state_ref_equal(e,&peer))return 0;
 ++threadResolves;out->owner=peer;out->serial=15;out->current=cert_current;return 1;
}
static int select_main("""),
        (' if(wakeProbe){CHECK(api->notify(api->context,&q->entity,"eye_probe","payload"));++notifyCalls;}',
         ' if(wakeProbe&&fixtureMode!=3){CHECK(api->notify(api->context,&q->entity,"fixture_note","payload"));++notifyCalls;}'),
        ("if(wakeProbe){CHECK(spatialCalls==1&&runResult==(transportMode==1));return transportMode==1;}",
         "if(wakeProbe){CHECK(spatialCalls==3&&runResult==(transportMode==1));return transportMode==1;}"),
        ("mode=action;typed=own;generation=2;selected", "mode=action;typed=own;generation=2;threadResolves=0;selected"),
        ("p=gsc_program_create_with_names();CHECK(p);CHECK(gsc_program_select_spatial_natives(p));",
         """p=gsc_program_create_with_names();CHECK(p);CHECK(gsc_program_select_spatial_natives(p));
 CHECK(gsc_program_select_endon(p)&&gsc_program_select_r237_frame_buckets(p)&&gsc_program_select_r243_thread_start(p));"""),
        (r'"main(){ self waittill(\"eye_probe\"); x = self geteye(); wait 0.05; } extra(arg){ label = \"example\"; }",why,sizeof(why)))',
         r'''fixtureMode==3 ?
   "main(){ p=getent(\"peer\",\"targetname\"); p thread listener(); p notify(\"fixture_look\"); wait 0.05; }"
   "listener(){ self waittill(\"fixture_look\"); a=self geteye(); b=getent(\"comparison\",\"targetname\");"
   " x=b geteye(); c=getent(\"controller\",\"targetname\"); z=c geteye(); wait 0.05; }" :
   "main(){ p=getent(\"peer\",\"targetname\"); p thread listener(); self waittill(\"fixture_note\");"
   " p notify(\"fixture_look\"); wait 0.05; }"
   "listener(){ self waittill(\"fixture_look\"); a=self geteye(); b=getent(\"comparison\",\"targetname\");"
   " x=b geteye(); c=getent(\"controller\",\"targetname\"); z=c geteye(); wait 0.05; }",why,sizeof(why)))'''),
        ("entities.lookup=lookup_refuse;", "entities.lookup=lookup_probe;"),
        (" task=task_acquire(r,0);CHECK(task);", """ {
  GscThreadEntityAuthorityHost authority={NULL,thread_target};
  CHECK(gsc_runtime_select_r243_thread_start(r)&&gsc_runtime_select_r243_thread_entities(r,&authority));
 }
 task=task_acquire(r,0);CHECK(task);"""),
        (" CHECK(spatialCalls==1&&completionCalls==1);", " CHECK(spatialCalls==3&&completionCalls==0);"),
        (" CHECK(state_ref_equal(&q->receiver,&actor.owner));", """ {
  const Task*t=runtime->executing_task;
  const GscEntityRef*expected=spatialCalls==0?&peer:spatialCalls==1?&other:&controller;
  CHECK(t&&state_ref_equal(&t->certificate.owner,&peer)&&t->certificate.serial==15);
  CHECK(state_ref_equal(&q->receiver,expected));
  CHECK(runtime->spatial_dispatch->receipt.task_serial==t->serial);
  if(!spatialCalls)eyeTask=t->serial;
  CHECK(eyeTask==t->serial);
 }"""),
        ("""  int*cookie=malloc(sizeof(*cookie));CHECK(cookie);*cookie=308;++spatialCalls;
  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));
  CHECK(actor_bridge_controller_probe(q,current,context,runtime->array_token,0));
  CHECK(!runtime->spatial_dispatch->receipt.controller.actor_serial);
  CHECK(G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,cookie,sizeof(*cookie)));
  CHECK(!G_Cod1GscSpatialStageCompletion(q,current,context,complete_probe,cookie,sizeof(*cookie)));""",
         """  ++spatialCalls;
  CHECK(actor_bridge_phase_probe(q,current,context,runtime->array_token,1));
  CHECK(actor_bridge_controller_probe(q,current,context,runtime->array_token,0));
  CHECK(!runtime->spatial_dispatch->receipt.controller.actor_serial);"""),
        (" CHECK(completionCopies==(openMode==1)&&completionDiscards==(openMode==2||openMode==3));",
         " CHECK(!completionCopies&&!completionDiscards);"),
        (" if(openMode==1)CHECK(ok);"," CHECK(ok);"),
    ])


def save_receipt(directory, asan, exit_code):
    from hashlib import sha256
    stdout = (directory/"run.stdout.log").read_bytes()
    assert exit_code == 0 and not (directory/"run.stderr.log").read_bytes()
    expected = b"LOOK_QUEUE_RESULT cases=16 issued_from_note=4 automatic_tail=4 open=4 issued_from_MAIN=4"
    assert expected in stdout
    paths = [*sorted((directory/"src/game/cod1_gsc").glob("*")), *sorted((directory/"tools/tests").glob("*")),
             directory/"src/game/gsc_host/bridge_component.inc", directory/"src/game/g_cod1_spatial_borrow.h"]
    paths = [p for p in paths if p.is_file()]
    data = dict(asan=asan,cases=16,stdout=stdout.decode(),binary_sha256=sha256((directory/"controller-eye.exe").read_bytes()).hexdigest(),
                compiler_inputs={p.relative_to(directory).as_posix():sha256(p.read_bytes()).hexdigest() for p in paths},
                scope="Real VM/Session and GAME clock wrapper. Authored two-hop notification, certificates, and returned vectors; no native Actor clock or pose read.")
    (directory/"receipt.json").write_text(json.dumps(data,indent=2)+"\n", encoding="utf-8",newline="\n")


runner.write_bridge = build_fixture
runner.save_receipt = save_receipt
if __name__=="__main__":
    runner.main()
