"""Run the supplied spawn field producer, carry PS into linked commands."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0445')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
src=driver.read_text(encoding="utf-8-sig")
exec(src.split('for both,expected')[0])
from unicorn.x86_const import UC_X86_REG_EBP as BP
def z(a):return bytes(cpu.mem_read(a,64)).split(b'\0')[0].decode('ascii')
registry={}
for row in range(0x200a54e8,0x200a5549,24):
    name=z(word(row+4))
    default=int(z(word(row+8)))
    registry[name]=[word(row)+12,default]
    put(word(row)+12,default)
assert [registry[n][1] for n in ('bg_viewheight_standing','bg_viewheight_crouched','bg_viewheight_prone','bg_duck2prone_time','bg_prone2duck_time')]==[60,40,11,400,400]
for addr in (0x300d0b4c,0x300d0fcc):put(addr,400)
def spawn(heights):
    for n,h in zip(('prone','crouched','standing'),heights):
        put(registry['bg_viewheight_'+n][0],h)
    cpu.mem_write(P+0x30c,b'\xa5'*40)
    cpu.mem_write(P+0xbc,bytes(24))
    put(P+0xc4,777);put(P+0xd0,991)
    cpu.mem_write(E+0xac,b'\x5a'*24)
    for r,val in ((BX,E),(BP,P),(SP,STACK),(CW,0x27f),(TAG,0xffff)):cpu.reg_write(r,val)
    cpu.emu_start(0x200149e9,0x20014af5,count=128)
    assert cpu.reg_read(IP)==0x20014af5
    assert vec(E+0xac)==vec(P+0x30c)==[-15,-15,0]
    assert vec(E+0xb8)==vec(P+0x318)==[15,15,72]
    assert [word(P+0x324+k*4) for k in range(4)]==heights+[8]
    assert word(P+0xbc)==vec(P+0xc0)[0]==heights[2]
    assert word(P+0xc4)==word(P+0xd0)==0
    return dict(mins=vec(P+0x30c),maxs=vec(P+0x318),heights=heights+[8],desired=word(P+0xbc),eye=vec(P+0xc0)[0],target=word(P+0xc8))
init(1)
custom=spawn([13,39,58])
stock=spawn([11,40,60])
fraction=1
def run(base,mode,commands):
    init(mode)
    assert spawn([11,40,60])==stock
    out=[]
    flags=0
    trace_hits.clear()
    for j,want in enumerate(commands):
        result,seen=step(base,1050+50*j,buttons=[0,0x8000,0x4000][want],flags=flags)
        assert [x for x,v in seen][-3:]==['bounds','timer','adjacent']
        flags=result['flags']
        assert vec(P+0x30c)==vec(M+0xe8)==stock['mins']
        assert vec(P+0x318)==stock['maxs'] and vec(M+0xf4)[:2]==[15,15]
        assert result['origin']==[11,22,33] and result['velocity']==[7,-8,9]
        seq=word(P+0x74)
        assert seq<=4 and not trace_hits
        out.append([want,int(vec(M+0xf4)[2]),word(P+0xbc),word(P+0xc0),word(P+0xc4),word(P+0xc8),word(P+0xcc),flags&3,seq,word(P+0x78+4*((seq-1)&3)) if seq else 0])
    return out
rows=[]
for mode,commands in [(1,[0,2,1,1,1,1,2,0,0,0,0,0]),(1,[1,1,0,0,0,0]),(5,[1,2,0,1,2,0,0])]:
    a=run(G,mode,commands)
    b=run(C,mode,commands)
    assert a==b,(mode,a,b)
    rows.append([mode,a])
print(stock,rows)
data=dict(game=pins['game'],cgame=pins['cgame'],driver_lf=hashlib.sha256(driver.read_bytes().replace(b'\r\n',b'\n')).hexdigest(),registry=registry,stock=stock,custom=custom,rows=rows)
(w/'original.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
