from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0572')
prev=w.parent/'iteration-0571'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0571/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0573' and b['source']['after']['sha256']=='9e74fb03a0e542b8b1a50c0409dce184ce8a7ebec3b5b3bf97bb593b3a80c3be'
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit(h+'g_cod1_actor_observation.inc',
 ("static int ActorSpawnNative6AA70(const cod1ActorLease_t*l,char*error,size_t cap){\n C1VisibilityPlan plan;\n cod1ActorLease_t target;\n int index;\n if(!ActorVisibilityCollect(l,&plan)||(index=ActorVisibilityNext(&plan,&target))==C1PER14_INVALID){\n  EntityError(error,cap,\"spawn native6AA70 requires a current pool, observation owners and finite priorities\");return 0;\n }\n if(index==C1PER14_NONE)return 1;\n /* A nonempty work list does not imply a trace or even a visible target. */\n {\n  char message[192];\n  Com_sprintf(message,sizeof(message),\n   \"spawn native6A2B0 eye query required: observer=%u target=%u kind=%u index=%u due=%u/%u now=%d\",\n   l->entity.slot,target.entity.slot,(unsigned)target.kind,(unsigned)index,plan.cursor,plan.count,plan.now);\n  EntityError(error,cap,message);\n }\n return 0;\n}",
  "static int ActorSpawnSight(const C1VisibilityPlan*,const cod1ActorLease_t*,char*,size_t);\nstatic int ActorSpawnNative6AA70(const cod1ActorLease_t*l,char*error,size_t cap){\n C1VisibilityPlan plan;\n cod1ActorLease_t target;\n if(ActorVisibilityCollect(l,&plan)){\n  int index;\n  while((index=ActorVisibilityNext(&plan,&target))>=0)\n   if(!ActorSpawnSight(&plan,&target,error,cap))return 0;\n  if(index==C1PER14_NONE)return 1;\n }\n EntityError(error,cap,\"spawn native6AA70 requires a current pool, observation owners and finite priorities\");\n return 0;\n}\n"))
edit(h+'g_cod1_actor_face_tags.inc',
 ("static uint64_t ActorSourceTagRevision(uint64_t);",
  "static uint64_t ActorSourceTagRevision(uint64_t);\nstatic int ActorSightTagOwned(const C1FActorTagCall*,uint64_t*);\nstatic const c1ab14Clip_t*ActorSightClip(const C1FActorTagCall*,unsigned);"),
 ("c->sourcePose&&(!c->sourceRevision||c->sourceRevision!=ActorSourceTagRevision(c->actor.epoch))",
  "c->sourcePose==2?!ActorSightTagOwned(c,NULL):c->sourcePose&&(!c->sourceRevision||c->sourceRevision!=ActorSourceTagRevision(c->actor.epoch))"),
 ("c->sourcePose=c->scripted?",
  "c->sourcePose=ActorSightTagOwned(c,&c->sourceRevision)?2:c->scripted?"),
 ("c->sourceRevision=ActorSourceTagRevision(actor->epoch);if(!c->sourceRevision||",
  "if(c->sourcePose!=2)c->sourceRevision=ActorSourceTagRevision(actor->epoch);if((c->sourcePose!=2&&!c->sourceRevision)||"))
edit(h+'g_cod1_actor_source_tags.inc',
 ("*clip=ActorLocomotionBody(source);",
  "*clip=c->sourcePose==2?ActorSightClip(c,source):ActorLocomotionBody(source);"))
edit(h+'g_cod1_actor_look_host.inc',
 ("int valid,tick;float origin[3];} C1ActorEyeCache;",
  "int valid,tick,direction;float origin[3],forward[3];} C1ActorEyeCache;\nstatic int ActorEyeHeading(const float[16],float[3]);\nstatic void ActorSightCancel(void);"),
 ("static void ActorLookReset(void){",
  "static void ActorLookReset(void){ActorSightCancel();"),
 ("memcpy(next.origin,reply.vector,12);*cache=next;",
  "memcpy(next.origin,reply.vector,12);\n  if(!s->actor.turretMount.mounted)next.direction=ActorEyeHeading(matrix,next.forward);\n  *cache=next;"))
edit('src/game/gsc_host/g_cod1_entity_host.c',
 ("int G_Cod1EntityStorageProtected(const void *pointer,size_t size) {",
  "static int ActorSightPrivate(const void*,size_t);\nint G_Cod1EntityStorageProtected(const void *pointer,size_t size) {\n    if(ActorSightPrivate(pointer,size))return 1;"),
 ("#include \"g_cod1_actor_look_host.inc\"",
  "#include \"g_cod1_actor_look_host.inc\"\n#include \"g_cod1_actor_spawn_sight.inc\""))
name=h+'g_cod1_actor_spawn_sight.inc'
assert name not in before
put(root/name,inc('sight.inc').encode())
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1940 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
