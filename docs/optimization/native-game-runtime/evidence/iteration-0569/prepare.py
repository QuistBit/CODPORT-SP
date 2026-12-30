from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0569')
prev=w.parent/'iteration-0568'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0568/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0570' and b['source']['after']['sha256']=='b5ad53375d2969689107308d507de0d79be94214fddc74b643152b4008b73017'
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
edit('src/game/g_cod1_actor.h',
 ("int G_Cod1ActorReadModelField(const GscEntityRef *,GscStringCastValue *,char *,size_t);",
  "int G_Cod1ActorReadModelField(const GscEntityRef *,GscStringCastValue *,char *,size_t);\nint G_Cod1ActorReadMapModelField(const GscEntityRef *,GscStringCastValue *,char *,size_t,int(*)(void*),void*);"))
edit(h+'g_cod1_actor_model_read.inc',
 ("int G_Cod1ActorReadModelField(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size) {\n",
  "static int ActorReadModelFieldSelected(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size,\n    int (*current)(void*),void *context) {\n"),
 ("    r243ActorModelReadActive=&f;\n",
  "    r243ActorModelReadActive=&f;\n    /* A map read owns the same actor snapshot before and after each\n     * map callback. Do not select a replacement actor on reentry. */\n    if(current&&(!ActorModelReadCurrent(&f)||current(context)!=1||!ActorModelReadCurrent(&f)))goto done;\n"),
 ("done:\n",
  "done:\n    if(ok&&current)ok=ActorModelReadCurrent(&f)&&current(context)==1&&ActorModelReadCurrent(&f);\n"),
 ("    if(diagnostic)EntityError(error,size,\"model field registration, resource, map or query owner changed\");\n    return 0;\n}",
  "    if(diagnostic)EntityError(error,size,\"model field registration, resource, map or query owner changed\");\n    return 0;\n}\nint G_Cod1ActorReadModelField(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size) {\n    return ActorReadModelFieldSelected(input,out,error,size,NULL,NULL);\n}\nint G_Cod1ActorReadMapModelField(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size,\n    int (*current)(void*),void *context) {\n    return current&&ActorReadModelFieldSelected(input,out,error,size,current,context);\n}"))
edit(h+'g_cod1_actor_bootstrap_host.inc',
 ("    if(name&&!Q_stricmp(name,\"anim_pose\"))\n        return G_Cod1ActorReadMapPoseField(ref,out,error,size);",
  "    if(name&&!Q_stricmp(name,\"model\")){\n        GscMapExecutionCertificate map=cod1ActorPrefixHost.map_certificate;\n        return G_Cod1ActorReadMapModelField(ref,out,error,size,Cod1CampaignFieldCurrent,&map);\n    }\n    if(name&&!Q_stricmp(name,\"anim_pose\"))\n        return G_Cod1ActorReadMapPoseField(ref,out,error,size);"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
