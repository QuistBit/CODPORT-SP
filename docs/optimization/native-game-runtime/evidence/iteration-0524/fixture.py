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

recipe=previous_file(480,'fixture.py').replace('iteration-0480','iteration-0524').replace('iteration-0469','iteration-0524')
recipe=change(recipe,"'gsc_native_imports',","'g_cod1_gsc_test',")
recipe=change(recipe,'2417,2436','2558,2577')
recipe=change(recipe,'1428,1458','1473,1503')
last="part('g_cod1_gsc_test.c',1473,1503)"
recipe=change(recipe,last,last+"\npart('g_cod1_gsc_test.c',2578,2584)")
recipe=change(recipe,"put('support.inc',base+f(49,71)+portion(471,'probe.c',134,137)+f(176,178))","support=base+f(49,71)+portion(471,'probe.c',134,137)+f(176,178)")
exec(recipe)
a=support.decode()
a=a[:a.index(' *found=(!strcmp(n,"model")')]+''' *found=0;if(strcmp(k,"targetname"))return 1;
 if(n[0]=='s'&&n[1]>='0'&&n[1]<='9'&&!n[2]){extern void marker(int);marker(n[1]-'0');return 1;}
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
disk=change(disk,'}else if(op!=G_PRINT)', '''}else if(op==G_LINKENTITY||op==G_UNLINKENTITY){
        extern void linked(gentity_t*,int);
        linked(va_arg(ap,gentity_t*),op==G_LINKENTITY);
    }else if(op==G_CVAR_VARIABLE_INTEGER_VALUE){
        const char*name=va_arg(ap,const char*);
        assert(!strcmp(name,"savegame_loading"));result=0;
    }else if(op==G_MILLISECONDS)result=42;
    else if(op==G_COD1_SPATIAL_POINT_TRACE){
        extern int controlled(const cod1SpatialTraceQuery_t*,trace_t*);
        const cod1SpatialTraceQuery_t*q=va_arg(ap,const cod1SpatialTraceQuery_t*);
        trace_t*t=va_arg(ap,trace_t*);
        result=controlled(q,t);
    }else if(op==G_ERROR){
        fprintf(stderr,"GAME: %s\\n",va_arg(ap,const char*));abort();
    }else if(op!=G_PRINT)''')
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
    int n=snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){%slevel.end=1;wait 0.05;}\nqueued(){v=getent(\"point\",\"targetname\");v endon(\"death\");v waittill(\"damage\",take,a);if(take==30&&a==level.a)z=getent(\"s6\",\"targetname\");}\nobserve_damage(){v=getent(\"point\",\"targetname\");v waittill(\"damage\",take,a);if(take==30&&a==level.a)z=getent(\"s7\",\"targetname\");}\nobserve_death(){v=getent(\"point\",\"targetname\");v waittill(\"death\",a);if(a==level.a)z=getent(\"s8\",\"targetname\");}",samples[fault].script);
    CHECK(n>0&&n<sizeof(source));
'''+q[q.index('    initCalls=returns=commits='):]
q=change(q,'    CHECK(gsc_session_prepare_program(','''    CHECK(select_commands(s,error,sizeof(error)));
    CHECK(!select_commands(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(''')
q=q[:q.index('    int rc=gsc_session_start')]+r'''    int rc=gsc_session_start(s,id,17050,error,sizeof(error));
    GscSessionTiming timing;CHECK(gsc_session_timing(s,&timing));
    printf("vm=%d case=%d name=%s rc=%d state=%d reason=%s\n",backend,fault,samples[fault].name,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1&&!timing.busy);
    CHECK(rc==(!samples[fault].issue));
    CHECK(timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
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
p=change(p,'    assert(G_Cod1ActorPlacedMapResourcesLoad(b));','    load_events();assert(G_Cod1ActorPlacedMapResourcesLoad(b));')
put('probe.c',p.encode())
v=change(previous_file(480,'vfs.py'),'len(runs)==22','len(runs)==56')
v=change(v,'print(line.decode().strip())','print(line.decode().strip(),flush=True)')
v=change(v,"if k.startswith('xanim/')","if k.startswith(('xanim/','weapons/sp/','xmodel/','xmodelparts/','animtrees/'))")
v=change(v,'obs=dict(cases=',"""assert len(runs[0])==313
prev=json.loads(Path('../../../docs/optimization/native-game-runtime/evidence/iteration-0517/plain-clips.json').read_bytes())
prefix=digest(json.dumps(runs[0][-263:],separators=(',',':')).encode())
assert prefix==prev['sequence']
obs=dict(previous=prefix,cases=""")
put('vfs.py',v.encode())
