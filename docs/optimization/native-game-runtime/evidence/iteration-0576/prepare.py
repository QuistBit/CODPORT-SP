from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0576')
prev=w.parent/'iteration-0575'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0575/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0577' and b['source']['after']['sha256']=='efc8f6942933ff81e824aab0ec3a3b06e8e6e48a898fe189cb4df10d56a3898f'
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
assert aggregate(before)==b['source']['after'] and len(before)==1941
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
# Restore both E0576 inputs before any ordinary edit.
ordinary=w.parent/'iteration-0574'/'candidate-src'
refset=json.loads(prior(574,'BUILD_INPUTS.json'))['source']['after']
reference=scan(ordinary)
assert aggregate(reference)==refset==b['source']['before']==b['observed']['ordinary_candidate']
diag_files={h+'g_cod1_actor_'+x+'.inc' for x in ('placed_init','look_host')}
assert {k for k,t in before.items() if reference.get(k)!=t}==diag_files
base=ordinary
for target in diag_files:
    assert 'LookReport577' not in read(base/target) and 'MARK577' not in read(base/target)
    if __name__!='verify':put(root/target,(base/target).read_bytes())
method='gsc_vm_r232_actor_look.inc'
edit(v+method,
 (block(v+method,'/* A model tag is an entity read,','#include "gsc_vm_r402_source_look.inc"'),inc('method.inc')),
 ('        if(mapTag)m.lookExpected=&original;', '        m.lookExpected=&original;'))
edit(v+'gsc_session_map_actor_look.inc',
 ("static int session_map_look_offer(SessionMapActorLookLease*l){",
  "extern int R232MapLookMethod(const GscRuntime*,const GscEntityRef*,\n int(*)(void*),void*,const GscActorLookRequest*);\nint MapSessionLookReceiverMethod(const GscEntityRef*input,uint64_t instance,int now,\n int(*current)(void*),void*ctx){\n const SessionMapActorLookLease*l=sessionMapLookValidation;\n if(!l||l->checking||l->borrowed||l->taken||l->committed||\n    current!=session_map_look_nodes_current||!ctx||l->nonce!=(uintptr_t)ctx||\n    input!=&l->forwardedOwner||instance!=l->instance||now!=l->hostNow||\n    !session_map_actor_look_scope(l))return 0;\n return R232MapLookMethod(l->r,l->input,l->current,l->context,NULL);\n}\nstatic int session_map_look_offer(SessionMapActorLookLease*l){"))
edit(h+'g_cod1_actor_look_host.inc',
 ("extern int MapSessionLookCaller(int(*)(void*));",
  "extern int MapSessionLookCaller(int(*)(void*));\nextern int MapSessionLookReceiverMethod(const GscEntityRef*,uint64_t,int,int(*)(void*),void*);"),
 ("  if(input->slot<MAX_GENTITIES&&scriptModelThreads[input->slot].born&&!ActorLookPrivate(input,sizeof(*input)))\n   return ScriptTagReadMap(input,runtime,now,NULL,NULL,error,cap,current,ctx);\n  return current&&now==level.time&&cod1GenericMapOwner.program&&!cod1GenericOperation.busy&&\n   !cod1ActorLookOperation.busy&&!ActorLookPrivate(input,sizeof(*input))&&",
  "  int method;\n  if(ActorLookPrivate(input,sizeof(*input)))return 0;\n  method=MapSessionLookReceiverMethod(input,runtime,now,current,ctx);\n  if(method==GSC_ACTOR_LOOK_TAG_ORIGIN||method==GSC_ACTOR_LOOK_TAG_ANGLES)\n   return ScriptTagReadMap(input,runtime,now,NULL,NULL,error,cap,current,ctx);\n  return method==GSC_ACTOR_LOOK_NODES&&current&&now==level.time&&cod1GenericMapOwner.program&&!cod1GenericOperation.busy&&\n   !cod1ActorLookOperation.busy&&"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1941 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
