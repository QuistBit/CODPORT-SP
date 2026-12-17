"""Exhaustively check short-circuit evaluation order for the generated selector."""
import hashlib, json, runpy, subprocess
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0640').resolve()
here=Path(__file__).parent.resolve()
x=runpy.run_path(str(here/'observe.py'),run_name='verify')
assert len(x['terms'])==12
before=x['guard'][4:x['guard'].index('){E641Mark')]
after=x['chain']
for i,t in enumerate(x['terms'],1):
    replacement='step(%d)'%i
    assert before.count(t)==after.count(t)==1
    before=before.replace(t,replacement)
    after=after.replace(t,replacement)
assert (w/'candidate-src/src/game/gsc_host/g_cod1_actor_map_select.inc').read_text('utf-8-sig')==x['after']
data=r'''#include <stdio.h>
static unsigned bits,seen,calls;
static int step(unsigned id) {
 if(id!=calls+1 || id>12){seen=0x10000u;return 1;}
 ++calls;
 seen|=(1u<<(id-1));
 return (int)(bits&(1u<<(id-1)));
}
int main(void) {
 unsigned i,old,oldCalls,oldSeen,now;
 int e642Which;
 for(bits=0;bits<4096;++bits) {
  calls=seen=0;
  old=!!(@BEFORE@);
  oldCalls=calls;oldSeen=seen;
  e642Which=0;
  calls=seen=0;
  now=!!(@AFTER@);
  i=1;
  while(i<12u && !(bits&(1u<<(i-1))))++i;
  if(now!=old || now!=(unsigned)!!bits || oldCalls!=calls || oldSeen!=seen ||
    i!=calls || seen!=((1u<<i)-1u) || (unsigned)e642Which!=i)return 1;
 }
 puts("PASS x86 ordered=4096 first=12 short-circuit=4096");
 return 0;
}
'''.replace('@BEFORE@',before).replace('@AFTER@',after)
root=w/'guard-x86'
if __name__!='verify':
    root.mkdir()
    (root/'check.c').write_bytes(data.encode())
    for name,args in [('compiler',['cl.exe','/nologo','/O2','/MT','/W4','/WX','check.c']),('result',['check.exe'])]:
        if name=='result':args=[root/'check.exe']
        with (root/(name+'.log')).open('xb') as f:
            p=subprocess.run(args,cwd=root,stdout=f,stderr=subprocess.STDOUT,timeout=60)
        (root/(name+'.exit')).write_bytes((str(p.returncode)+'\n').encode())
        p.check_returncode()
assert (root/'check.c').read_bytes()==data.encode()
assert all((root/(n+'.exit')).read_bytes()==b'0\n' for n in ('compiler','result'))
log=(root/'result.log').read_bytes()
assert log.strip()==b'PASS x86 ordered=4096 first=12 short-circuit=4096'
exe=(root/'check.exe').read_bytes()
offset=int.from_bytes(exe[60:64],'little')
assert exe[offset:offset+6]==b'PE\0\0L\x01'
summary=dict(operands=12,combinations=4096,arch='x86',source=x['pin'](data.encode()),result=log.decode().strip(),
    compiled=x['pin'](exe),compiler=x['pin']((root/'compiler.log').read_bytes()),exit_codes=[0,0])
b=(json.dumps(summary,indent=2)+'\n').encode()
if __name__!='verify':
    with (w/'ORDER.json').open('xb') as f:f.write(b)
assert b==(w/'ORDER.json').read_bytes()==(here/'ORDER.json').read_bytes().replace(b'\r\n',b'\n')
print(summary['result'])
