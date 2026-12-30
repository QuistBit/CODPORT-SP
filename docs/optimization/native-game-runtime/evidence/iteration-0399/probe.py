"""Compose the E0396 clip witness with the prediction graph consumer."""
import hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0399')
e=Path(__file__).resolve().parent
def read(name,sha):
    b=(w.parent/'iteration-0394'/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha
    return b
f=read('frame_clip.c','f1b85478bf16b28ddce885e88340bccdb2f9d6f51ab583ee3d6bd3f6b78f708b').decode()
s=read('session_clip.c','f8a47cd3c05d32d2d6dd3c64993212aa5b7404c4cad7381d173578fa51e65a6e')
clip=read('input.local','19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704')
# Only the component selects the new descriptor and observes the private plan.
# The VM must fail the call. A missing publisher cannot return script success.
g=w/'candidate-src/src/game/cod1_gsc'
vm=(g/'gsc_fixture.c').read_bytes()
for old,new in [(b'BASE + GSC_ACTOR_LERP_POSITION ?',b'BASE + GSC_ACTOR_PREDICT_ORIGIN_ANGLES ?'),
                (b'"predictanim", "lerpposition"};',b'"predictanim", "lerpposition", "predictoriginandangles"};')]:
    assert vm.count(old)==1
    vm=vm.replace(old,new)
s=s.decode().replace('t EndPrediction();','t PredictOriginAndAngles(); t EndPrediction();')
s=s.replace('    CHECK(gsc_program_link_with_names', '''    CHECK(gsc_module_compile(g,"animscripts/traverse/walk","main(){wait 1;}",error,sizeof(error)));
    CHECK(gsc_program_link_with_names''')
s=s.replace('    *identity=gsc_runtime_instance_identity', '''    s->node_script_selection.scripts.count=1;
    strcpy(s->node_script_selection.scripts.names[0],"walk");
    CHECK(gsc_runtime_node_scripts_build(s->runtime,&s->node_script_selection.scripts));
    *identity=gsc_runtime_instance_identity''')
s=s.replace('    gsc_runtime_free(s->runtime);','    session_node_graph_retire(s);\n    gsc_runtime_free(s->runtime);')
s+='''
void PrepareNodes(GscSession *s,GscMapExecutionCertificate map) {
    s->node_scripts_enabled=1;s->node_script_phase=3;
    s->node_script_selection.map_certificate=map;
}
void RetireNodes(GscSession *s){session_node_graph_retire(s);}
'''
f=f.replace('static c1ar14Root_t *root;', (e/'cases.inc').read_text(encoding="utf-8").strip()+'\nstatic c1ar14Root_t *root;')
f=f.replace('    Resources();','    Resources();SetPhysics();BindGraph();')
f=f.replace('    if(copy.method==GSC_ACTOR_BEGIN_PREDICTION)', '    if(copy.method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES)return;\n    if(copy.method==GSC_ACTOR_BEGIN_PREDICTION)')
f=f.replace('int main(void) {','int main(int argc,char **argv) {').replace('    for(backend=', '''    CHECK(argc==2 && (values=fopen(argv[1],"wb"))!=NULL);
    for(backend=''')
f=f.replace('for(control=0;control==0;control++)','for(fault=0;fault<=16;++fault)')
f=f[:f.index('            const char *why=control')]+'''            const char *why="probe ended before publication";
'''+f[f.index('            if(!why'): ]
f=f[:f.index('        CHECK(failed==(control')]+'''        CHECK(failed && starts==1 && steps==2 && !ends && visits==2 && observed && cut);
        CHECK(!G_Cod1ActorReserveSettled() && !gscPredictionCall && !live);
        printf("backend=%d stop_before_publish=1 partial_resume=1\\n",backend);
        G_Cod1NodeGraphStageClear();
'''+f[f.index('        g_frameSliceStage=G_FRAME_CLOSED;\n        ActorReserveClear'):]
f=f.replace('    puts("PASS typed PredictAnim VM waittill and post-End playback");','    CHECK(!fclose(values));puts("PASS private graph reads");')
for name,data in [('frame_probe.c',f.encode()),('session_probe.c',s.encode()),('input.local',clip),('vm_probe.c',vm)]:
    path=w/name
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
