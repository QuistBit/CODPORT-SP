from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0511')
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
# Service interposition is confined to this component. Drop, factory,
# dispatcher and VM code are consumed from the unmodified candidate.
full=(g/'gsc_host/g_cod1_entity_host.c').read_text(encoding="utf-8-sig")
import re
names=re.findall(r'^#define ([a-zA-Z_0-9]+) ',(w/'seams.inc').read_text(),re.M)
assert len(names)==len(set(names)) and len(names)>=10
token='#include "g_cod1_dropped_item.inc"'
full=change(full,token,'#include "seams.inc"\n'+token+'\n'+'\n'.join('#undef '+x for x in names))
put('harness.inc',full.encode())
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
obj=w/'game-correct/obj/game'
skip={'g_client','g_spawn','g_cod1_entity_host','g_cod1_gsc_test','gsc_fixture','gsc_session'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==54,len(objs)
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-correct/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
assets=json.loads(previous(480,'assets.json'))
for file,v in assets.items():assert pin((w.parent/'iteration-0418'/file).read_bytes())==v
source=json.loads(previous(507,'BUILD_INPUTS.json'))
for file in ['names.inc','switches.inc']:
    data=(w.parent/'iteration-0507'/file).read_bytes()
    assert pin(data)==source['generated'][file]
    put(file,data)
put('refs.json',(json.dumps(refs,indent=2,sort_keys=True)+'\n').encode())

samples=[]
def row(kind,stmt,ok=1,items=0):
    samples.append('{'+','.join([json.dumps(kind),json.dumps(stmt),str(ok),str(items)])+'}')
def call(hand='other',name='sample',speed='0'):
    return 'a DropWeapon("'+name+'","'+hand+'",'+speed+');'
row('none','a DropWeapon("none");')
row('none-extra','a DropWeapon("NoNe",5,"bad");')
row('nonempty',call(),1,1)
row('empty-hand',call('',speed='12'),1,1)
row('upper',call('LEFT','SAMPLE','-17'),1,1)
row('twice',call()+call('other',speed='47.25'),1,2)
row('none-before','a DropWeapon("none");'+call('other',speed='12'),1,1)
row('wrong-receiver','p DropWeapon("none");',0)
row('bad-name',call(name='missing'),0)
row('incomplete','a DropWeapon("sample","other");',0)
row('left-unavailable',call('left'),0)
row('right-unavailable',call('right'),0)
for label in ['registration','incomplete-queue','model','link','time','retired','mutate','model-after-link','foreign','unready','changed-host']:
    row(label,call(),0)
row('reuse',call('other',speed='12'),1,1)
row('full',call()*33,1,33)
put('samples.inc',(',\n'.join(samples)+'\n').encode())
original=json.loads((w/'REFERENCE.json').read_bytes())
cases=[r for r in original['rows'] if r['time']]
put('cases.inc',(',\n'.join('{'+str(v['speed'])+',{'+','.join(str(q)+'u' for q in v['velocity'])+'}}' for v in cases)+'\n').encode())

queue=json.loads((w/'QUEUE.json').read_bytes())['cases']
def cvalue(n):return str(n)+('u' if n>2147483647 else '')
def cfield(v):return '{'+','.join(map(cvalue,v))+'}' if type(v)==list else cvalue(v)
put('queue.inc',(',\n'.join('{'+','.join(cfield(q[f]) for f in ('player','one','two','rest','opening','stale','original','early_round','evict','stamp','think','clear'))+'}' for q in queue)+'\n').encode())
old=(w.parent/'iteration-0510/candidate-src/src/game/bg_cod1_drop_queue.h').read_text(encoding="utf-8-sig")
put('old.inc',old.replace('C1DQ_Plan','OldPlan').replace('c1dq','oldq').replace('BG_COD1_DROP_QUEUE_H','OLD_DROP_QUEUE_H').encode())
