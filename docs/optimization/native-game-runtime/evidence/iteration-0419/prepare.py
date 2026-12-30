"""Actor normal constructor tree operations on exact E0420 candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0419')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0418/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='50136f799f2c7150bd80b726c9f02ff3101b43fa6291d62d5a59457b834ee80c'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)

def body(path,start,end=''):
    raw=(base/game/path).read_text(encoding="utf-8")
    n=raw.index(start)
    return raw[n:raw.index(end,n) if end else len(raw)].rstrip()
v='game/gsc_host/g_cod1_actor_'
r=v+'scripted_record.inc'
n=v+'named_notify.inc'
f=v+'scripted_frame.inc'
old=body(n,'static void ActorGenericNamedCancelSubtree(','static int ActorGenericNamedLeafStage(')
cell=old.split('\n')[1]
apply(n,[(old,'static void ActorGenericNamedCancelCell(C1GARecord*r,unsigned i){\n'+cell+'\n}\n'+old.replace(cell,' ActorGenericNamedCancelCell(r,i);'))])
apply(f,[
 ('static int ActorScriptedMutate(C1GARecord*r,void*user){','static int ActorScriptedMutateMode(C1GARecord*r,void*user,int constructor){'),
 ('C1GA_COUNT,n,1,.2f,1,1))return 0;', '''C1GA_COUNT,n,1,.2f,1,
       constructor?!m->loop:1))return 0;'''),
 ('static int ActorScriptedInvoke(','''static int ActorScriptedMutate(C1GARecord*r,void*user){
 return ActorScriptedMutateMode(r,user,0);
}
static int ActorScriptedInvoke(''')])
old=body(r,' for(i=1;i<C1GA_COUNT;i++)if(cod1GenericDefinitions[i].parent==root){',' memset(&request,0,sizeof(request))')
apply(r,[
 (' map=calloc(1,sizeof(*map));if(!map)return 0;', ''' /* Borrow only for this scalar read. No pointer crosses a callback. */
 const c1ago14Prepared_t *prepared=ActorCurrentRootPrepared();
 if(prepared){*out=prepared->order[source];return 1;}
 map=calloc(1,sizeof(*map));if(!map)return 0;'''),
 ('static int ActorNormalConstruct(',read('clear.inc')+'\nstatic int ActorNormalConstruct('),
 ('root=o->q.root.ordinal,i;','root=o->q.root.ordinal;'),
 (old,' if(!ActorNormalClearChildren(r,root))return 0;'),
 ('!ActorScriptedMutate(r,&request)','!ActorScriptedMutateMode(r,&request,1)')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
