from pathlib import Path
w=Path('build/native-game-runtime/iteration-0446')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
exec(driver.read_text(encoding="utf-8-sig").split('for both,expected')[0])
fraction=1
def run(base):
    init(1)
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    step(base,1050)
    rows=[]
    for old in (0,1,2):
        for want in (0,1,2):
            for ban in range(7):
                for held in (0,1):
                    put(P+4,0);put(P+0x70,0);put(P+0x74,0);put(P+0x78,0)
                    put(P+12,[0,2,1][old]|(ban<<17))
                    put(M+8,[0,0x8000,0x4000][want]|(held<<9))
                    put(STACK,END)
                    cpu.reg_write(SP,STACK)
                    stop=0x20005d42 if base==G else 0x300054e2
                    cpu.emu_start(base+locations['bounds'][int(base==C)],stop,count=2000)
                    assert cpu.reg_read(IP)==stop
                    assert (word(M+8)&512)==held<<9
                    rows.append([old,want,ban,held,word(M+8)&0xc000,word(P+0x74),word(P+0x78)])
    return rows
a=run(G)
assert a==run(C)
print(len(a),sum(x[5] for x in a),sorted(set(x[6] for x in a)))
(w/'ordinary.json').write_bytes((json.dumps(a,separators=(',',':'))+'\n').encode())
