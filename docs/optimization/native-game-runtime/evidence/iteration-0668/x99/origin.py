"""Prove the retained extracts match the old code and the textual X86 result."""
from pathlib import Path
import hashlib, re, subprocess

if not __debug__:
    raise RuntimeError('checks required')
w=Path('build/worker/x87/stand')
root=Path(__file__).parent.parent
patch=(root/'x86/clear.patch').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(patch).hexdigest()=='ca38d8d21e32fd768c9578411be099e8a0ffa11515c0bcc3f2f82a3bddf40318'
changes={}
for chunk in patch.decode().split('diff --git ')[1:]:
    name=chunk.split()[0].split('/')[-1]
    changes[name]=re.split(r'^@@ .*?@@.*?\n',chunk,flags=re.M)[1:]


def code(name):
    name='g_cod1_actor_'+name+'.inc'
    s=subprocess.check_output(['git','show','9ac023f63f760d4de3f3733bccf8baa3caafea53:src/game/gsc_host/'+name]).decode()
    dst=s
    for part in changes.get(name,[]):
        lines=part.splitlines(keepends=True)
        a,b=[''.join(line[1:] for line in lines if line[0] in (' ',op)) for op in '-+']
        assert dst.count(a)==1
        dst=dst.replace(a,b)
    print(name,*[hashlib.sha256(v.encode()).hexdigest() for v in (s,dst)])
    return s,dst


original,changed=code('scripted_record')
notify,updated=code('named_notify')
mutate,_=code('scripted_frame')
face,_=code('face_frame')
for side,sources in [('baseline',[original,notify,mutate]),('candidate',[changed,updated,mutate]),('fence',[face])]:
    text=(w/(side+'.inc')).read_text()
    functions=re.split(r'(?=^static (?:int|void) Actor)',text,flags=re.M)[1:]
    assert len(functions)=={'baseline':4,'candidate':7,'fence':4}[side]
    for f in functions:
        block=f.split('#undef')[0].strip()
        assert sum(block in s for s in sources)==1, block[:48]
    print(side,len(functions))
