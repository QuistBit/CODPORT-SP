from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0506')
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
put('entity.inc',a.encode())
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
    CHECK(rc==(scenario==0||scenario==1));
    CHECK(reads==releases);
    complete(scenario);
    CHECK(gsc_session_destroy(s,NULL,0));
    retired();
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    begin_test();
    for(backend=0;backend<2;backend++)for(scenario=0;scenario<12;scenario++)run();
    puts("PASS 24");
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
sites=json.loads(previous(504,'SITES.json'))
models=json.loads(previous(504,'SORT.json'))
allcalls=[]
for level,model in models['levels'].items():
    raw=(w.parent/'iteration-0504'/(level+'.sorted')).read_bytes()
    n=model['count']
    assert pin(raw[:116*n])==model['sorted'] and pin(raw[116*n:])==model['order']
    for i,k,group,depth,bits in model['targets']:allcalls.append(f'{{"{level}",{n},{i},{k},{bits}u}}')
assert len(allcalls)==23
put('cases.inc',(',\n'.join(allcalls)+'\n').encode())
put('refs.json',(json.dumps(refs,indent=2,sort_keys=True)+'\n').encode())
old=json.loads((w/'ORIGINAL.json').read_bytes())
samples=[]
for row in old['cases']:
    ops=[n for k,n,b in row['writes'] if k=='sentient' and b==4]
    assert len(ops)==len(row['writes']) and 1<=len(ops)<=4
    samples.append('{'+','.join(str(v)+'u' for v in [row['start'],row['slot'],row['radius'],*row['values'],len(ops)])+',{'+','.join(map(str,ops))+'}}')
assert len(samples)==18
put('secondary.inc',(',\n'.join(samples)+'\n').encode())
reg=(g/'gsc_host/g_cod1_actor_registry.inc').read_text(encoding="utf-8-sig")
part=reg[reg.index('static const char*SentientChainWrite('):reg.index('const char*G_Cod1SentientSetFriendlyChain(')]
part=change(part,'SentientChainWrite','ObservedChainWrite')
for key,v,n in [('node0044','node.slot',68),('rawGoal.node004c','node.slot',76),
                ('defaults.goalradius','radius',24),('defaults.goalradiusSquared','square',28)]:
    part=change(part,'s->'+key+'='+v+';','s->'+key+'=(mark_store('+str(n)+'),'+v+');')
put('trace.inc',part.encode())
