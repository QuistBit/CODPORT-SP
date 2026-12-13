"""Local supplied builds. In-memory rig only, aggregate receipts."""
from pathlib import Path
import math,struct,hashlib,sys
def original(root,parts,other):
    e=Path('docs/optimization/native-game-runtime/evidence')
    f=e/'iteration-0356/verify_retail_dobj_pose_owner.py'
    source=f.read_text(encoding='utf-8-sig')
    block=source[:source.index('    cold=Fixture()')]+ '    return Fixture,game_ref\n'
    ns={}
    exec(compile(block,str(f),'exec'),ns)
    Fixture,ref=ns['compare'](root/'gamex86.dll',Path(sys.argv[-1]),e)
    from unicorn.x86_const import UC_X86_REG_ESP
    obj=ns['DOBJ']
    at=ns['ARENA']+0x2000
    name=at+0x100
    v,n,r=struct.unpack_from('<3H',parts)
    assert (v,n,r)==(14,47,1)
    count=n+r
    parents=[];qs=[];ts=[];names=[]
    pos=6+19*n
    for i in range(count):
        j=parts.index(0,pos)
        names.append(parts[pos:j])
        pos=j+25
        if i>=r:
            p=6+(i-r)*19
            parents.append(i-parts[p])
            ts.append(parts[p+1:p+13])
            q=struct.unpack_from('<3h',parts,p+13)
            w=int(math.sqrt(max(0,32767**2-sum(x*x for x in q)))+0.5)
            qs.append(struct.pack('<4h',*q,w))
    assert len(set(names))==count and len(parts)==pos+count
    tag=names.index(b'tag_player')
    class Rig(Fixture):
        def observe(self,cpu,ip,size,context):
            if ip==0x51B3DD:
                x=self.get(cpu.reg_read(UC_X86_REG_ESP)+4)
                assert x<128
                self.fold+=1
                self.stop_after_call(result=bytes([x]).lower()[0])
            elif ip==0x45CDC0:
                s=self.get(cpu.reg_read(UC_X86_REG_ESP)+4)
                assert s!=name
                raw=bytes(cpu.mem_read(s,40)).split(b'\0')[0]
                self.seen.append(raw)
                lower=raw
                self.stop_after_call(result=201+names.index(lower) if lower in names else 555)
            else:super().observe(cpu,ip,size,context)
        def select(self,text):
            self.cpu.mem_write(name,text+b'\0')
            self.put(ns['ACTIVE_VM'],ns['VM'])
            res=self.invoke(ns['SYSCALL'],(131,ref.SLOT,name))
            self.put(ns['ACTIVE_VM'],0)
            return res
        def read(self,index):
            self.events=[]
            self.put(ns['ACTIVE_VM'],ns['VM'])
            ptr=self.invoke(ns['TAG_BONE'],eax=index,ecx=self.entity)
            self.put(ns['ACTIVE_VM'],0)
            skel=self.get(obj+4)
            assert ptr==skel+0x30+64*index
            mask=int.from_bytes(self.cpu.mem_read(skel+0x20,16),'little')
            return bytes(self.cpu.mem_read(ptr,64)),mask,[x[1] for x in self.events if x[0]=='trap']
    a=Rig()
    a.seen=[];a.fold=0
    m=ns['MODEL']
    a.cpu.mem_write(obj+0x17,bytes([count]))
    a.put(m+0x380,at+0x200)
    a.cpu.mem_write(at+0x200,struct.pack('<H',count)+struct.pack('<48H',*range(201,249)))
    a.cpu.mem_write(m+0x384,bytes(parents))
    for k,j,data in [(12,0x400,b''.join(qs)),(16,0x600,b''.join(ts)),(20,0x900,parts[pos:])]:
        a.put(m+0x300+k,at+j)
        a.cpu.mem_write(at+j,data)
    def cases():
        return [a.select(x) for x in (b'TAG_player',b'tag_player',b'no_such_tag')]
    look=cases()
    assert a.seen==[b'tag_player',b'tag_player',b'no_such_tag'],a.seen
    assert look==[tag,tag,0xffffffff],look
    first,mask,seq=a.read(tag)
    second,bits,rep=a.read(tag)
    assert mask==bits==5 and first==second,(mask,bits,seq,rep)
    assert seq==[120,124,125,126,132] and rep==[120,132]
    a.put(ns['STAMP'],a.get(ns['STAMP'])+1)
    third,bits,again=a.read(tag)
    assert third==first and bits==mask and again==seq
    # Controlled new model in the same slot. Query names only, never use old rows.
    ver,c2,r2=struct.unpack_from('<3H',other)
    assert (ver,c2,r2)==(14,23,1)
    alt=[];off=6+19*c2
    for _ in range(c2+r2):
        j=other.index(0,off)
        alt.append(other[off:j]);off=j+25
    assert b'tag_player' not in alt and len(alt)==24
    a.cpu.mem_write(obj+0x17,bytes([len(alt)]))
    a.cpu.mem_write(at+0x200,struct.pack('<25H',len(alt),*[201+names.index(x) if x in names else 300+i for i,x in enumerate(alt)]))
    assert a.select(b'TAG_player')==0xffffffff
    return first,dict(replacement_index=-1,tag=tag,ready=mask,first=seq,repeat=rep,next_stamp=again,
        controlled_ascii_calls=a.fold,intern_calls=len(a.seen),lookup=look[:2]+[-1],original_game=hashlib.sha256((root/'gamex86.dll').read_bytes()).hexdigest(),
        original_engine=hashlib.sha256((Path(sys.argv[-1])).read_bytes()).hexdigest(),fixture=hashlib.sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest())
