from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0557')
prev=w.parent/'iteration-0556'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0556/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0558' and b['source']['after']['sha256']=='4d7d935d4a7cc2087d668a2e3d98f5aeeba00f1085cc0aef5c6a1d912f7c97e5'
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
edit(h+'g_cod1_actor_bootstrap_host.inc',
 ("    if(name&&G_Cod1EntitySameAllocation(ref)){",
  "    /* Field 0 is common to all live entities. Field 14 on a typed\n     * spawner reads the same cell that activation consumes. Both owners\n     * validate the current allocation and copy values synchronously. */\n    if(name&&!Q_stricmp(name,\"classname\"))\n        return G_Cod1EntityReadClassnameField(ref,out,error,size);\n    if(name&&!Q_stricmp(name,\"count\")&&G_Cod1SpawnerIntakeIdentity(ref))\n        return G_Cod1SpawnerCountRead(ref,out,error,size);\n    if(name&&G_Cod1EntitySameAllocation(ref)){"),
 ("    return G_Cod1ActorTrainingFieldHost()->write(user,ref,name,value,error,size);",
  "    if(name&&!Q_stricmp(name,\"count\")&&G_Cod1SpawnerIntakeIdentity(ref))\n        return G_Cod1SpawnerCountWrite(ref,value,error,size);\n    return G_Cod1ActorTrainingFieldHost()->write(user,ref,name,value,error,size);"))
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
