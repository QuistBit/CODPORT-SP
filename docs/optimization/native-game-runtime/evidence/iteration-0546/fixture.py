from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
def previous_file(i,name):
    f=ev/f'iteration-{i:04d}'/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
def change(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)

recipe=previous_file(480,'fixture.py').replace('iteration-0480','iteration-0546').replace('iteration-0469','iteration-0546')
recipe=change(recipe,"'gsc_native_imports',","'g_client',")

recipe=change(recipe,'2417,2436','2584,2603')
recipe=change(recipe,'1428,1458','1473,1490')
last="part('g_cod1_gsc_test.c',1473,1490)"
recipe=change(recipe,last,last+"\npart('g_cod1_gsc_test.c',1492,1497)\npart('g_cod1_gsc_test.c',1504,1513)\npart('g_cod1_gsc_test.c',2604,2610)")
def transform(name,data):
    if name=='support.inc':
        t=data.decode()
        t=change(t,'*r=ref;if(!strcmp(n,"actor"))r->slot++;','*r=ref;if(!strcmp(n,"model")){r->slot=0;r->generation=1;}')
        t=change(t,'r->generation==3&&(r->slot==144||r->slot==145)','((r->generation==3&&r->slot==144)||(r->generation==1&&r->slot==0))')
        t=change(t,'static GscSession *make(void){','''int record_effect(void*,uint64_t,int,const GscShellshockEvent*,char*,size_t);
static GscSession *make(void){
 GscSessionShellshockHost effect={NULL,record_effect};''')
        t=change(t,'&console,'+13*'NULL,','&console,'+6*'NULL,'+'&effect,'+6*'NULL,')
        t=change(t,'static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}', 'int observed_player(void*,const GscPlayerNativeRequest*,GscPlayerNativeResult*,char*,size_t,int(*)(void*),void*);')
        return t.encode()
    if name=='select.inc':return change(data,b'{NULL,player}',b'{NULL,observed_player}')
    return data
recipe=change(recipe,'def put(name,data):','def put(name,data):\n    data=transform(name,data)')
exec(recipe)
old=json.loads(previous_file(520,'parts.json'))
assert [r[3] for r in [old[0],old[1],old[-1]]]==[r[3] for r in [refs[0],refs[1],refs[-1]]] and len(refs)==6
for f in ['config.inc','monitor.inc','server.c','life.c','REFERENCE.json']:
    put(f,previous_file(520,f).encode())

