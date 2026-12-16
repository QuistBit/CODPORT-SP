from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0582')
prev=w.parent/'iteration-0581'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0581/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0583' and b['source']['after']['sha256']=='d21e84d21ed9f43118df7f13ef5036ac9486650aab56d7d4f62b70b13541fd5e'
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
assert aggregate(before)==b['source']['after'] and len(before)==1942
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
edit('src/game/g_cod1_entity_host.h',
 ("void G_Cod1EntityLinkBrushBorn(const GscEntityRef*);",
  "void G_Cod1EntityLinkBrushBorn(const GscEntityRef*);\nint G_Cod1PlacedModelThreadRole(const GscEntityRef*);\nint G_Cod1PlacedModelThreadCurrent(const GscEntityRef*,uint64_t);"))
edit('src/game/g_cod1_path_entity_registry.inc',
 ("projected,zeroAngles;uint64_t spawnerIntake;",
  "projected,zeroAngles,modelThread;uint64_t spawnerIntake;"),
 (" C1PathEntityRecord*r=Cod1PathEntityPending(e,ref,7);int i;",
  " C1PathEntityRecord*r=Cod1PathEntityPending(e,ref,7);int i;\n /* Thread lifetime is fixed at completed typed BSP construction. It does\n  * not depend on the stricter path projection or on a later model index. */\n if(r && !r->modelThread)\n  r->modelThread=G_Cod1PlacedModelThreadRole(ref)?1:-1;"),
 ("static int Cod1PathEntityModelCurrent(",
  "/* R243: keep a waiting receiver through hide/show and model changes.\n * A failed live role must not revive on the same allocation. Never revoke\n * a different generation merely because an old task tried to resume. */\nint G_Cod1PlacedModelThreadCurrent(const GscEntityRef *ref,uint64_t serial){\n C1PathEntityRecord*r;\n if(!ref||!serial||serial!=ref->generation||!g_cod1MapEntities||\n    level.spawning||level.restarted||!G_Cod1EntitySameAllocation(ref))return 0;\n r=cod1PathEntities+ref->slot;\n if(r->modelThread!=1||r->kind!=7||(r->birth!=2&&r->birth!=3)||\n    r->entity.epoch!=ref->epoch||r->entity.slot!=ref->slot||\n    r->entity.generation!=ref->generation)return 0;\n if(!G_Cod1PlacedModelThreadRole(ref)){r->modelThread=-1;return 0;}\n return 1;\n}\nstatic int Cod1PathEntityModelCurrent("))
edit('src/game/gsc_host/g_cod1_script_model_thread.inc',
 ("static int ScriptModelThreadBody(const GscEntityRef *ref){\n    const gentity_t *e;\n    if(!ref||!ActorOwnerAllowed(ref,0))return 0;\n    e=g_entities+ref->slot;",
  "static int ScriptModelThreadKind(const gentity_t *e){"),
 ("static void ScriptModelThreadBorn(",
  "static int ScriptModelThreadBody(const GscEntityRef *ref){\n    if(!ref||!ActorOwnerAllowed(ref,0))return 0;\n    return ScriptModelThreadKind(g_entities+ref->slot);\n}\n/* BSP models share the receiver shape, not the dynamic tree registration.\n * Before MapReady only the real map constructor can record this role. */\nint G_Cod1PlacedModelThreadRole(const GscEntityRef *ref){\n    const ScriptModelThreadOwner *dynamic;\n    if(!G_Cod1EntitySameAllocation(ref) || ref->slot<MAX_CLIENTS ||\n       ref->slot>=ENTITYNUM_MAX_NORMAL)return 0;\n    dynamic=scriptModelThreads+ref->slot;\n    if((dynamic->born || dynamic->tree.key.lease) &&\n       !memcmp(&dynamic->owner,ref,sizeof(*ref)))return 0;\n    if(level.spawning)return ScriptModelThreadKind(g_entities+ref->slot)==1;\n    return ScriptModelThreadBody(ref)==1;\n}\nstatic void ScriptModelThreadBorn("))
edit('src/game/gsc_host/g_cod1_script_thread_authority.inc',
 ("    if (ScriptBrushThreadCurrent(&ref,ref.generation)) {",
  "    if (G_Cod1PlacedModelThreadCurrent(&ref,ref.generation)) {\n        memset(&certificate,0,sizeof(certificate));certificate.owner=ref;\n        certificate.serial=ref.generation;certificate.current=G_Cod1PlacedModelThreadCurrent;\n        *out=certificate;return 1;\n    }\n    if (ScriptBrushThreadCurrent(&ref,ref.generation)) {"))
revision_headers=json.loads(prior(581,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
