from pathlib import Path
import runpy,json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
d=ev/'iteration-0496'
w=Path('build/native-game-runtime/iteration-0497')
prev=w.parent/'iteration-0496'
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def get(k):
    x=(d/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(x)==read(d/'MANIFEST.json')['files'][k]
    return x.decode()
def text(p):return p.read_text(encoding="utf-8-sig")
def put(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def once(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)
get('fixture.py')
src=runpy.run_path(str(d/'fixture.py'),run_name='verify')
get('prepare.py')
inputs=runpy.run_path(str(d/'prepare.py'),run_name='verify')
s=inputs['root']
compiled=inputs['after']
base=json.loads(get('BUILD_INPUTS.json'))
assert inputs['aggregate'](compiled)==base['source']['after']
for name in ['probe.c','server.inc','history.inc','publish.inc','send.inc','frame.inc','objects.rsp','bridge.inc','admit.inc','support.inc','select.inc']:
    put(name,(prev/name).read_bytes())
put('map.c',once(text(prev/'map.c'),'fault<6','fault<9'))
put('filesystem.inc',once(text(prev/'filesystem.inc'),'e==g_entities+144','e==g_entities+144+unlinks'))
cmp=once(get('compare.inc'),'void EndMap(void){',text(where/'retire.inc')+'\nvoid EndMap(void){')
cmp=once(cmp,' c1XAnimTree_t*t=&cod1ActorXAnim[1].tree,*live=', ''' if(unlinks==2){
    assert(!accept&&!BodyReleaseValid(&key)&&!BodyReleaseDeferred(&key,switched,NULL));
    assert(cod1MapTrees.deferred[1].used&&cod1ActorXAnim[1].tree.live==10);return 0;
 }
 c1XAnimTree_t*t=&cod1ActorXAnim[1].tree,*live=''')
put('compare.inc',cmp)
st=get('server.c')
st=once(st,'static int reads,loading,cancelled;', '''static int reads,loading,cancelled;
#include "../qcommon/cod1_shared_dobj.h"
extern void RetireNew(void);
extern void ProjectBank(c1spObject_t*,c1spRow_t*);
extern void ReadInitial(const entityState_t*,const c1spObject_t*);
extern void ReadAfter(const entityState_t*,int,int,int,int);
extern void ReadExpired(void);
extern void BeginClient(int);''')
st=once(st,'    ++reads;', '    if(strncmp(path,"xanim/",6))++reads;')
st=once(st,'        history.current=0;', '        history.current=0;\n        ReadInitial(&packet,&old);')
st=once(st,' enabled=fault!=4;', ' enabled=fault!=4;\n BeginClient(enabled);')
st=once(st,'    if(!phase)Exchange();','    if(!phase)Exchange();\n    if(phase==1&&fault==6)RetireNew();')
st=once(st,'assert(e&&!e->clocks);','''if(kind==6){
            assert(!e&&freed==2);
            assert(C1SP_ServerPut(&fresh,nextRows)==1&&!SP_Entity(&spPending,145));
        }else assert(e&&!e->clocks);''')
st=once(st,'if(kind!=3){','if(kind!=3&&kind!=6){')
st=once(st,'if(kind==2)assert','if(kind==7)RetireNew();\n            if(kind==2)assert')
st=once(st,' assert(freed==1&&callbacks==3&&reads==4);',' assert(freed==(fault==6?2:1)&&callbacks==3&&reads==4);')
st=once(st,' }else if(fault==3){',''' }else if(fault==6||fault==7){
    assert(freed==2&&fails==(fault==7)&&svC1Clock.ready==(fault==6));
    assert(!C1SP_ClientCurrent(145,&q,&result)&&!TryDrain(0));
 }else if(fault==3){''')
st=once(st,' EndMap();assert(freed==2&&!cod1DObjEpoch);',''' EndMap();assert(freed==2&&!cod1DObjEpoch);
 ReadAfter(&packet,local.netchan.outgoingSequence-1,svC1Clock.ready,
           C1SP_ClientCurrent(145,&q,&result),fault);''')
st=once(st,' SV_C1SP_Reset();\n for(unsigned j',' ReadExpired();\n SV_C1SP_Reset();\n for(unsigned j')
st=once(st,'#include "publish.inc"','#include "publish.inc"\n#include "render.inc"')
st=once(st,' local.nextSnapshotTime=svs.time+(fault==1);',' sv.timeResidual=16;local.nextSnapshotTime=svs.time+(fault==1);')
st=once(st,'        assert(C1SP_ServerPut(&input,rows)==1&&SV_C1SP_End());','''        if(fault!=8)ProjectBank(&old,expected);
        assert(C1SP_ServerPut(&old,expected)==1&&SV_C1SP_End());''')
st=once(st,'        if(kind!=3&&kind!=6){','''        if(now==1&&kind!=6&&kind!=8)ProjectBank(&fresh,nextRows);
        if(kind!=3&&kind!=6){''')
st=once(st,'fault==0||fault==1||fault==5','fault==0||fault==1||fault==5||fault==8')
put('server.c',st)
refs=[]
def part(file,a,z):
    k='src/cgame/cg_cod1_shared_'+file+'.inc'
    raw=(s/k).read_bytes()
    assert pin(raw)==compiled[k]
    data=b''.join(raw.splitlines(keepends=True)[a-1:z])
    refs.append([k,a,z,pin(data)])
    return data
put('consumer.inc',b'\n'.join([part('pose',1,65),part('model',15,28),b'#include "cg_cod1_shared_binding.inc"',
    part('pose',107,109),part('pose',113,161),part('pose',258,283),part('client_frame',1,86)]))
raw=(s/'src/server/sv_main.c').read_bytes()
assert pin(raw)==compiled['src/server/sv_main.c']
span=b''.join(raw.splitlines(keepends=True)[842:847])
refs.append(['src/server/sv_main.c',843,847,pin(span)])
put('render.inc',span)
put('consumer.json',json.dumps(refs,indent=2)+'\n')
cmd=text(prev/'probe.cmd').replace('iteration-0496','iteration-0497').replace('G=candidate-src',r'G=..\iteration-0496\candidate-src')
cmd=once(cmd,'server.c /I','server.c client.c /I%G%\\..\\cgame /I')
put('probe.cmd',cmd)
vfs=text(prev/'vfs.py')
vfs=once(vfs,"b'publish '","b'client '")
vfs=once(vfs,'len(runs)==12 and runs[:6]==runs[6:]','len(runs)==18 and runs[:9]==runs[9:]')
vfs=vfs[:vfs.index('obs=dict(')]+'''obs=dict(cases=18,unique=len(cache),reads=[len(c) for c in runs],clips=digest(json.dumps(runs[0][:263],separators=(',',':')).encode()),extra=[c[263:] for c in runs[:9]])
'''+vfs[vfs.index("Path(kind+'-clips.json')"):]
put('vfs.py',vfs)
