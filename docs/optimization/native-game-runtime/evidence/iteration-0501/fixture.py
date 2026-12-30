from pathlib import Path
import runpy,json,hashlib
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0501')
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
for name in ['probe.c','server.inc','history.inc','publish.inc','send.inc','frame.inc','bridge.inc','admit.inc','support.inc','select.inc','map.c','filesystem.inc','vfs.py']:
    put(name,(prev/name).read_bytes())
put('server.c',prior(496,'server.c'))
put('probe.cmd',once(text(prev/'probe.cmd'),'iteration-0496','iteration-0501'))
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
put('compare.inc',cmp)
def initializer(v):
    if isinstance(v,int):return hex(v)+'u'
    if not v:return '{0}'
    return '{'+','.join(initializer(x) for x in v)+'}'
data=read(w/'REFERENCE.json')
support=json.loads(prior(472,'REFERENCE.json'))
rows=[]
for r in data['cases']:
    pr=support['cases'][r['profile']]
    v=[r['slot'],r['mode'],r['traces'],pr['origin'],pr['yaw'],r['input'],r['saved'],r['before'],r['final']]
    traces=[sum(t['q'],[])+t['response'] for t in pr['traces'][:r['traces']]]
    assert len(traces)==r['traces'] and all(len(t)==17 for t in traces)
    rows.append(initializer(v+[traces]))
put('cases.inc','static const Case cases[]={\n'+',\n'.join(rows)+'\n};\n')
