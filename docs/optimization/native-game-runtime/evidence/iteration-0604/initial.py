"""Reproduce the reviewed PCM service and the narrow loaded-loop bridge.
Only frozen project blobs are read. Never edit a checkout or another proposal."""
from pathlib import Path
import json,sys,hashlib,subprocess,shutil
w=Path('build/native-game-runtime/iteration-0602/owner-study/integration/sample-loop')
base=w.parent.parent/'readers-src'
source=Path(__file__).parent
root=w/'candidate-src'
priorService='f20622696db7cc08f88f38feba5a05e4c976e4b2'
acceptedService='5b287dc9d35a86315ad576b17bc0d923c7acabb8'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def scan(d):return {p.relative_to(d).as_posix():pin(p.read_bytes()) for p in (d/'src').rglob('*') if p.is_file()}
def aggregate(a):return pin(json.dumps(a,sort_keys=True,separators=(',',':')).encode())
def write(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def save(p,x):write(p,(json.dumps(x,indent=2,sort_keys=True)+'\n').encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def raw(k):return (base/k).read_bytes()
def term(k):return b'\r\n' if b'\r\n' in raw(k) else b'\n'
def blob(rev,k):return subprocess.check_output(['git','show',rev+':'+k])
def inc(k):return (source/k).read_text('utf-8-sig').strip('\n')
def sub(t,a,b):
    assert t.count(a)==1,(a,t.count(a))
    return t.replace(a,b)
before=scan(base)
assert len(before)==1942 and aggregate(before)['sha256']=='8d6a3519eddb20f65896597930ec7655765eb975a600c486ac7b6fe1f616dd6b'
edits={}
pinned={}
def reviewed(k,exists=True):
    # The entire preimage of each modified file must equal the archived one.
    if exists:assert lf(raw(k))==blob(priorService,k),k
    else:assert k not in before,k
    b=blob(acceptedService,k)
    pinned[k]=pin(b)
    edits[k]=b.replace(b'\n',term(k) if exists else b'\n')
def edit(k,*pairs):
    orig=edits[k] if k in edits else raw(k)
    t=lf(orig).decode('utf-8')
    for a,b in pairs:t=sub(t,a,b)
    edits[k]=t.encode().replace(b'\n',b'\r\n' if b'\r\n' in orig else b'\n')
c='src/client/'
g='src/game/'
h=g+'gsc_host/'
# Earlier E0128..E0134 compatibility work, same mixer, cache and AL base.
for k in ('snd_dma.c','snd_mix.c','snd_al_lab.cpp','snd_al_lab.h','snd_al_lab.inc'):
    reviewed(c+k)
for k in ('snd_cod1_loaded_al.inc','snd_cod1_loaded_loop.inc','snd_cod1_loaded_owner.h','snd_cod1_loaded_owner.inc','snd_al_loaded.inc'):
    reviewed(c+k,False)
reviewed(g+'bg_cod1_sound_channel.h',False)
# The later E0591 voice/loop files have two additional dispatch paths.
# Preserve them. Only master visibility and loaded cleanup are adopted.
edit(c+'snd_cod1_voice.inc',('t->request.mix_mode==2&&SCV_MasterActive()', 't->request.mix_mode==2&&S_Cod1AliasMasterActive()'))
selected=set(edits)|{c+'snd_cod1_loop_sound.inc',g+'bg_cod1_loop_sound.h',h+'g_cod1_loop_delivery_host.inc',h+'g_cod1_loop_sound_host.inc'}
save(w/'service.json',pinned)
print(len(pinned),aggregate(pinned))
if not root.exists():
 root.mkdir()
 for p in base.rglob('*'):
    if not p.is_file():continue
    k=p.relative_to(base).as_posix()
    if k not in selected:write(root/k,p.read_bytes())
for k,b in edits.items():write(root/k,b)
print(aggregate(before))
