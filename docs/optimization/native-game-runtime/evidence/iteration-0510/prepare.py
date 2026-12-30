from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0510')
prev=w.parent/'iteration-0509'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0509/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1937
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
edit('src/game/g_cod1_actor.h',
 ('} cod1ActorNativeEntityDefaults_t;', '''    uint8_t cell0003; /* registered map resource for this entity */
} cod1ActorNativeEntityDefaults_t;'''),
 ('} cod1ActorInlineDefaults_t;', '''    int32_t lastActionTime; /* Actor+E8, allocation-zero */
} cod1ActorInlineDefaults_t;'''))
edit(v+'gsc_fixture.h',('GSC_ACTOR_NEGOTIATION_END};','GSC_ACTOR_NEGOTIATION_END,GSC_ACTOR_LOOK_MELEE};'))
edit(v+'gsc_fixture.c',
 ('ENTITY_METHOD_ACTOR_LOOK_LAST=1214','ENTITY_METHOD_ACTOR_LOOK_LAST=ENTITY_METHOD_ACTOR_LOOK_BASE+GSC_ACTOR_LOOK_MELEE'),
 ('"getnegotiationendpos"};int n;','"getnegotiationendpos","melee"};int n;'),
 ('for(n=0;n<14;n++)if(callable_name_equal(g,name,names[n]))return ENTITY_METHOD_ACTOR_LOOK_BASE',
  'for(n=0;n<GSC_ACTOR_LOOK_MELEE;n++)if(callable_name_equal(g,name,names[n]))return ENTITY_METHOD_ACTOR_LOOK_BASE'),
 ('return k==GSC_ACTOR_NEGOTIATION_END?0:', 'return k==GSC_ACTOR_NEGOTIATION_END||k==GSC_ACTOR_LOOK_MELEE?0:'),
 ('return k==GSC_ACTOR_LOOK_SHOOT?argc>=0','return k==GSC_ACTOR_LOOK_SHOOT||k==GSC_ACTOR_LOOK_MELEE?argc>=0'),
 ('actor_look_kind(descriptor)!=GSC_ACTOR_LOOK_SHOOT&&','actor_look_kind(descriptor)!=GSC_ACTOR_LOOK_SHOOT&&actor_look_kind(descriptor)!=GSC_ACTOR_LOOK_MELEE&&'),
 ('int want=k==GSC_ACTOR_LOOK_CHECK_PRONE?', 'int want=k==GSC_ACTOR_LOOK_MELEE?-1:k==GSC_ACTOR_LOOK_CHECK_PRONE?'))
edit(h+'g_cod1_actor_look_host.inc',
 ('''typedef struct {uint64_t epoch,lease;int tick,valid;} C1AShotClock;
static C1AShotClock cod1ActorShotClocks[COD1_ACTOR_CAPACITY];
''',''),
 ('ActorOverlap(p,n,cod1ActorShotClocks,sizeof(cod1ActorShotClocks))||',''),
 ('memset(cod1ActorShotClocks,0,sizeof(cod1ActorShotClocks));',''),
 ('#include "g_cod1_actor_shoot.inc"','#include "g_cod1_actor_shoot.inc"\n#include "g_cod1_actor_action.inc"'),
 ('m.q.method>GSC_ACTOR_NEGOTIATION_END','m.q.method>GSC_ACTOR_LOOK_MELEE'),
 (''' }else if(m.q.method==GSC_ACTOR_LOOK_SHOOT){
  ok=ActorShoot(&c,&m.q,&reply,error,cap);''',
  ''' }else if(m.q.method==GSC_ACTOR_LOOK_SHOOT||m.q.method==GSC_ACTOR_LOOK_MELEE){
  ok=ActorAction(&c,&m.q,&read,&reply,error,cap);'''))
edit(h+'g_cod1_actor_shoot.inc',
 (' C1AShotClock old=cod1ActorShotClocks[c->lease.actorIndex],next;\n',''),
 (' if(old.valid&&old.epoch==c->entity.epoch&&old.lease==c->lease.serial&&old.tick==c->now){out->kind=GSC_ACTOR_LOOK_RESULT_VOID;return 1;}\n',''),
 ('||memcmp(&old,cod1ActorShotClocks+c->lease.actorIndex,sizeof(old))',''),
 (''' next.epoch=c->entity.epoch;next.lease=c->lease.serial;next.tick=c->now;next.valid=1;
 cod1ActorShotClocks[c->lease.actorIndex]=next;cod1TurretShotRandom.crt=seed;''',
  ''' cod1TurretShotRandom.crt=seed;'''))
put(root/h/'g_cod1_actor_action.inc',inc('action.inc').encode())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
