from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0562')
prev=w.parent/'iteration-0561'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0561/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0563' and b['source']['after']['sha256']=='615131f89c8e3b31399be58fb22d9d765396769ab4a5dcaf2bf59608b7ae297d'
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
edit('src/game/g_cod1_entity_host.h',
 ("    uint32_t count;\n    GscBspEntityField fields[GSC_ENTITY_INITIAL_FIELDS_MAX];",
  "    uint32_t count,spawner;\n    GscBspEntityField fields[GSC_ENTITY_INITIAL_FIELDS_MAX];"))
edit('src/game/gsc_host/g_cod1_placed_actor_intake.inc',
 ("#include \"g_cod1_bsp_pages592.h\"",
  "#include \"g_cod1_bsp_pages592.h\"\n#include \"../g_cod1_spawner.h\""),
 ("    record->epoch=record->receipt=0;record->count=0;\n    if(!cod1OrdinaryBsp.epoch||actor)return 1;",
  "    record->epoch=record->receipt=0;record->count=record->spawner=0;\n    if(!cod1OrdinaryBsp.epoch)return 1;"),
 ("    record->epoch=ref->epoch;record->receipt=cod1OrdinaryBsp.receipt;",
  "    if(actor){\n        const gentity_t *entity=g_entities+ref->slot;\n        /* Placed actors import through their own construction VM. The\n         * unlinked spawn source is a different object, read by map script\n         * before it can create a child. Stage its declarations here. */\n        if(!(entity->spawnflags&1))return 1;\n        if(!entity->classname||strncmp(entity->classname,\"actor_\",6))return 0;\n        record->spawner=1;\n    }\n    record->epoch=ref->epoch;record->receipt=cod1OrdinaryBsp.receipt;"),
 ("    if(!record->epoch)return record->count==0;",
  "    if(!record->epoch)return record->count==0&&!record->spawner;"),
 ("    if(!record->count)return 1;\n    for(i=0;i<record->count;i++)if(!ActorRefEqual",
  "    /* Called after class dispatch and the BSP owner's terminal outcome.\n     * A failed constructor or a retired source grants no field ownership. */\n    if(record->spawner&&(!(g_entities[ref->slot].spawnflags&1)||\n       !G_Cod1SpawnerIntakeIdentity(ref)))return 0;\n    if(!record->count)return 1;\n    for(i=0;i<record->count;i++)if(!ActorRefEqual"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
