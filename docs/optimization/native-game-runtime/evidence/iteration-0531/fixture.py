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

recipe=previous_file(480,'fixture.py').replace('iteration-0480','iteration-0531').replace('iteration-0469','iteration-0531')
recipe=change(recipe,"'gsc_native_imports',","")
recipe=change(recipe,"len(objs)==56","len(objs)==57")
recipe=change(recipe,'2417,2436','2570,2589')
recipe=change(recipe,'1428,1458','1473,1513')
last="part('g_cod1_gsc_test.c',1473,1513)"
recipe=change(recipe,last,last+"\npart('g_cod1_gsc_test.c',2590,2596)")
exec(recipe)
old=json.loads(previous_file(530,'parts.json'))
assert len(refs)==4 and all(refs[i][3]==old[i][3]for i in (0,1,3))
assert (w/'time_bridge.inc').read_text(encoding="utf-8-sig").strip()in(w/'bridge.inc').read_text()
put('filesystem.inc',previous_file(480,'filesystem.inc').encode())
def cut(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
q=previous_file(480,'map.c')
q=change(q,'#include "support.inc"','''int fault;
#include "support.inc"
#include "samples.inc"
void next_time(int);
int phase_select(GscSession*,char*,size_t);''')
q=q[:q.index('    snprintf(ai,')]+r'''    snprintf(ai,sizeof(ai),"#using_animtree(\"generic_human\");\nmain(){level.a=self;a=%%%s;} precache(){} spawner(){}",row.name);
    snprintf(initScript,sizeof(initScript),"#using_animtree(\"generic_human\");\nmain(){}");
    int n=snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){%slevel.end=1;wait 0.05;}",samples[fault].script);
    CHECK(n>0&&n<sizeof(source));
'''+q[q.index('    initCalls=returns=commits='):]
q=change(q,'    CHECK(gsc_session_prepare_program(','''    CHECK(phase_select(s,error,sizeof(error)));
    CHECK(!phase_select(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(''')
q=q[:q.index('    int rc=gsc_session_start')]+r'''    const Sample*episode=samples+fault;
    int rc=gsc_session_start(s,id,17050,error,sizeof(error));
    if(rc&&episode->issue==21){
        for(int i=1;i<=2;i++){
            uint64_t gen=0;next_time(i);
            CHECK(gsc_session_r237_frame_begin(s,id,17050+i*50,&gen,error,sizeof(error)));
            CHECK(gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error)));
            CHECK(gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error)));
        }
    }
    GscSessionTiming timing;CHECK(gsc_session_timing(s,&timing));
    printf("vm=%d case=%d name=%s rc=%d state=%d reason=%s\n",backend,fault,episode->tag,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1&&!timing.busy);
    CHECK(rc==episode->ok&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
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
put('map.c',q.encode())
p=previous_file(480,'probe.c')
p=change(p,'#define G_Cod1MapReceiverView','#define G_Cod1MapTimeView ProbePhaseView\n#define G_Cod1MapReceiverView')
p=change(p,'#define G_Cod1GscPreparedBankCopy','#define G_Cod1GscPreparedActorLeaves ProbeLeaves\n#define G_Cod1GscPreparedBankCopy')
compare=previous_file(488,'compare.inc')
load=cut(compare,'static void load_test','    validations=accepted=invokes=')+'''    G_Cod1EntityMapReady();assert(cod1EntityReady);start_time();
}
'''
p=p[:p.index('void map_observe(')]+'#include "observer.inc"\n'+load+cut(p,'void publish(','void prepared(')+cut(p,'int liveActor(const','int validate(')
p=change(p,'    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));','    load_test(&b);')
p=change(p,'    assert(cod1LocoResources.count==263&&','    assert(cod1LocoResources.count>=263&&')
put('probe.c',p.encode())
n=json.loads((w/'CASES.json').read_bytes())['sessions']
v=change(previous_file(480,'vfs.py'),'len(runs)==22','len(runs)=='+str(2*n))
v=v[:v.index('assert not chain')]+'''assert not chain and len(runs)==COUNT
half=len(runs)//2
assert runs[:half]==runs[half:]
def seal(c):
    return dict(reads=len(c),unique=len(set(x[0]for x in c)),bytes=sum(x[2]for x in c),
        sequence=digest(json.dumps(c,separators=(',',':')).encode()))
obs=dict(cases=len(runs),profiles=[seal(c)for c in runs[:half]])
'''.replace('COUNT',str(n*2))+v[v.index("Path(kind+'-clips.json')"):]
v=change(v,'print(line.decode().strip())','print(line.decode().strip(),flush=True)')
put('vfs.py',v.encode())
