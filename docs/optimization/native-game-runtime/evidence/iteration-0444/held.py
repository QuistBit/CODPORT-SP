"""Sample held prone at changing eye heights, not covered by the settled matrix."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0444')
src=(w/'original.py').read_text(encoding="utf-8-sig")
exec(src.split('rows=[]')[0])
def moving(base,target,down,dt,depth):
    global hits,angle_calls,fraction
    hits=[];angle_calls=[];fraction=1
    init(1)
    put(M+0x114,END+128)
    floats(P+0x30c,-15,-15,0,15,15,70)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    put(P+0xbc,11);floats(P+0xc0,depth);put(P+0xc4,1050-dt if dt!=999 else 0)
    put(P+0xc8,target);put(P+0xcc,down)
    trace_hits.clear()
    out,seen=step(base,1050,buttons=0,flags=0x4001)
    assert not trace_hits and word(P+0x74)==0 and out['flags']&3==1
    return [int(vec(M+0xf4)[2]),word(P+0xbc),struct.pack('<f',vec(P+0xc0)[0]).hex(),word(P+0xc4),word(P+0xc8),word(P+0xcc)]
rows=[]
for target,down,duration in ((11,1,400),(40,0,400),(40,1,150),(60,0,200)):
    for dt in (0,1,duration//2-1,duration//2,duration//2+1,duration-1,duration,duration+1,999):
        for depth in (11,25):
            inputs=[target,down,dt,depth]
            a=moving(G,*inputs)
            b=moving(C,*inputs)
            assert a==b,(inputs,a,b)
            rows.append(inputs+a)
print(len(rows),[r[:5] for r in rows[:18]])
(w/'held.json').write_bytes((json.dumps(rows,separators=(',',':'))+'\n').encode())
