from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0459')
prev=w.parent/'iteration-0458'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0458/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['isolated']['all'] and len(before)==1918
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
prefix='src/game/gsc_host/'
main=prefix+'g_cod1_gsc_test.c'
training=prefix+'g_cod1_training_turret_host.inc'
common=prefix+'g_cod1_select_thread_entities.inc'
put(root/common,(read(w/'select.inc').rstrip()+'\n').encode())
first='gsc_session_select_r243_thread_entities(gscTestSession,G_Cod1ScriptThreadAuthorityHost(),error,'
second='gsc_session_select_entity_links(gscTestSession,G_Cod1EntityLinkHost(),error,'
for target in [main,training]:
    orig=read(base/target)
    new=sub(orig,first,'GscSelectThreadEntities(gscTestSession,error,')
    if target==training:
        new=sub(new,'     '+second+'size)&&\n','')
    else:
        inc='#include "g_cod1_training_turret_host.inc"'
        new=sub(new,inc,'#include "g_cod1_select_thread_entities.inc"\n'+inc)
    put(root/target,new.encode())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1919 and set(changes)=={main,training,common}
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
for name in ('WolfSP.exe','uix86.dll','cgamex86.dll'):
    assert pin((prev/'pair/bin'/name).read_bytes())==b['artifacts'][name]
put(w/'source.json',(json.dumps(dict(before=b['isolated']['all'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
