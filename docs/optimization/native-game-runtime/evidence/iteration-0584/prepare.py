from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0584')
prev=w.parent/'iteration-0583'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0583/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0585' and b['source']['after']['sha256']=='2d492279b1e6c458806afea55f8fbf4dad09972189e5a8c10ab41f709b15f889'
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
edit('src/game/gsc_host/g_cod1_entity_host.c',
 ("static int EntitySetVisible( void *user, const GscEntityRef *ref,",
  "static int EntityVisibilityPlaced(const GscEntityRef *ref);\nstatic int EntitySetVisible( void *user, const GscEntityRef *ref,"),
 ("    if ( !EntityVisibilityEligible( ent ) ) {",
  "    if ( !EntityVisibilityEligible( ent ) && !EntityVisibilityPlaced(ref) ) {"),
 ("    /* R201: the normal GAME frame derives EF_NODRAW from FL_NODRAW for\n     * nonclients. Commit both so that the next frame cannot undo hide/show.\n     * These existing port flags change visibility only; collision, linking,\n     * sound/event transmission and every other flag remain untouched.\n     * No traps occur between validation and this commit. */\n    if ( visible ) {\n        ent->flags &= ~FL_NODRAW;\n        ent->s.eFlags &= ~EF_NODRAW;\n    } else {\n        ent->flags |= FL_NODRAW;\n        ent->s.eFlags |= EF_NODRAW;\n    }",
  "    /* GAME 33070 / 330C0 change the entity flag only. As in 1EF74,\n     * G_RunFrameEntity transfers it to the non-client snapshot on visit.\n     * A call after this entity's turn belongs to the next visit. */\n    if ( visible ) ent->flags &= ~FL_NODRAW;\n    else ent->flags |= FL_NODRAW;"),
 ("#include \"g_cod1_actor_placed_init.inc\"",
  "/* This placed snapshot owner already proves resource, model, map epoch and\n * allocation identity for entity threads. Changing visibility does not grant\n * model access, controller authority or a new thread certificate. */\nstatic int EntityVisibilityPlaced(const GscEntityRef *ref){\n    const gentity_t *e;\n    if(!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||\n       !ScriptThreadTurretCurrent(ref,ref->generation))return 0;\n    e=g_entities+ref->slot;\n    return e->s.number==(int)ref->slot&&e->s.eType==ET_GENERAL&&\n        e->r.linked&&!e->r.bmodel&&!e->r.contents&&!(e->r.svFlags&SVF_NOCLIENT)&&\n        e->s.modelindex<MAX_MODELS;\n}\n\n#include \"g_cod1_actor_placed_init.inc\""))
revision_headers=json.loads(prior(581,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==1,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
