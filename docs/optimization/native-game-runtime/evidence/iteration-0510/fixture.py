from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0510')
ev=Path('docs/optimization/native-game-runtime/evidence')
g=w/'candidate-src/src/game'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
refs={}
def previous(n,f):
    p=ev/f'iteration-{n:04d}'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(d)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    refs[str(n)+'/'+f]=pin(d)
    return d.decode()
def change(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)
def slice_prior(n,f,a,z):
    return ''.join(previous(n,f).splitlines(keepends=True)[a-1:z]).encode()
put('surround.inc',previous(505,'surround.inc').encode())
client=previous(505,'fixture.py')
exec(client[client.index('raw=(g/'):client.index("obj=w/")])
a=previous(505,'probe.c')
a=a[a.index('#include "gsc_host'):a.index('static void cycle(')]
a=a.replace('qboolean ProbeMapEntities(void){return world?qtrue:qfalse;}','qboolean ProbeMapEntities(void){return G_Cod1MapEntities();}')
a=a.replace('    G_Cod1EntityMapReady();','    cod1EntityEpoch=77;\n    G_Cod1EntityMapReady();')
a=a.replace('#include "gsc_host/g_cod1_entity_host.c"','#include "harness.inc"')
put('entity.inc',a.encode())
# Service seams at the include boundaries, no edits within the tested action.
full=(g/'gsc_host/g_cod1_entity_host.c').read_text(encoding="utf-8-sig")
look=(g/'gsc_host/g_cod1_actor_look_host.inc').read_text(encoding="utf-8-sig")
full=change(full,'#include "g_cod1_actor_look_host.inc"','#include "test-look.inc"')
look=change(look,'static int ActorLookScope(C1ALCall*c){','''static int controlled_bank(uint64_t);
#define TurretAnimationMapCurrent controlled_bank
static int ActorLookScope(C1ALCall*c){''')
look=change(look,'#include "g_cod1_actor_action.inc"','''#include "seams.inc"
#include "g_cod1_actor_action.inc"
#undef CW_Get
#undef CW_Find
#undef CW_RegistryRevision
#undef ActorLookTagMatrix
#undef ActorLookPrepareQuery
#undef trap_Cod1LocationTrace
#undef trap_Cod1SpatialArea
#undef TurretAnimationMapCurrent''')
put('harness.inc',full.encode())
put('test-look.inc',look.encode())
fs=previous(480,'fixture.py')
exec(fs[fs.index('f=lambda'):fs.index('private={}')].replace('portion(','slice_prior(').replace("put('support.inc',","base_data=(").replace("put('select.inc',","select_data=(").replace("put('admit.inc',","admit_data=("))
q=base_data.decode()
q=change(q,' *found=(!strcmp(n,"model")', ''' if(!strcmp(n,"player")&&!strcmp(k,"targetname")){
 extern int current_player(GscEntityRef*);
 *found=current_player(r);return *found;}
 *found=(!strcmp(n,"model")''')
q=change(q,' return r->epoch==77&&r->generation==3', ''' if(!r->slot){GscEntityRef live;extern int current_player(GscEntityRef*);
 return current_player(&live)&&!memcmp(&live,r,sizeof(live));}
 return r->epoch==77&&r->generation==3''')
put('support.inc',q.encode())
put('select.inc',select_data)
put('admit.inc',admit_data)
m=previous(480,'map.c')
m=change(m,'#include "support.inc"','#include "support.inc"\n#include "hooks.inc"')
m=m[:m.index('    snprintf(ai,')]+'''    snprintf(ai,sizeof(ai),"#using_animtree(\\"generic_human\\");\\nmain(){level.a=self;a=%%%s;} precache(){} spawner(){}",row.name);
    snprintf(initScript,sizeof(initScript),"#using_animtree(\\"generic_human\\");\\nmain(){a=%%%s;}",row.name);
    script_text(source,sizeof(source),scenario,row.name);
'''+m[m.index('    initCalls=returns=commits='):]
m=change(m,'    CHECK(gsc_session_prepare_program(','''    setup_methods(s,error,sizeof(error));
    CHECK(gsc_session_prepare_program(''')
m=m[:m.index('    int rc=gsc_session_start')]+'''    int rc=gsc_session_start(s,id,17050,error,sizeof(error));
    GscSessionTiming timing;CHECK(gsc_session_timing(s,&timing));
    printf("vm=%d case=%d rc=%d state=%d reason=%s\\n",backend,scenario,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1&&!timing.busy);
    CHECK(rc==(sample[scenario].ok));
    CHECK(reads==releases);
    complete(scenario);
    CHECK(gsc_session_destroy(s,NULL,0));
    retired();
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    inventory();begin_test();
    for(backend=0;backend<2;backend++)for(scenario=0;scenario<SAMPLE_COUNT;scenario++)run();
    printf("PASS %d\\n",2*(int)SAMPLE_COUNT);
    return 0;
}
'''
put('map.c',m.encode())
obj=w/'game-fields/obj/game'
skip={'g_client','g_spawn','g_cod1_entity_host','g_cod1_gsc_test','gsc_fixture','gsc_session'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==54,len(objs)
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
assets=json.loads(previous(480,'assets.json'))
for file,v in assets.items():assert pin((w.parent/'iteration-0418'/file).read_bytes())==v
source=json.loads(previous(507,'BUILD_INPUTS.json'))
for file in ['names.inc','switches.inc']:
    data=(w.parent/'iteration-0507'/file).read_bytes()
    assert pin(data)==source['generated'][file]
    put(file,data)
put('refs.json',(json.dumps(refs,indent=2,sort_keys=True)+'\n').encode())
rows=[]
original=json.loads((w/'REFERENCE.json').read_bytes())['rows']
byname={k['label']:k for k in original}
def sample(name,ok,stmt='a melee();',key='first'):
    k=byname[key]
    def u(v):return '{'+','.join(str(x)+'u' for x in v)+'}'
    rows.append('{'+','.join([json.dumps(stmt),str(int(ok)),json.dumps(name),str(original.index(k)),
                  u(k['target'] or [0,0,0]),u(k['trace'][1]),u(k['area'][0]),u(k['area'][1])])+'}')
sample('first',1)
sample('same',1,'a melee();a melee();')
sample('cross',1,'a melee();a shoot();')
sample('previous',1)
sample('cached',1,key='cached')
sample('target',1,key='target')
sample('coincident',1,key='coincident')
sample('clear',1,key='clear')
sample('surface',1,key='surface')
sample('extra',1,'a melee(4, "name", (2,1,1));')
sample('other-trigger',1)
sample('player',0,'p melee();')
for name in ['no-bank','unknown','no-asset','unmapped','stale-resource','stale-row','no-tag','no-eye','no-pose',
       'retired-pose','changed-request','changed-owner','retired-time','retired-resource','failed-trace','nan-trace',
       'wrong-version','solid','hit-object','impact','trigger','bad-area','failed-area','changed-area',
       'retired-area','reused-during-trace','current-other','old-target','bad-end','bad-part','wrong-name','wrong-mask']:
    sample(name,0)
sample('shoot-refused',0,'a shoot();')
sample('shoot-prior',1,'a shoot();a melee();')
sample('reallocated',1)
put('samples.inc',(',\n'.join(rows)+'\n').encode())
