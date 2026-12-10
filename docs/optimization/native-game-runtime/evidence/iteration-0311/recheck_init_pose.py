"""Recheck the ASB gate and refuse a generation-zero row without a real INIT."""
import importlib.util
import sys

import proposal_sources as proposal

ROOT=proposal.ROOT
BASE=proposal.DOCS/"iteration-0310"
sys.path.insert(0,str(BASE))
sys.modules["proposal_sources"]=proposal.prior
spec=importlib.util.spec_from_file_location("e0312_asb_gate",BASE/"run_native_pose_gate.py")
earlier=importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
sys.modules["proposal_sources"]=proposal
sys.path.remove(str(BASE))

asb=earlier.asb
old_session_fixture=asb.session_fixture
old_actor_fixture=asb.actor_fixture
asb.phase.files=proposal.all_sources()
change=proposal.change


def session_fixture(directory,tests):
    old_session_fixture(directory,tests)
    file=directory/"tools/tests/actor_main_owned_test.c"
    text=file.read_text(encoding="utf-8")
    text=change(text," if(openMode==4)CHECK(!ok&&strstr(why,\"spatial native refused\"));",
                " if(openMode==4||openMode==5)CHECK(!ok&&strstr(why,\"spatial native refused\"));")
    text=change(text," actor_matrix_cleanup();", """ for(stack=0;stack<2;++stack)for(owned=0;owned<2;++owned){
  openMode=5;transportMode=0;wakeProbe=0;retireAfterQuery=0;bridgeOrigin=owned?16200:750;
  (void)run(stack,owned,FIRST_ENTRY);++initRefusals;
 }
 CHECK(initRefusals==4);
 printf("INIT_CLOCK_OWNER_RESULT cases=%d no_native_INIT=4 refused=4\\\\n",initRefusals);
 actor_matrix_cleanup();""".replace("\\\\n","\\n"))
    text=change(text," int stack,owned,scenario,cases=0,closedCases=0;",
                " int stack,owned,scenario,cases=0,closedCases=0,initRefusals=0;")
    asb.write(file,text)


def actor_fixture(directory,tests):
    old_actor_fixture(directory,tests)
    earlier.earlier.origin.phase.rewrite(tests/"matrix_actor.c",[
        (" if(scenario==4)cod1FaceFrames[0].done=0;",
         """ if(scenario==4)cod1FaceFrames[0].done=0;
 if(scenario==5){cod1FaceFrames[0].done=0;cod1FaceFrames[0].frame=0;}"""),
        (" if(scenario==4||scenario==0){", " if(scenario==4||scenario==0||scenario==5){"),
    ])


asb.session_fixture=session_fixture
asb.actor_fixture=actor_fixture
if __name__=="__main__":
    asb.main()
