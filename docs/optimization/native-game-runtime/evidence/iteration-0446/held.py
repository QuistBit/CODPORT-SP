from pathlib import Path
w=Path('build/native-game-runtime/iteration-0446')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
exec(driver.read_text(encoding="utf-8-sig").split('for both,expected')[0])
fraction=1
def run(base,mode,old,want,ban,held):
    init(mode)
    floats(P+0x30c,-15,-15,0,15,15,72)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    height=[60,40][old]
    floats(P+0xc0,height);put(P+0xbc,height);put(P+0xc8,height)
    flags=old*2|(ban<<17)
    _,seen=step(base,1050,buttons=[0,0x8000,0x4000][want]|(held<<9),flags=flags)
    assert [x for x,v in seen][-3:]==['bounds','timer','adjacent']
    return [word(P+12)&3,word(M+8)&0xc200,word(P+0x74),word(P+0x78)]
rows=[]
for mode in (1,5):
    for old in (0,1):
        for want in (1,2):
            for ban in (0,1,2):
                inputs=[mode,old,want,ban,1]
                a=run(G,*inputs)
                assert a==run(C,*inputs)
                rows.append(inputs+a)
print(rows[:12])
(w/'held.json').write_bytes((json.dumps(dict(game=pins['game'],cgame=pins['cgame'],rows=rows),indent=2)+'\n').encode())
