"""Verify the exact ActorEye completion handoff and private-buffer regression."""
import completion_sources as handoff
import recheck_init_pose as gate

asb = gate.asb
asb.phase.files = handoff.all_sources()
change = handoff.initial.change


def session_fixture(directory, tests):
    gate.session_fixture(directory, tests)
    bridge = directory / "src/game/gsc_host/bridge_component.inc"
    text = bridge.read_text(encoding="utf-8")
    name = "G_Cod1GscSpatialStageCompletion"
    text = change(text, asb.body(text, name, "int "),
                  asb.body(asb.phase.files[handoff.ADAPTER], name, "int ").replace(
                      "int " + name, "static int checked_stage", 1) + """
static int handoffs;
int actor_bridge_completion_cases(void){return handoffs;}
int G_Cod1GscSpatialStageCompletion(const GscSpatialNativeRequest*q,int(*f)(void*),void*x,
 GscSpatialComplete complete,void*payload,size_t bytes){
 assert(bytes>1&&WeaponRegistrationPrivate(payload,bytes));
 assert(!checked_stage(q,f,x,NULL,payload,bytes));
 assert(!checked_stage(q,f,x,complete,(char*)payload+1,bytes-1));
 assert(!checked_stage(q,f,x,complete,payload,bytes-1));
 ++handoffs;
 return checked_stage(q,f,x,complete,payload,bytes);
}
""")
    text = change(text, "static int WeaponRegistrationPrivate(const void*p,size_t n){\n return CAR_Overlap",
                  "int actor_matrix_look_private(const void*,size_t);\n"
                  "static int WeaponRegistrationPrivate(const void*p,size_t n){\n return actor_matrix_look_private(p,n)||CAR_Overlap")
    asb.write(bridge, text)
    path = directory / "tools/tests/actor_main_owned_test.c"
    text = change(path.read_text(encoding="utf-8"), "int main(void){",
                  "int actor_bridge_completion_cases(void);\nint main(void){")
    text = change(text, " actor_matrix_cleanup();", """ CHECK(actor_bridge_completion_cases()==12);
 printf("COMPLETION_OWNER_RESULT handoffs=12 private=12 wrong_callback_refused=12 wrong_pointer_refused=12 wrong_size_refused=12\\n");
 actor_matrix_cleanup();""")
    asb.write(path, text)


def actor_fixture(directory, tests):
    gate.actor_fixture(directory, tests)
    file = tests / "matrix_actor.c"
    text = change(file.read_text(encoding="utf-8"), "static unsigned matrixCalls;",
                  "int actor_matrix_look_private(const void*p,size_t n){return ActorLookPrivate(p,n);}\n"
                  "static unsigned matrixCalls;")
    asb.write(file, text)


asb.session_fixture = session_fixture
asb.actor_fixture = actor_fixture
if __name__ == "__main__":
    asb.main()
