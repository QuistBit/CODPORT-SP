"""GAME method table, Actor VM contract, and original entity creation.
The VM getters, allocator, model index and world publication are controlled."""
import textwrap
from pathlib import Path
import struct,re,zipfile,sys,json,hashlib
game=Path(sys.argv[1])
raw=game.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def u(b,o=0):return struct.unpack_from('<I',b,o)[0]
pe=u(raw,60)
base=u(raw,pe+52)
image=bytearray(u(raw,pe+80))
for k in range(struct.unpack_from('<H',raw,pe+6)[0]):
    _,_,rva,n,off=struct.unpack_from('<8sIIII',raw,pe+24+struct.unpack_from('<H',raw,pe+20)[0]+40*k)
    image[rva:rva+n]=raw[off:off+n]
def z(a):
    if not base<a<base+len(image):return ''
    return bytes(image[a-base:a-base+64]).split(b'\0',1)[0].decode('ascii','replace')
def row(a):
    i=a-base
    return (hex(a),z(u(image,i)),hex(u(image,i+4)))
ev=Path('docs/optimization/native-game-runtime/evidence')
work=Path('build/native-game-runtime/iteration-0402')
factory=(ev/'iteration-0350/verify_retail_grenade_factory.py').read_text(encoding='utf-8')
header,body=factory.split('def verify(game, witness, reference_path):')
exec(header)
witness=work.parent/'iteration-0349/fraggrenade'
reference_path=ev/'iteration-0339/verify_retail_actor_grenade_reference.py'
exec(textwrap.dedent(body.split('    cases = {')[0]))
table=[row(a) for a in range(0x2008aaa0,0x2008aab0,8)]
assert table[1]==('0x2008aaa8','magicgrenademanual','0x20031f30')
uses=[]
with zipfile.ZipFile(game.parent/'main/pak5.pk3') as zf:
    for name in zf.namelist():
        if not name.lower().endswith('.gsc'):continue
        for line,value in enumerate(zf.read(name).splitlines(),1):
            if re.search(rb'(?i)\bmagicgrenade(manual)?\s*\(',value):
                uses.append([name,line,hashlib.sha256(zf.read(name)).hexdigest()])
assert len(uses)==1 and uses[0][:2]==['animscripts/death.gsc',530]
params,vec,scalar,err,obj=[ref.SHIM+i for i in [0x210,0x220,0x230,0x240,0x250]]
value_ptr=ref.SHIM+0x300
class Method(Fixture):
    def observe(self,cpu,ip,size,context):
        stack=cpu.reg_read(UC_X86_REG_ESP)
        if ip==params:
            self.trace.append('argc')
            self.stop_after_call(result=self.argc)
        elif ip==vec:
            index=self.get(stack+4)
            self.trace.append('vector'+str(index))
            self.vector(self.get(stack+8),(LAUNCH,VELOCITY)[index])
            self.stop_after_call()
        elif ip==scalar:
            assert self.get(stack+4)==2
            self.trace.append('scalar2')
            # Controlled VM float return in ST(0).
        elif ip in (err,obj):
            self.trace.append('object_error' if ip==obj else 'script_error')
            self.error=hex(self.get(stack+4))
            cpu.emu_stop()
        else:
            super().observe(cpu,ip,size,context)
def run(argc,seconds=None,actor=True,valid=True,held=False):
    t=Method()
    t.trace=[];t.argc=argc;t.error=None
    for p,v in [(0x200e9974,params),(0x200e9960,vec),(0x200e9948,scalar),(0x200e99ec,err),(0x200e99f8,obj)]:
        t.put(p,v)
    t.cpu.mem_write(scalar,b'\xd9\x05'+struct.pack('<I',value_ptr)+b'\xc3')
    t.cpu.mem_write(value_ptr,struct.pack('<f',seconds or 0))
    t.put(t.entity+0x1d8,0)
    if not actor:t.put(t.entity+0x108,0)
    if held:t.put(ref.ACTORS+0x1164,ref.OTHER+0x700)
    before=bytes(t.cpu.mem_read(ref.ACTORS,ref.ACTOR_SIZE))
    stack=ref.STACK+0xf000
    t.put(stack,ref.STOP)
    t.put(stack+4,ref.SLOT if valid else 2048)
    t.cpu.reg_write(UC_X86_REG_ESP,stack)
    t.cpu.emu_start(int(table[1][2],16),ref.STOP,count=15000)
    assert bytes(t.cpu.mem_read(ref.ACTORS,ref.ACTOR_SIZE))==before
    out=dict(argc=argc,actor=actor,valid=valid,held=held,seconds=seconds,reads=t.trace,error=t.error)
    if not valid or not actor or argc not in (2,3):
        assert not t.entries and t.error==('0x20093ce0' if not valid else '0x200933b8' if not actor else '0x200933e8')
        return out
    assert t.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP and t.cpu.reg_read(UC_X86_REG_ESP)==stack+4
    assert t.trace==['argc']*(argc-1)+['vector0','vector1','argc']+['scalar2']*(argc==3)
    assert t.entries[0][0]=='factory' and t.entries[0][2:]==[LAUNCH,VELOCITY]
    ticks=struct.unpack('<i',struct.pack('<I',t.entries[0][1]))[0]
    assert ticks==(int(struct.unpack('<f',struct.pack('<f',seconds))[0]*1000) if argc==3 else 5000)
    calls=[r[0] for r in t.entries]
    assert calls.count('publish')==calls.count('allocate')==1 and 'release_same_allocation' not in calls
    assert t.get(ref.SHOT+0x1a4)==(ref.TICK+ticks)&0xffffffff
    out.update(ticks=ticks,deadline=ref.TICK+ticks,events=calls)
    return out
samples=[run(2),run(3,3,held=True),run(3,0.7),run(3,0),run(3,-0.0625),run(1),run(4),run(1,actor=False),run(2,valid=False)]
out=dict(game=ref.GAME_SHA256,resource=WEAPON_SHA,uses=uses,table=table,actor_unchanged=True,health=0,cases=samples)
(work/'RETAIL.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
print([(s.get('ticks'),s['error']) for s in samples])
