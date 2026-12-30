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

recipe=previous_file(480,'fixture.py').replace('iteration-0480','iteration-0519').replace('iteration-0469','iteration-0519')
recipe=change(recipe,"'gsc_native_imports',","'g_client',")

recipe=change(recipe,'2417,2436','2524,2543')
recipe=change(recipe,'1428,1458','1472,1502')
last="part('g_cod1_gsc_test.c',1472,1502)"
recipe=change(recipe,last,last+"\npart('g_cod1_gsc_test.c',2544,2550)")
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
old=json.loads(previous_file(515,'parts.json'))
assert [r[3] for r in old]==[r[3] for r in refs],(old,refs)

def cut(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
def inc(k):return (w/k).read_text(encoding="utf-8-sig").strip()+'\n'
fs=previous_file(480,'filesystem.inc')
fs=fs[:fs.index('    }else if(op!=G_PRINT)')]+inc('config.inc')+fs[fs.index('    va_end'):]
put('filesystem.inc',('static void config_op(int,int,char*,int);\nextern unsigned plannedWarn;\nextern int observing;\n'+fs).encode())
q=previous_file(480,'map.c')
q=change(q,'#include "support.inc"','''int fault;
#include "support.inc"
#include "samples.inc"
void begin_table(void);''')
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
put('map.c',q.encode())
p=previous_file(480,'probe.c')
p='#define G_Cod1PlayerShellshock ProbePlayerShellshock\n'+p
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
put('probe.c',p.encode())
v=change(previous_file(480,'vfs.py'),'len(runs)==22','len(runs)==54')
v=change(v,"if k.startswith('xanim/')","if k.startswith(('xanim/','weapons/sp/'))")
v=change(v,'obs=dict(cases=',"""definitions=json.loads(Path('BANK.json').read_bytes())['definitions']
assert [[r[0],r[2],r[3]] for r in runs[0][-48:]]==definitions
obs=dict(cases=""")
v=change(v,'digest(key.encode())',"digest((key[11:] if key.startswith('weapons/sp/') else key).encode())")
v=change(v,'print(line.decode().strip())','print(line.decode().strip(),flush=True)')
put('vfs.py',v.encode())
oldpath='src/game/gsc_host/g_cod1_ammo_inventory.inc'
raw=(w.parent/'iteration-0518/candidate-src'/oldpath).read_bytes()
assert hashlib.sha256(raw).hexdigest()==json.loads((w.parent/'iteration-0518/game-inputs.json').read_bytes())[oldpath]['sha256']
old=cut(raw.decode('utf-8-sig'),'static int AmmoInventoryProject(','/* Compare relevant fields')
put('reference.inc',old.replace('AmmoInventoryProject(', 'BeforeStockProjection(').encode())
