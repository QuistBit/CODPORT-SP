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

recipe=previous_file(480,'fixture.py').replace('iteration-0480','iteration-0525').replace('iteration-0469','iteration-0525')
recipe=change(recipe,"'gsc_native_imports',","'g_cod1_gsc_test',")
recipe=change(recipe,'2417,2436','2558,2577')
recipe=change(recipe,'1428,1458','1473,1503')
last="part('g_cod1_gsc_test.c',1473,1503)"
recipe=change(recipe,last,last+"\npart('g_cod1_gsc_test.c',2578,2584)")
recipe=change(recipe,"put('support.inc',base+f(49,71)+portion(471,'probe.c',134,137)+f(176,178))","support=base+f(49,71)+portion(471,'probe.c',134,137)+f(176,178)")
exec(recipe)
a=support.decode()
a=a[:a.index(' *found=(!strcmp(n,"model")')]+''' *found=0;if(strcmp(k,"targetname"))return 1;
 *r=ref;
 if(!strcmp(n,"object"))r->slot=145;
 else if(!strcmp(n,"point"))r->slot=146;
 else if(!strcmp(n,"other"))r->slot=147;
 else if(!strcmp(n,"player"))r->slot=0;
 else return 1;
 *found=1;return 1;
'''+a[a.index('}\nstatic int record('):]
a=change(a,'(r->slot==144||r->slot==145)','((r->slot>=144&&r->slot<=147)||!r->slot)')
put('support.inc',a.encode())
old=json.loads(previous_file(513,'parts.json'))
assert [r[3] for r in old]==[r[3] for r in refs],(old,refs)
disk=change(previous_file(480,'filesystem.inc'),'!strncmp(path,"xanim/",6)','path&&*path')
disk=change(disk,'assert(f==C1CP47_F_RIGS);','assert(f==C1CP47_F_RIGS||f==C1CP47_F_TURRET);')
disk=change(disk,'}else if(op!=G_PRINT)', '''}else if(op==G_LINKENTITY||op==G_UNLINKENTITY){
        gentity_t*e=va_arg(ap,gentity_t*);
        assert(e==g_entities+145||e==g_entities+147);
        e->r.linked=(op==G_LINKENTITY);if(e->r.linked){e->r.linkcount++;e->s.solid=0;}
    }else if(op==G_CVAR_VARIABLE_INTEGER_VALUE){
        const char*name=va_arg(ap,const char*);
        assert(!strcmp(name,"savegame_loading"));result=0;
    }else if(op==G_MILLISECONDS)result=42;
    else if(op==G_GET_CONFIGSTRING){
        int num=va_arg(ap,int);char*text=va_arg(ap,char*);int cap=va_arg(ap,int);
        assert(num==CS_MODELS+1&&cap>=64);strcpy(text,COD1_TURRET_MODEL_ALIAS);
    }else if(op==G_SET_CONFIGSTRING){
        int num=va_arg(ap,int);const char*text=va_arg(ap,const char*);
        assert(!*text&&(num==CS_COD1_JUMPER||(num>=CS_COD1_TURRET_ACTORS&&num<CS_COD1_TURRET_ACTORS+MAX_COD1_TURRET_ACTORS)));
    }else if(op==G_ERROR){fprintf(stderr,"GAME %s\\n",va_arg(ap,const char*));abort();}
    else if(op!=G_PRINT)''')
put('filesystem.inc',disk.encode())
def cut(s,a,b):return s[s.index(a):s.index(b,s.index(a))]
def inc(k):return (w/k).read_text(encoding="utf-8-sig").strip()+'\n'
q=previous_file(480,'map.c')
q=change(q,'#include "support.inc"','''int fault;
#include "support.inc"
#include "samples.inc"
void expire_plan(void){validPlan=0;}
int select_commands(GscSession*,char*,size_t);''')
q=q[:q.index('    snprintf(ai,')]+r'''    snprintf(ai,sizeof(ai),"#using_animtree(\"generic_human\");\nmain(){level.a=self;a=%%%s;} precache(){} spawner(){}",row.name);
    snprintf(initScript,sizeof(initScript),"#using_animtree(\"generic_human\");\nmain(){}");
    int n=snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){%slevel.end=1;wait 0.05;}",samples[fault].script);
    CHECK(n>0&&n<sizeof(source));
'''+q[q.index('    initCalls=returns=commits='):]
q=change(q,'    CHECK(gsc_session_prepare_program(','''    CHECK(select_commands(s,error,sizeof(error)));
    CHECK(!select_commands(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(''')
q=q[:q.index('    int rc=gsc_session_start')]+r'''    int rc=gsc_session_start(s,id,17050,error,sizeof(error));
    GscSessionTiming timing;CHECK(gsc_session_timing(s,&timing));
    printf("vm=%d case=%d name=%s rc=%d state=%d reason=%s\n",backend,fault,samples[fault].name,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1&&!timing.busy);
    /* A retired plan also retires MAIN's task. No surviving 50ms wait,
       no script error. The host still must have refused before the store. */
    if(samples[fault].fault==3){CHECK(rc==1&&timing.state==GSC_SESSION_COMPLETED&&!error[0]);}
    else {CHECK(rc==samples[fault].ok&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));}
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
p=change(p,'#define G_Cod1GscPreparedBankCopy','#define G_Cod1GscPreparedActorLeaves ProbeLeaves\n#define G_Cod1GscPreparedBankCopy')
compare=previous_file(488,'compare.inc')
load=cut(compare,'static void load_test','    validations=accepted=invokes=')+'''    G_Cod1EntityMapReady();assert(cod1EntityReady);start_commands();
}
'''
p=p[:p.index('void map_observe(')]+'#include "observer.inc"\n'+load+cut(p,'void publish(','void prepared(')+cut(p,'int liveActor(const','int validate(')
p=change(p,'    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));','    load_test(&b);')
p+='''int validate(void *u,const GscEntityRef*r,uint64_t id,int now,char*why,size_t cap,int(*cur)(void*),void*p){abort();}
int invoke(void*u,const GscActorAnimationRequest*q,char*why,size_t cap,int(*cur)(void*),void*p){abort();}
'''
p=change(p,'#include "gsc_host/g_cod1_entity_host.c"','''#include <stdlib.h>
static unsigned allocations,window;
static void *ObservedMalloc(size_t n){allocations+=window;return malloc(n);}
#define malloc ObservedMalloc
#include "gsc_host/g_cod1_entity_host.c"
#undef malloc''')
p=change(p,'    assert(G_Cod1ActorPlacedMapResourcesLoad(b));','    load_placed();assert(G_Cod1ActorPlacedMapResourcesLoad(b));')
put('probe.c',p.encode())
v=change(previous_file(480,'vfs.py'),'len(runs)==22','len(runs)==196')
v=change(v,'print(line.decode().strip())','print(line.decode().strip(),flush=True)')
v=change(v,"if k.startswith('xanim/')","if k.startswith(('xanim/','weapons/sp/','xmodel/','xmodelparts/','animtrees/'))")
v=change(v,'obs=dict(cases=',"""assert runs[0][-1][2:]==[724,'1802594c187e14892a4e136fef6035a68ea8e83bc4533d4d744c42e9f7df2d10']
prev=json.loads(Path('../../../docs/optimization/native-game-runtime/evidence/iteration-0524/plain-clips.json').read_bytes())
prefix=digest(json.dumps(runs[0][:-1],separators=(',',':')).encode())
assert prefix==prev['sequence']
obs=dict(previous=prefix,cases=""")
put('vfs.py',v.encode())
