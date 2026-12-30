"""Sample held prone at changing eye heights, not covered by the settled matrix."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0444')
src=(w/'original.py').read_text(encoding="utf-8-sig")
exec(src.split('rows=[]')[0])
print(hex(word(0x30059db4)))
assert word(0x30059db4)==0x3c23d70a
exec(source[source.index('def step('):].replace('0x27f','0x7f'))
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
cases=json.loads((w/'held.json').read_bytes())
data=[]
for row in cases:
    a=moving(G,*row[:4])
    b=moving(C,*row[:4])
    assert a==b
    data.append(row[:4]+a)
print('differences', [sum(x!=y for x,y in zip(a,b)) for a,b in zip(zip(*data),zip(*cases))])
(w/'held24.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
