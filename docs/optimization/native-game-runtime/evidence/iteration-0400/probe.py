"""Compose the E0396 clip witness with the prediction graph consumer."""
import hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0400')
e=Path(__file__).resolve().parent
def read(name,sha):
    b=(w.parent/'iteration-0394'/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha
    return b
f=read('frame_clip.c','f1b85478bf16b28ddce885e88340bccdb2f9d6f51ab583ee3d6bd3f6b78f708b').decode()
s=read('session_clip.c','f8a47cd3c05d32d2d6dd3c64993212aa5b7404c4cad7381d173578fa51e65a6e')
clip=read('input.local','19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704')
s=s.decode().replace('t EndPrediction();','t PredictOriginAndAngles(); t setorigin((5,0,0)); t EndPrediction();')
s=s.replace('    char code[768];','    char code[1200];')
s=s.replace('        "watch(t){',r'''        "contact(t){ t waittill(\"groundEntChanged\",arg); if(isdefined(arg)) t setorigin((8,0,0)); t setorigin((6,0,0)); }"
        "watch(t){''').replace('thread watch(t);','thread watch(t); thread contact(t);')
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
f=f.replace('    Resources();','    Resources();SetPhysics();BindGraph();Facing();')
f=f.replace('    if(copy.method==GSC_ACTOR_BEGIN_PREDICTION)', '    if(copy.method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES){ObserveMovement();return;}\n    if(copy.method==GSC_ACTOR_BEGIN_PREDICTION)')
f=f.replace('int main(void) {','int main(int argc,char **argv) {').replace('    for(backend=', '''    CHECK(argc==2 && (values=fopen(argv[1],"wb"))!=NULL);
    for(backend=''')
f=f.replace('void ObserveFence(void) {','static void ObserveMovement(void);\nvoid ObserveFence(void) {')
f=f.replace('CHECK(origins-before==2);','if(request->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES)CHECK(origins-before==2);')
f=f.replace('    if(value==4) {','''    if(value==5){CheckPublished();return 1;}
    if(value==6){CHECK(!groundWake && observed && fault && ends==1);++groundWake;return 1;}
    if(value==4) {''').replace('        VerifyClock(.53f,0);','        CheckRestored();VerifyClock(.53f,0);',1)
f=f.replace('    for(backend=','    int which,tests[]={0,1,2,8,13,14,17,18,19};\n    for(backend=')
f=f.replace('for(control=0;control==0;control++) {','for(which=0;which<9;which++) {\n        fault=tests[which];')
f=f[:f.index('            const char *why=control')]+'''            const char *why="PredictOriginAndAngles publication refused";
'''+f[f.index('            if(!why'): ]
f=f[:f.index('        CHECK(failed==(control')]+'''        CHECK(failed==(fault==8 || fault==13 || fault==17 || fault==19));
        CHECK(starts==1 && cut && !gscPredictionCall && !live && !cod1GraphBusy);
        CHECK(traced==(fault?3:2) && queried==!!fault);
        if(failed){
            CHECK(!ends && visits==2 && !observed && !groundWake && steps==2);
            CHECK(nodes[273].oldPhase==.53f && nodes[273].currentWeight==.5f);
            CHECK(callback==(fault==17 || fault==19));
        }else CHECK(visits==4 && steps==3 && ends==1 && wake==1 && observed==1 &&
                    groundWake==!!fault && G_Cod1ActorReserveSettled());
        printf("backend=%d case=%d published=%d ground=%d note=%d callback=%d partial=1\\n",
               backend,fault,observed,groundWake,wake,callback);
        G_Cod1NodeGraphStageClear();
'''+f[f.index('        g_frameSliceStage=G_FRAME_CLOSED;\n        ActorReserveClear'):]
f=f.replace('    puts("PASS typed PredictAnim VM waittill and post-End playback");','    CHECK(!fclose(values));puts("PASS movement and ground notification");')
for name,data in [('frame_probe.c',f.encode()),('session_probe.c',s.encode()),('input.local',clip)]:
    path=w/name
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
