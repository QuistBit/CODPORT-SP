from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0505')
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

ev504=json.loads(pinned(504,'SORT.json'))
prev=w.parent/'iteration-0504'
level='pathfinder'
raw=(prev/(level+'.bin')).read_bytes()
assert sig(raw)==json.loads(pinned(504,'SITES.json'))['levels'][level]['records']
n=len(raw)//116
ent=0x2012fa80
client=heap+0x100000
pool=heap+0x200000
put(0x202db220,client,ent)
put(0x202db238,pool)
put(0x20125608,0xffffffff)
put(0x2029894c,0)
put(0x202db230,0,0)
m.reg_write(UC_X86_REG_FPCW,0x27f)
m.mem_write(pool,b'\xcc'*0x60*36)
for k in range(36):put(pool+k*0x60+0x5c,0xffffffff)
dispatch=0x2001cd70
table=vec(0x2001cf4c,25)
assert [table.index(a) for a in (0x2001cdb7,0x2001cde5,0x2001cdd7)]==[2,3,4]
trace=[]
def hit(pc):
 a=pc-0x20000000
 trace.append(format(a,'05X'))
 if a in (0x6f7a0,0x6fa10,0x6fa70,0x6fb20,0x14900,0x184f0,0x44860,0x46090):ret(0)
for a in (0x14800,0x6fde0,0x6ff50,0x6f7a0,0x6fa10,0x6fa70,0x6fb20,0x45f30,0x72e90,
          0x148d0,0x14900,0x14ca0,0x184f0,0x46200,0x44860,0x72f10,0x46090,0x72f60,0x64cf,0x464d1):
 pc=a+0x20000000
 m.hook_add(UC_HOOK_CODE,lambda u,p,n,d:hit(p),begin=pc,end=pc)
for k,a in enumerate((0x200e9a00,0x200e9a90,0x200a4834)):
 pc=heap+0xc0000+k*16
 put(a,pc)
 m.hook_add(UC_HOOK_CODE,lambda u,p,n,d:ret(),begin=pc,end=pc)
def check_live(s,time,connected):
 assert rd(ent+0x118,1)==b'\1' and u16(ent+6)==0
 assert get(ent+0x104)==client and get(ent+0x108)==0 and get(ent+0x10c)==s
 assert get(client+0x73e0)==connected
 assert get(s)==ent and get(s+4)==2 and get(s+0x2c)==0x3f800000 and get(s+0x5c)==time
 assert sum(get(pool+0x60*i+0x5c)<0x80000000 for i in range(36))==1
def cycle(i,begin):
 time=1000+i*50
 slot=i if i<36 else i%36
 p=pool+0x60*slot
 put(naddr,n,0)
 m.mem_write(base,raw)
 put(0x202dc120,0);put(0x202db258,time)
 trace.clear()
 go(dispatch,2,0)
 assert m.reg_read(AX)==0
 check_live(p,time,1)
 assert rd(p+0x40,16)==bytes(16)
 assert rd(base,116*n)+rd(mapped,n*2)==(prev/(level+'.sorted')).read_bytes()
 assert trace.index('6FF50')<trace.index('45F30')<trace.index('72E90')
 connect=trace.copy()
 put(p+0x44,base+116*3)
 if begin:
    go(dispatch,3,0)
    check_live(p,time,2)
    assert get(p+0x44)==base+116*3
    assert trace[len(connect):]==['148D0','14900']
 go(dispatch,4,0)
 assert get(client+0x73e0)==0 and rd(ent+0x118,1)==b'\0' and not get(ent+0x10c)
 assert get(p+0x5c)==0xfffffffe-i
 assert get(ent+0x98)==i+1
 assert trace.count('72E90')==trace.count('72F10')==1
 assert trace.index('46200')<trace.index('72F10')<trace.index('72F60')<trace.index('464D1')
 assert ('184F0' in trace)==begin
 return dict(slot=slot,time=time,stamp=-2-i,begin=begin,trace=trace.copy())
cases=[cycle(i,i%3!=1) for i in range(38)]
print([v['slot'] for v in cases],cases[0]['trace'])
save('ORIGINAL.json',dict(game=sha(game),level=level,controls=['graph services after sort','spawn body','connected exit helper','auxiliary release','reference cleanup','ENGINE callbacks'],cases=cases))
