"""Private compatibility witness. Only controlled command and binding services."""
from pathlib import Path
import struct,hashlib,sys,json
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EIP as PC,UC_X86_REG_ESP as SP,UC_X86_REG_EAX as AX
w=Path('build/native-game-runtime/iteration-0581')
uc=Uc(UC_ARCH_X86,UC_MODE_32)
def load(p,base,digest):
    data=Path(p).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    u=lambda a:struct.unpack_from('<I',data,a)[0]
    h=lambda a:struct.unpack_from('<H',data,a)[0]
    n=u(60);opt=n+24
    assert h(opt)==267 and u(opt+28)==base
    uc.mem_map(base,(u(opt+56)+4095)&~4095)
    uc.mem_write(base,data[:u(opt+60)])
    for j in range(h(n+6)):
        a=opt+h(n+20)+j*40
        first,size,disk=u(a+12),u(a+16),u(a+20)
        if size:uc.mem_write(base+first,data[disk:disk+size])
    return digest
game=load(sys.argv[1],0x20000000,'27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577')
engine=load(sys.argv[2],0x400000,'4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02')
cg=load(sys.argv[3],0x30000000,'6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b')
def dw(a):return struct.unpack('<I',uc.mem_read(a,4))[0]
def put(a,v):uc.mem_write(a,struct.pack('<I',v))
def string(a):return bytes(uc.mem_read(a,128)).split(b'\0')[0].decode('ascii')
def reg(r):return uc.reg_read(r)
def arg(i):return dw(reg(SP)+i*4)
def ret(value=0):
    pc=arg(0)
    uc.reg_write(AX,value)
    uc.reg_write(SP,reg(SP)+4)
    uc.reg_write(PC,pc)
assert dw(0x200a4bfc)==0x20030f10 and string(dw(0x200a4bf8))=='getkeybinding'
assert dw(0x44b310+152*4)==0x44b225 and dw(0x30018f3c+14*4)==0x30018e3d
assert string(dw(0x30060498))=='+activate'
assert dw(0x3011e0a4)==0 and dw(0x3006636c)==0xffffffff
commands=[string(dw(0x30060138+i*24))for i in range(42)]
assert len(set(commands))==42 and commands[36]=='+activate'
area=0x72000000
uc.mem_map(area,0x20000)
stop=area+0x100
bridge=area+0x200
owner=area+0x500
services=area+0x1000
scan=area+0x300
name=area+0x400
buf=area+0x3000
sp=area+0x1f000
put(0x200a4834,bridge)
put(owner+0x48,0x30018cd0)
put(0x300ceb0c,services)
put(services+0xa4,name)
put(services+0xa8,scan)
# Production VM values are observed only at the type-specific import boundary.
imports={0x200e994c:0x469f50,0x200e99b0:0x46a820,0x200e9998:0x46a750,0x200e99ac:0x46a8f0,0x200e997c:0x46a580}
for a,v in imports.items():put(a,v)
for i,a in enumerate((0x202e05da,0x202e05dc,0x202e058c),1):uc.mem_write(a,struct.pack('<H',i))
def observe(cpu,ip,n,user):
    if ip==bridge:
        assert arg(1)==152 and arg(2)==buf
        # The GAME import passes a contiguous array starting at the opcode.
        top=reg(SP)
        put(top-4,top+4);put(top-8,bridge+4)
        uc.reg_write(SP,top-8);uc.reg_write(PC,0x44a2f0)
    elif ip==bridge+4:
        uc.reg_write(SP,reg(SP)+4)
        return ret(reg(AX))
    elif ip==0x469f50:
        assert arg(1)==0
        return ret(buf)
    elif ip==0x46a820:
        values.append('array');return ret()
    elif ip==0x46a750:
        values.append(string(arg(1)));return ret()
    elif ip==0x46a8f0:
        values.append(arg(1));return ret()
    elif ip==0x46a580:
        values.append(arg(1));return ret()
    elif ip==0x30018cd0:
        assert arg(1)==14 and arg(2)==buf and dw(0x13f9db4)==owner
        entries.append(1)
    elif ip==0x30039540:refreshes.append(1)
    elif ip==scan or ip==name:
        index,dest,limit=arg(1),arg(2),arg(3)
        assert dw(0x13f9db4)==owner and index<256
        if ip==scan:
            assert limit==256
            scans.append(index)
            data=cells.get(index,'')
        else:
            assert limit==128
            names.append(index)
            data=labels[index]
        uc.mem_write(dest,data.encode()+b'\0')
        return ret()
    else:raise AssertionError(hex(ip))
for p in (bridge,bridge+4,0x30018cd0,0x30039540,scan,name,*imports.values()):
    uc.hook_add(UC_HOOK_CODE,observe,begin=p,end=p)
labels={9:'KEY_TAB',13:'KEY_ENTER',102:'F',200:'KEY_MOUSE1'}
cells={102:'+activate'}
current=None;cache={}
rows=[]
def read(connected,time,command):
    global current,cache,entries,refreshes,names,scans,values
    entries=[];refreshes=[];names=[];scans=[];values=[]
    put(0x14bd620,owner if connected else 0)
    put(0x3011e0a4,time)
    put(0x13f9db4,owner+0x100)
    uc.mem_write(buf,command.encode()+b'\0')
    uc.reg_write(SP,sp);put(sp,stop)
    prior=current
    uc.emu_start(0x20030f10,stop,count=3000000)
    assert reg(PC)==stop and reg(SP)==sp+4 and dw(0x13f9db4)==owner+0x100
    assert len(entries)==int(connected) and len(refreshes)==int(connected and current!=time)
    expected=[]
    if connected and current!=time:
        current=time;cache={}
        for c in commands:
            found=[]
            for key in range(256):
                expected.append(key)
                if cells.get(key,'').lower()==c.lower():
                    found.append(key)
                    if len(found)==2:break
            cache[c.lower()]=found
    want=cache.get(command.lower(),[]) if connected else []
    assert scans==expected and names==want
    assert values==['array',labels[want[0]] if want else 'KEY_UNBOUND',1,labels[want[1]] if len(want)==2 else '',2,len(want),3],values
    rows.append(dict(module=connected,time=time,cache_before=prior,entries=len(entries),refresh=len(refreshes),
        scans=len(scans),returned=values[-2],indices=names))
read(False,0,'+activate')
read(True,0,'+activate')
cells={13:'+activate',200:'+AcTiVaTe'}
read(True,0,'+ACTIVATE')
read(True,50,'+activate')
cells[9]='+activate'
read(True,100,'+activate')
read(True,100,'+unknown')
cells={}
read(True,150,'+activate')
read(False,200,'+activate')
read(True,150,'+activate')
result=dict(game=game,engine=engine,cgame=cg,rows=rows,commands=len(commands),
    calls=sum(x['entries']for x in rows),refreshes=sum(x['refresh']for x in rows),scans=sum(x['scans']for x in rows),
    boundary='GAME 30F10 and original ENGINE dispatch 152, vmMain 14, CGAME at 1B260. Controlled VM value imports, CGAME module handle, clock, command cells and key labels. No snapshot simulation or live user bindings.')
data=(json.dumps(result,indent=2)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists():p.write_bytes(data)
assert p.read_bytes()==data
print(result['calls'],result['refreshes'],result['scans'])
