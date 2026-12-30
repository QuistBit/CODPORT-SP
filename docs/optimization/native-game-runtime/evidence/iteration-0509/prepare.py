from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0509')
prev=w.parent/'iteration-0508'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0508/BUILD_INPUTS.json').read_bytes())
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
edit(h+'g_cod1_actor_locomotion_resources.inc',
 ('static int ActorPredictionTrace(void *ctx,', '''/* The reserved Actor image, not the entity clip mask, owns 2D0.
 * A startsolid retry can drop CONTENTS_BODY only in the local move.
 * Keep the owner's mask for the world lease until the step is complete. */
static unsigned ActorPredictionMask(const unsigned char*life){
    unsigned mask=C1APU(life,0x64);
    return mask==0x00820011u || mask==0x02820011u ? mask:0;
}
static int ActorPredictionTrace(void *ctx,'''),
 ('''    if(pass!=(int)c->lease.entity.slot || (mask!=0x2820011 && mask!=0x820011))return 0;
    /* Acquire lazily. Stationary and direct movement need no world scan. */
    if(!c->world && (!G_Cod1NavigationWorldBegin(0x2820011,&c->world) ||''',
  '''    unsigned ownerMask=ActorPredictionMask(c->fields.image+0x10);
    if(pass!=(int)c->lease.entity.slot || !ownerMask ||
       (mask!=ownerMask && mask!=0x00820011u))return 0;
    /* Acquire lazily. Stationary and direct movement need no world scan. */
    if(!c->world && (!G_Cod1NavigationWorldBegin(ownerMask,&c->world) ||'''),
 ('C1APU(life,0x48)!=50 || C1APU(life,0x64)!=0x2820011','C1APU(life,0x48)!=50 || !ActorPredictionMask(life)'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==1,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
