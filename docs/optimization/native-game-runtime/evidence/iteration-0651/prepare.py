from pathlib import Path
import runpy,shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0651')
prev=w.parent/'iteration-0647'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0647/PAIR.json').read_bytes())
assert b['experiment']=='E0649' and b['observed_source']['after']['sha256']=='0febb8e6aa19d04d7b868e0a3619e0e50c79cba4cb08625d2afc886ab1d6c884'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.is_file() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['observed_source']['after'] and len(before)==1999

assert __debug__
where=Path(__file__).parent
tr=json.loads(read(where/'TRANSFER.json'))
def checked(f,data):
    assert pin(data.encode())==tr['pinned'][f],f
def load(f):
    b=read(where/f)
    assert pin(b.encode())==tr['git_lf'][f],f
    return b
for name in tr['carried']:load(name)
it=w.parent/'iteration-0646'
old=it/'candidate-src'
host='src/game/gsc_host/'
def source(path):
    raw=(old/path).read_bytes()
    assert pin(raw)==json.loads((it/'game-inputs.json').read_bytes())[path]
    return read(old/path)
def prior(name):return source(host+'g_cod1_'+name+'.inc')
def local(name):return load('motion-m22/'+name+'.inc')
m20=runpy.run_path(str(where/'motion-m20/observer.py'))['verify'](it)
adv='\n'.join(prior('actor_observation').splitlines()[440:467])+'\n'
adv=sub(adv,'ActorThreatAdvance(','M21Advance(')
adv=sub(adv,'C1ThreatBest*best){','C1ThreatBest*best,const c1per14Row_t*row){')
adv=sub(adv,' const c1per14Row_t*row=a->observations.row+t->sentientIndex;\n','')
m21=adv+load('motion-m21/evaluate.inc')
checked('m21/private.inc',m21)
splice=sub
codes={}
for i,line in enumerate(m21.splitlines(),1):
    if 'return reject;' in line:
        codes[i]=line.strip()
        m21=m21.replace('return reject;',f'return M22Rejected({i});',1)
m21=splice(m21,'static M21Result M21Evaluate(void){',
    'static M21Result M22Rejected(int n){M21Result r={0};if(m22)m22->detail=n;return r;}\n'
    'static M21Result M21Evaluate(void){')
m21=splice(m21,'M21Result reject={0},out={0};','M21Result out={0};')
assert len(codes)>=10 and 'return reject;' not in m21
block='\n'.join([local('before'),local('pose'),m21,local('after')])
for bad in ('ActorSightQuery(', 'ActorFaceTagMatrixRead(', 'ActorFaceTagResource(',
            'G_Cod1PlayerLifetimeRead(', 'G_Cod1PlayerLifetimeSameCompleted(',
            'G_Cod1PlayerLifetimeOwnsSentient(', 'ActorThreatUpdate(', 'ActorThreatFresh(',
            'ActorSpawnSight(', 'ActorVisibilityProcess('):
    assert bad not in block,bad
assert block.count('trap_Cod1SpatialPointSight(')==1
for call in ('ok=G_Cod1DirectFogVisibility(&fog);','ok=G_Cod1DirectFogVisibility(&repeat);',
             'v->status=trap_Cod1SpatialPointSight(&sent,previous,&v->hit);'):
    assert block.split(call)[1].lstrip().startswith('if(!M22Fence())return 0;')
assert 'G_Cod1PlayerLifetimeRetire(' not in local('player')
checked('m22/actor-block.inc',block)
checked('m22/m21-lines.json',json.dumps(codes,indent=2))
ready=host+'g_cod1_actor_map_ready.inc'
session=host+'g_cod1_map_controller_frame.inc'
client='src/game/g_client.c'
ctrl=host+'g_cod1_actor_scripted_controller.inc'
entity=host+'g_cod1_entity_host.c'
anchor=' if(!f->done)return 0;'
decl='static void M22Read(const C1MCPrepared*,int,uint64_t);\n'
passive=anchor+'\n'+m20+'\n M22Read(row,now,generation);'
checked('m22/ready.inc',decl+sub(source(ready),anchor,passive))
entry='static int GscMapControllerFrames('
body=local('session')+'\n'+entry
start='int ready=G_Cod1MapControllerReady(&row,'
run='int ready=M22Ready(&row,'
checked('m22/controller.inc',sub(sub(source(session),entry,body),start,run))
q1=' GscEntityRef ref;int present,ok=0;(void)u;'
q2=q1+'\n cod1ActorLease_t m24Lease={0};int m24Pop=0;'
basepop=' cod1Actors[o->lease.actorIndex]=*a;*outFrontier=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD;ok=1;'
beforepop=basepop+'\n done:ActorControllerEnd();return ok;'
afterpop=basepop+'''
 m24Lease=o->lease;m24Pop=1;
 done:ActorControllerEnd();
 if(m24Pop)M24Read(&m24Lease,1);
 return ok;'''
checked('m24/controller-body.inc',sub(sub(source(ctrl),q1,q2),beforepop,afterpop))
player='#include "g_cod1_player_lifetime.inc"'
turret='#include "g_cod1_turret_host.inc"'
sight='#include "g_cod1_actor_spawn_sight.inc"'
m24=load('motion-m24/observer.inc')
gate=read(where/'gate.inc').rstrip()
assert 'trap_' not in m24+gate+local('player')+local('session')
assert 'COD1_M20_PASSIVE' not in read(base/ready)
key='/* A clock that was suppressed'
early=anchor+'\n if(generation==1)M24Read(&actual,0);\n E0653Gate(row,now,generation);\n#define COD1_M20_PASSIVE 1\n'+m20+'\n#undef COD1_M20_PASSIVE\n M22Read(row,now,generation);'
edits={
    entity:[(turret,'static void M24Read(const cod1ActorLease_t*,int);\n'+turret),
            (sight,sight+'\n'+m24+'\n'+gate+'\n'+block)],
    ready:[(key,decl+'static void E0653Gate(const C1MCPrepared*,int,uint64_t);\n'+key),(anchor,early)],
    ctrl:[(q1,q2),(beforepop,afterpop)],
    client:[(player,player+'\n'+local('player'))],
    session:[(entry,body),(start,run)]}
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
def rewrite(data,p,q):
    ending=b'\r\n' if b'\r\n' in data and data.count(b'\r\n')==data.count(b'\n') else b'\n'
    def encode(s):return s.encode().replace(b'\n',ending)
    return sub(data,encode(p),encode(q))
for path,patch in edits.items():
    raw=(base/path).read_bytes()
    data=raw
    for p,q in patch:data=rewrite(data,p,q)
    reverse=data
    for p,q in reversed(patch):reverse=rewrite(reverse,q,p)
    assert reverse==raw,path
    put(root/path,data)
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert set(changes)==set(edits) and set(before)==set(after)
revision_headers=b['observed_source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
meta=dict(before=b['observed_source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers,
          hooks={k:len(v)for k,v in edits.items()},reverse=len(changes),refusal_lines=codes)
put(w/'source.json',(json.dumps(meta,sort_keys=True,indent=2)+'\n').encode())
print('reversible',len(changes),sum(map(len,edits.values())),aggregate(after))
