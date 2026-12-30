from pathlib import Path
import struct,json
w=Path('build/native-game-runtime/iteration-0450')
def f(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
rows=json.loads((w/'provider.json').read_bytes())
lines=iter((w/'plain.txt').read_text().splitlines())
def verify(tag,expected):
    a,*v=next(lines).split()
    if tag in ('P','T','D'):
        assert int(v.pop())==expected[-1]
        expected=expected[:-1]
    assert a==tag and list(map(f,v))==expected,(a,v,expected)
for client in range(2):
    nb=nt=ns=0
    for j,row in enumerate(rows['stock']+[dict(steps=rows['custom'])]):
        for k,item in enumerate(row['steps']):
            for a,lo,hi,b,mask in item['calls']:
                if lo==[-6,-6,-6]:
                    assert hi==[6,6,6] and mask==0x810011
                    verify('P',a+b+[mask])
                    nb+=1
                else:
                    assert a[:2]==b[:2]==[11,22] and lo==[-15,-15,0] and hi[:2]==[15,15]
                    assert mask==(0x2030011 if j==4 else 0x2810011)
                    verify('T',[j,k,a[2],b[2],hi[2],mask])
                    nt+=1
            verify('S',[j,k,item['flags']&3,item['position'][2],*item['before'],*item['after']])
            verify('L',item['local'])
            ns+=1
    assert next(lines)==f'PASS {client} 60 60'
    assert (ns,nb,nt)==(25,20,40)
    print('client',client,'matched',ns,'support',nb,'hull',nt)
assert next(lines,None)==None
rows=json.loads((w/'linked.json').read_bytes())
lines=iter((w/'link-plain.txt').read_text().splitlines())
for client in range(2):
    for row in rows:
        for a,lo,hi,b,mask in row['calls']:
            assert lo==[-hi[0]]*3 and hi==[hi[0]]*3
            verify('P' if hi[0]==6 else 'D',a+b+[mask])
        item=row['state']
        verify('S',item['view']+[item['lean']]+item['delta']+row['local']+[item['timer'],item['flags']&3])
    assert next(lines)==f'PASS {client} 28 28'
    print('client',client,'linked',len(rows),sum(len(x['calls']) for x in rows))
assert next(lines,None)==None
