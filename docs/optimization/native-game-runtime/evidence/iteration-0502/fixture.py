from pathlib import Path
import runpy,json,hashlib
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0502')
prev=w.parent/'iteration-0496'
def text(p):return p.read_text(encoding="utf-8-sig")
def read(p):return json.loads(p.read_bytes())
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def put(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==read(p.parent/'MANIFEST.json')['files'][f]
    return raw.decode()
def once(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
base=json.loads(prior(496,'BUILD_INPUTS.json'))
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==base['artifacts']['qagamex86.dll']
for name in ['probe.c','server.inc','history.inc','send.inc','frame.inc','bridge.inc','admit.inc','support.inc','select.inc','map.c','filesystem.inc','vfs.py']:
    put(name,(prev/name).read_bytes())

put('probe.cmd',once(text(prev/'probe.cmd'),'iteration-0496','iteration-0502'))
objs={p.name:pin(p.read_bytes()) for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem!='g_cod1_entity_host'}
assert len(objs)==59
put('objects.json',json.dumps(objs,sort_keys=True,indent=2)+'\n')
put('objects.rsp',''.join('"game-fields/obj/game/'+name+'"\n' for name in sorted(objs)))
cmp=prior(496,'compare.inc')
cmp=once(cmp,'static void attach(', '#include "exercise.inc"\nstatic void attach(')
cmp=once(cmp,' assert(BodyModelBind(&q,current_model,&q));',' check_capture(&src);\n assert(BodyModelBind(&q,current_model,&q));\n pose_test(&q);')
for obj in ('lease','second'):
    cmp=once(cmp,'assert(G_Cod1ActorDeath(&'+obj,'setup_pose(&'+obj+');assert(G_Cod1ActorDeath(&'+obj)
cmp=once(cmp,' G_FreeEntity(g_entities+144);',' G_FreeEntity(g_entities+144);check_detached();')
cmp=once(cmp,' assert(ActorMapTreeForLease(&tmp)==t',' check_persist();\n assert(ActorMapTreeForLease(&tmp)==t')
cmp=once(cmp,' G_Cod1EntityMapEnd();',' check_persist();G_Cod1EntityMapEnd();check_detached();')
cmp=once(cmp,'#include "exercise.inc"','#include "exercise.inc"\n#include "check_pose.inc"')
cmp=once(cmp,' setup_pose(&second);',' check_collection();\n setup_pose(&second);')
cmp=once(cmp,'check_detached();assert(unlinks','check_detached();check_removed();assert(unlinks')
cmp=once(cmp,' check_persist();G_Cod1EntityMapEnd();check_detached();',' check_persist();if(fault>=2&&fault<=4)CheckPose(4);G_Cod1EntityMapEnd();check_detached();CheckPose(-1);')
put('compare.inc',cmp)
put('exercise.inc',prior(501,'exercise.inc'))
put('controller.h',prior(500,'controller.h'))
pair=json.loads(prior(500,'REFERENCE.json'))['pair']
def words(label,values):
    return 'static const unsigned '+label+'[8]={'+','.join(str(v)+'u' for v in values)+'};\n'
put('pair.inc',words('first',pair['first']['output'])+words('later',pair['later']))
src=w/'candidate-src/src/server'
assert (src/'sv_main.c').is_file()
lines=(src/'sv_main.c').read_bytes().splitlines(keepends=True)
ranges=[(834,847),(854,862),(880,922)]
pieces=[b''.join(lines[a-1:b]) for a,b in ranges]
put('publish.inc',b'\n'.join(pieces))
assert b'void SV_Frame(' not in pieces[-1]
put('ranges.json',json.dumps([['../../server/sv_main.c',a,b,pin(piece)] for (a,b),piece in zip(ranges,pieces)],indent=1)+'\n')
server=prior(496,'server.c')
server=once(server,'static qboolean SV_TrySendClientSnapshot(','''extern void CheckPose(int);
static qboolean SV_TrySendClientSnapshot(''')
server=once(server,' assert(c==&local&&svs.time==17050);',' assert(c==&local&&svs.time==17050&&svPosePublished);CheckPose(2);')
server=once(server,'    abi=va_arg(ap,int);va_end(ap);','''    abi=va_arg(ap,int);
    if(abi==COD1_POSE_FIELDS_API){
        int tick=now?va_arg(ap,int):0;va_end(ap);
        assert(!SV_Cod1DObjFrameWorkCurrent().generation&&!modeCode);
        if(now)assert(now==3&&tick==17050&&callbacks==3&&transfers==1&&local.netchan.outgoingSequence==8);
        rc=vmMain(command,now,abi,tick,0,0,0,0);
        if(now){assert(rc==1);CheckPose(1);}
        currentVM=NULL;return rc;
    }
    va_end(ap);
    assert(svPosePublished);''')
start=text(src/'sv_game.c')
start=start[start.index('SV_SetPoseFieldsSupport('):start.index('SV_SetXAnimPublishSupport(')].strip()
server=once(server,' SV_SetSharedDObjSupport(qtrue);',' CheckPose(0);\n '+start+'\n assert(svPoseSupported&&!svPosePublished);\n SV_SetSharedDObjSupport(qtrue);')
server=once(server,'    assert(!TryDrain(0));check_old(enabled);','    assert(!svPosePublished&&!TryDrain(0));check_old(enabled);CheckPose(-1);')
server=once(server,' if(fault==1){',' assert(svPosePublished);\n if(fault==1){')
server=once(server,' printf("publish ',' CheckPose(3);\n printf("publish ')
put('server.c',server)
def initializer(v):
    if isinstance(v,int):return hex(v)+'u'
    if not v:return '{0}'
    return '{'+','.join(initializer(x) for x in v)+'}'
data=json.loads(prior(501,'REFERENCE.json'))
support=json.loads(prior(472,'REFERENCE.json'))
rows=[]
for r in data['cases']:
    pr=support['cases'][r['profile']]
    v=[r['slot'],r['mode'],r['traces'],pr['origin'],pr['yaw'],r['input'],r['saved'],r['before'],r['final']]
    traces=[sum(t['q'],[])+t['response'] for t in pr['traces'][:r['traces']]]
    assert len(traces)==r['traces'] and all(len(t)==17 for t in traces)
    rows.append(initializer(v+[traces]))
put('cases.inc','static const Case cases[]={\n'+',\n'.join(rows)+'\n};\n')
