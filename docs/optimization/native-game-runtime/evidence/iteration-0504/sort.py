from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0504')
sites=json.loads((w/'SITES.json').read_bytes())
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=100000000)
 except Exception:
    print('stop',hex(m.reg_read(PC)),hex(arg(0)));raise
 assert m.reg_read(PC)==end
def w16(a,t):m.mem_write(a,struct.pack('<H',t&65535))
def u16(a):return struct.unpack('<H',rd(a,2))[0]
def sig(d):return {'bytes':len(d),'sha256':sha(d)}
def save(name,v):(w/name).write_bytes((json.dumps(v,indent=2)+'\n').encode())
def sorted_level(name):
 s=sites['levels'][name]
 raw=(w/(name+'.bin')).read_bytes()
 assert sig(raw)==s['records']
 n=s['nodes']
 assert len(raw)==116*n<=2048*116
 put(naddr,n,0)
 m.mem_write(base,raw);put(0x202dc120,0)
 m.mem_write(mapped,b'\xff\xff'*n)
 go(0x2006ff50)
 assert get(naddr)==n and not get(0x202dc120)
 prefix=get(naddr+4)
 assert 0<prefix<=n
 data=rd(base,116*n);order=rd(mapped,2*n)
 for i in range(n):
    k=u16(mapped+i*2)
    assert k<n and u16(base+116*k+0x28)==i
    assert (k<prefix)==(0<u16(base+116*k+0x50)<0x8000)
 def target(i):
    k=u16(mapped+i*2)
    a=base+116*k
    return [i,k,u16(a+0x50),u16(a+0x52),get(a+0x48)]
 refs=[target(t['authored'][0]) for t in s['calls']]
 assert all(r[1]<prefix for r in refs)
 print(name,n,prefix,len(refs))
 (w/(name+'.sorted')).write_bytes(data+order)
 return dict(count=n,prefix=prefix,sorted=sig(data),order=sig(order),targets=refs)
sorted_sets={name:sorted_level(name) for name in sorted(sites['levels'],key=lambda x:x=='pathfinder')}
save('SORT.json',dict(game=sha(game),levels=sorted_sets))
