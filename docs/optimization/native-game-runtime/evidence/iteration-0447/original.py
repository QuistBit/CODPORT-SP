from pathlib import Path
w=Path('build/native-game-runtime/iteration-0447')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
exec(driver.read_text(encoding="utf-8-sig").split('for both,expected')[0])
fraction=1
for va in (0x2012766c,0x20127aec,0x300d0b4c,0x300d0fcc):put(va,400)
def run(base):
    init(1)
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    step(base,1050)
    def cb(_,ip,size,unused):
        sp=cpu.reg_read(SP)-4
        top=int(vec(word(sp+16))[2])
        calls.append([top,word(sp+28)])
        p=word(sp+4)
        cpu.mem_write(p+4,bytes(0x2c))
        if block==4:cpu.mem_write(p+0x2f,b'\x01')
        if top in (50,72) and block&(1 if top==72 else 2):
            cpu.mem_write(p+0x2e,b'\x01')
    addr=G+0x42b00 if base==G else END+128
    hook=cpu.hook_add(u.UC_HOOK_CODE,cb,begin=addr,end=addr)
    rows=[]
    for old,want,ban in [(1,0,0),(2,0,0),(2,1,0),(2,1,2),(2,2,4),(1,1,2)]:
        for held in (0,1):
            for block,elapsed in [(j,-1) for j in range(5)]+([(3,j) for j in (0,199,200,201,399)] if old==2 else []):
                calls=[]
                put(P+4,0);put(P+0x70,0);put(P+0x74,0)
                put(P+12,[0,2,1][old]|(ban<<17))
                height=[60,40,11][old]
                floats(P+0xc0,height);put(P+0xbc,height);put(P+0xc8,height);put(P+0xc4,0);put(P+0xcc,0)
                if elapsed>=0:
                    floats(P+0xc0,25);put(P+0xc4,1050-elapsed);put(P+0xcc,1)
                put(M+8,[0,0x8000,0x4000][want]|(held<<9))
                put(M+0x5c,0x200c011)
                put(STACK,END)
                cpu.reg_write(SP,STACK)
                try:cpu.emu_start(base+locations['bounds'][int(base==C)],END,count=12000)
                except Exception:
                    print(hex(cpu.reg_read(IP)),old,want,ban,held,block,calls)
                    raise
                assert cpu.reg_read(IP)==END
                rows.append([old,want,ban,held,block,elapsed,word(M+8)&0xc200,[0,2,1].index(word(P+12)&3),
                             [word(P+0x78+4*j) for j in range(word(P+0x74))],calls,int(vec(M+0xf4)[2])])
    cpu.hook_del(hook)
    return rows
a=run(G)
assert a==run(C)
print(len(a))
for row in a:
    if row[:4]==[2,1,0,0]:print(row)
(w/'original.json').write_bytes((json.dumps(a,separators=(',',':'))+'\n').encode())
