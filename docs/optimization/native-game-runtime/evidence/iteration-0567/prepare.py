from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0567')
prev=w.parent/'iteration-0566'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0566/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0568' and b['source']['after']['sha256']=='f8b788caed5b85c63e172a433564bfc1ad33ccde71e9d89fbd3c7bee5aa5959b'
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
edit(h+'g_cod1_actor_look_host.inc',
 before_line("static int ActorLookValidate(void*user,const GscEntityRef*input,uint64_t runtime,int32_t now,char*error,size_t cap,int(*current)(void*),void*ctx){C1ALCall c;GscEntityRef copy;int ok;(void)user;",inc('diagnostic.inc')),
 (" if(!ActorLookBegin(&c,&copy,now,input,sizeof(*input),&copy,current,ctx))return 0;ok=ActorLookFence(&c)&&ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap);cod1ActorLookOperation.busy=0;return ok;"," if(!ActorLookBegin(&c,&copy,now,input,sizeof(*input),&copy,current,ctx)){LookReport567('v',&copy,NULL,error,cap);return 0;}ok=ActorLookFence(&c)&&ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap);cod1ActorLookOperation.busy=0;return ok;"),
 ("  if(!ActorGenericTransaction(&m.q.entity,m.q.runtime_identity,m.q.catalog_identity,m.q.now_ms,input,sizeof(*input),error,cap,ActorLookFence,&c,ActorLookApply,&m))goto done;","  if(!ActorGenericTransaction(&m.q.entity,m.q.runtime_identity,m.q.catalog_identity,m.q.now_ms,input,sizeof(*input),error,cap,ActorLookFence,&c,ActorLookApply,&m)){\n   if(m.q.method==GSC_ACTOR_LOOK_NODES)LookReport567('g',&c.entity,&m.q,error,cap);\n   goto done;\n  }"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==1,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
