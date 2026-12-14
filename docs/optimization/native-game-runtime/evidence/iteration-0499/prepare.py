from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0499')
prev=w.parent/'iteration-0496'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0496/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1936
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
p='src/cgame/cg_cod1_face_unmounted_actor.inc'
s=read(base/p)
edit(p,(s[s.index('static int CGFA4_BuildBank('):s.index('#include "cg_cod1_face_resource40.inc"')],read(source/'profile.inc').rstrip()+'\n'),
 (' memcpy(localPhases,s->cod1TurretActorPhases,sizeof(localPhases));',
  ''' /* The shared clock may present a different profile from the snapshot. */
 if(!r||(s->cod1TurretActorVersion!=COD1_SOURCE_POSE_WIRE_VERSION&&!CGFA4_Current(lease))||!CGFA4_PrepareProfile(lease,r,s->cod1TurretActorVersion))return 0;
 memcpy(localPhases,s->cod1TurretActorPhases,sizeof(localPhases));'''),
 ('}else if(!r||!CGFA4_Current(lease)||(!fixed&&','}else if((!fixed&&'))
edit('src/cgame/cg_cod1_face_resource40.inc',
 ('int recyclable=0,hit=0;', 'int recyclable=0,hit=0,wire=l->actor.cod1TurretActorVersion;'),
 ('!CGFA4_LoadClips(l)', '!CGFA4_Current(l)'),
 ('if(hit)return slot;', 'if(hit)return CGFA4_PrepareProfile(l,slot,wire)?slot:NULL;'),
 ('return cgfa4Resources+i;', 'return CGFA4_PrepareProfile(l,cgfa4Resources+i,wire)?cgfa4Resources+i:NULL;'),
 ('||!CGFA4_BuildBank(l,&staged)', ''')goto done;
 staged.version=version;
 staged.bank.bones=staged.resource->assembly->topology.boneCount;
 if(!CGFA4_PrepareProfile(l,&staged,wire)'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==2,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
