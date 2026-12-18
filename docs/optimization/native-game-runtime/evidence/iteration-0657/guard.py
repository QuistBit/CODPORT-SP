"""Compile only the synchronous guard with controlled providers."""
from pathlib import Path
import subprocess as sp,json,hashlib
if not __debug__:raise RuntimeError('Assertions required')
w=Path('build/native-game-runtime/iteration-0657').resolve()
here=Path(__file__).parent.resolve()
d=w/'guard'
def read(p):return p.read_text('utf-8-sig')
def part(s,a,b):
    f=s.index(a)
    return s[f:s.index(b,f)]
def pin(b):return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def run(a):
    t=sp.run(a,cwd=d,capture_output=True,timeout=60)
    b=t.stdout+t.stderr
    print(b.decode(errors='replace'),flush=True)
    assert t.returncode==0
    return b
src=read(w/'isolated/src/game/g_main.c')
fixture=read(w.parent/'iteration-0652/candidate-src/src/game/cod1_gsc/gsc_fixture.h')
ref=next(s for s in fixture.splitlines() if s.endswith('} GscEntityRef;'))
identity=read(here/'motion-m47/identity.h')
turn=part(src,'typedef struct {\n    M47Identity id;','static int M47InFrame')
turn=turn.replace('int X42Identify(int);','')
defs=part(src,'#define X42_SLOT','int X42Identify(int code)')
defs=defs.replace(' int active,edge,',' int active,observed,edge,')
defs=defs.replace('static int x42OpenP,x42OpenH,x42OpenFrame,x42Miss,x42Visits,x42Seen;','static int x42Visits;')
head='#include <stdint.h>\n#include <assert.h>\n#include <stddef.h>\n#include <stdio.h>\n#include <string.h>'
code='\n'.join([head,ref,identity,turn,part(read(here/'x41/origin.h'),'typedef struct','int C141Held'),defs,read(here/'fixture.c')]).encode()
if __name__=='__main__':
    d.mkdir()
    (d/'guard.c').write_bytes(code)
    args=['cl','/nologo','/TC','/std:c11','/W3','/WX','/O2','/MP1','/MT','guard.c']
    b=run(args)
    log=run([str(d/'guard.exe')])
    (d/'guard.log').write_bytes(b+log)
    m=dict(source=pin(code),command=args,exe=pin((d/'guard.exe').read_bytes()),result=log.decode().strip(),
           log=pin(b+log),codes=[0,0],guard=pin(read(here/'bound.inc').encode()))
    (w/'GUARD.json').write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
else:
    m=json.loads((here/'GUARD.json').read_bytes())
    assert m['source']==pin(code)==pin((d/'guard.c').read_bytes())
    assert m['guard']==pin(read(here/'bound.inc').encode())
    assert m['exe']==pin((d/'guard.exe').read_bytes()) and m['log']==pin((d/'guard.log').read_bytes())
    assert m['codes']==[0,0] and m['result'].encode() in (d/'guard.log').read_bytes()
    print(m['result'])
