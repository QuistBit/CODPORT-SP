"""Direct shared bounds consumer with actual spawn fields, before and after a link."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0445')
exec((w/'original.py').read_text(encoding="utf-8-sig").split('init(1)')[0])
fraction=1
def walk(base):
    global route
    init(1)
    spawn([11,40,60])
    _,seen=step(base,1050)
    assert seen[-1][0]=='adjacent'
    def cb(_,ip,size,unused):
        sp=cpu.reg_read(SP)-4
        calls.append(vec(word(sp+16)))
        # E0444 collision hook provided the fraction. Set remaining no-solid flags.
        cpu.mem_write(word(sp+4)+4,bytes(0x2c))
        if j==6:cpu.mem_write(word(sp+4)+0x2e,b'\x01')
    addr=G+0x42b00 if base==G else END+128
    hook=cpu.hook_add(u.UC_HOOK_CODE,cb,begin=addr,end=addr)
    rows=[]
    for j,(mode,want) in enumerate([(0,0),(1,0),(0,0),(0,1),(0,0),(1,1),(0,0),(0,0)]):
        calls=[]
        put(P+4,mode);put(M+4,1100+50*j);put(M+8,0x8000 if want else 0)
        put(STACK,END)
        cpu.reg_write(SP,STACK)
        cpu.emu_start(base+locations['bounds'][int(base==C)],END,count=12000)
        assert cpu.reg_read(IP)==END
        rows.append([mode,want,word(P+12)&3,vec(M+0xf4),word(P+0xbc),calls])
    cpu.hook_del(hook)
    return rows
a=walk(G);b=walk(C)
print(a)
assert a==b
(w/'ordinary.json').write_bytes((json.dumps(a,indent=2)+'\n').encode())
