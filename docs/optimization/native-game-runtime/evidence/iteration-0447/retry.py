from pathlib import Path
w=Path('build/native-game-runtime/iteration-0447')
source=(Path(__file__).parent/'original.py').read_text(encoding="utf-8-sig")
exec(source.split("def run(base):")[0])
def run(base,held):
    init(1)
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    step(base,1050)
    calls=[]
    def cb(_,ip,size,unused):
        sp=cpu.reg_read(SP)-4
        calls.append(int(vec(word(sp+16))[2]))
        p=word(sp+4)
        cpu.mem_write(p+4,bytes(0x2c))
        if len(calls)==1:cpu.mem_write(p+0x2e,b'\x01')
    addr=G+0x42b00 if base==G else END+128
    hook=cpu.hook_add(u.UC_HOOK_CODE,cb,begin=addr,end=addr)
    put(P+4,0);put(P+0x70,0);put(P+0x74,0);put(P+12,1)
    floats(P+0xc0,11);put(P+0xbc,11);put(P+0xc8,11);put(P+0xc4,0);put(P+0xcc,0)
    put(M+8,0x8000|(held<<9))
    rows=[]
    for time in (1100,1150):
        put(M+4,time);put(STACK,END)
        cpu.reg_write(SP,STACK)
        cpu.emu_start(base+locations['bounds'][int(base==C)],END,count=12000)
        assert cpu.reg_read(IP)==END and word(M+8)==0x8000|(held<<9)
        events=[word(P+0x78+4*j) for j in range(word(P+0x74))]
        assert events==([] if held else [142])
        assert word(P+12)&3==(1 if time==1100 else 2)
        rows.append([time,word(M+8),word(P+12)&3,events,int(vec(M+0xf4)[2])])
    cpu.hook_del(hook)
    assert calls==[50,50]
    return rows
a=[run(G,h) for h in range(2)]
assert a==[run(C,h) for h in range(2)]
print(a)
(w/'retry.json').write_bytes((json.dumps(a,indent=2)+'\n').encode())