def cut(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
def inc(k):return (w/k).read_text(encoding="utf-8-sig").strip()+'\n'
fs=previous_file(480,'filesystem.inc')
fs=fs[:fs.index('    }else if(op!=G_PRINT)')]+inc('config.inc')+fs[fs.index('    va_end'):]
put('filesystem.inc',('static int model_op(int,const void*,void*);\nstatic void config_op(int,int,char*,int);\nextern unsigned plannedWarn;\nextern int observing;\n'+fs).encode())
q=previous_file(480,'map.c')
q=change(q,'#include "support.inc"','''int fault;
#include "support.inc"
#include "samples.inc"
void begin_table(void);void next_model_frame(int);''')
q=q[:q.index('    snprintf(ai,')]+r'''    snprintf(ai,sizeof(ai),"#using_animtree(\"generic_human\");\nmain(){level.a=self;a=%%%s;} precache(){} spawner(){}",row.name);
    snprintf(initScript,sizeof(initScript),"#using_animtree(\"generic_human\");\nmain(){}");
    int n=snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){%slevel.end=1;wait 0.05;}",samples[fault].script);
    CHECK(n>0&&n<sizeof(source));
'''+q[q.index('    initCalls=returns=commits='):]
q=change(q,'    CHECK(gsc_session_prepare_program(','''    CHECK(gsc_session_select_map_player_methods(s,error,sizeof(error)));
    CHECK(!gsc_session_select_map_player_methods(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(''')
q=q[:q.index('    int rc=gsc_session_start')]+r'''    begin_table();
    int rc=gsc_session_start(s,id,17050,error,sizeof(error));
    if(!samples[fault].start){
        CHECK(rc);
        for(int frame=1;frame<=2;frame++){
            next_model_frame(frame);
            CHECK(gsc_session_r237_frame_begin(s,id,17050+50*frame,&gen,error,sizeof(error)));
            rc=gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error));
            if(!rc)break;
            rc=gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
            if(!rc)break;
        }
    }
    GscSessionTiming timing;CHECK(gsc_session_timing(s,&timing));
    printf("vm=%d case=%d name=%s rc=%d state=%d reason=%s\n",backend,fault,samples[fault].name,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1&&!timing.busy);
    CHECK(rc==samples[fault].ok&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
    CHECK(reads==releases);
    finish();CHECK(gsc_session_destroy(s,NULL,0));
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);scenario=3;
    for(backend=0;backend<2;backend++)for(fault=0;fault<SAMPLE_COUNT;fault++)run();
    printf("PASS %u\n",2*(unsigned)SAMPLE_COUNT);
    return 0;
}
'''
q=change(q,'#include "admit.inc"','''#include "admit.inc"
    extern const GscEntityFieldHost *G_Cod1ActorTrainingFieldHost(void);
    h.fields=*G_Cod1ActorTrainingFieldHost();''')
q=q.replace('abort();','fprintf(stderr,"unavailable map service %d\\n",__LINE__);abort();')
q=change(q,'    CHECK(n>0&&n<sizeof(source));',r'''    CHECK(n>0&&n<sizeof(source));
    if(fault>=66&&fault<82){
        int kind=(fault-66)%4;
        const char*delay=kind==2?"wait 0.05;":kind==3?"wait 0;":"";
        int m=snprintf(source+n,sizeof(source)-n," nest(p){thread setup(p);} setup(p){%sp setViewmodel(\"%s\");}",delay,samples[fault].arg);
        CHECK(m>0&&m<sizeof(source)-n);
    }''')
q=change(q,'#include "select.inc"', '''#include "select.inc"
    CHECK(gsc_session_select_r243_same_bucket_wait(s,error,sizeof(error)));''')
q=change(q,'h.placed_init_initial=1;', 'h.placed_init_initial=(fault>=45&&fault<66);')
q=change(q,'    GscPlacedInitRun trace={0};initCalls++;','''    if(samples[fault].fault==22)retire_at=backend+1;
    if(fault<45||fault>=66)return ok;
    GscPlacedInitRun trace={0};initCalls++;''')
q=change(q,'initCalls==1&&returns==1','initCalls==(fault>=45&&fault<66)&&returns==initCalls')
q=change(q,'static int initCalls,returns;', '''static int initCalls,returns,retire_at,attempts;
static int root_plan(void*u,uint64_t epoch,uint64_t receipt){
    if(retire_at&&++attempts>=retire_at)return 0;
    return plan(u,epoch,receipt);
}''')
q=change(q,'GscSessionScriptRootsPlan roots={77,37,NULL,plan,','GscSessionScriptRootsPlan roots={77,37,NULL,root_plan,')
q=change(q,'static void run(void){','static void run(void){ retire_at=attempts=0;')
q=change(q,'    finish();CHECK(gsc_session_destroy(s,NULL,0));','''    if(samples[fault].fault==22)CHECK(retire_at&&attempts==retire_at);
    finish();CHECK(gsc_session_destroy(s,NULL,0));''')
put('map.c',q.encode())
p=previous_file(480,'probe.c')
p='#define G_Cod1MapModelStarting ProbeMapStarting\n#define G_Cod1PlayerShellshock ProbePlayerShellshock\n'+p
p=change(p,'#define G_Cod1GscPreparedBankCopy','#define G_Cod1GscPreparedActorLeaves ProbeLeaves\n#define G_Cod1GscPreparedBankCopy')
compare=previous_file(488,'compare.inc')
load=cut(compare,'static void load_test','    validations=accepted=invokes=')+'''    G_Cod1EntityMapReady();assert(cod1EntityReady);start_player();
}
'''
p=p[:p.index('void map_observe(')]+'#include "monitor.inc"\n#include "observer.inc"\n'+load+cut(p,'void publish(','void prepared(')+cut(p,'int liveActor(const','int validate(')
p=change(p,'static int (*lastCurrent)(void*);\nstatic void *lastNonce;\n','')
p=change(p,'    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));','    load_test(&b);')
p+='''int validate(void *u,const GscEntityRef*r,uint64_t id,int now,char*why,size_t cap,int(*cur)(void*),void*p){abort();}
int invoke(void*u,const GscActorAnimationRequest*q,char*why,size_t cap,int(*cur)(void*),void*p){abort();}
'''
native='    assert(G_Cod1ActorInitializeNativeData(&lease,0,0,NULL,0));'
p=change(p,native,'')
mark='    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[0].tree);'
p=change(p,mark,mark+'\n'+native+'\n    stage_actor();')
put('probe.c',p.encode())

t=(w/'candidate-src/src/game/gsc_host/g_cod1_gsc_test.c').read_bytes()
a=t.index(b'int G_Cod1MapModelStarting(uint64_t epoch) {')
put('starting.inc',t[a:t.index(b'\n}',a)+2]+b'\n')
v=previous_file(480,'vfs.py')
v=change(v,"if k.startswith('xanim/')","if k.startswith(('xanim/','xmodel/','xmodelparts/'))")
v=change(v,'print(line.decode().strip())','print(line.decode().strip(),flush=True)')
v=v[:v.index('assert not chain')]+'''assert not chain and len(runs)==166
assert runs[:83]==runs[83:]
clips=runs[0][:263]
assert all(run[:263]==clips for run in runs)
assert digest(json.dumps(clips,separators=(',',':')).encode())=='fffca0ec47a48f1350008efd79c4c5f38872ebc217e95258334282b158e0fe11'
extra=[run[263:] for run in runs]
assert all(len(p) in (0,2) for p in extra)
models={p[0][0]:p for p in extra if p}
assert set(models)=={t['label'] for t in json.loads(Path('REFERENCE.json').read_bytes())['choices']}
assert all(not p or p==models[p[0][0]] for p in extra)
obs=dict(cases=len(runs),reads=sum(len(run) for run in runs),unique=len(cache),extra=models,
    bytes=sum(c[2] for run in runs for c in run),sequence=digest(json.dumps(runs,separators=(',',':')).encode()))
Path(kind+'-clips.json').write_bytes((json.dumps(obs,indent=2)+'\\n').encode())
'''
put('vfs.py',v.encode())
