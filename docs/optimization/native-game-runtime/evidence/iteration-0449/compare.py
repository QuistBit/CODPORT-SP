from pathlib import Path
import struct,json
w=Path('build/native-game-runtime/iteration-0449')
def f(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
rows=json.loads((w/'original.json').read_bytes())
lines=iter((w/'wire-plain.txt').read_text().splitlines())
def verify(tag,expected):
    a,*v=next(lines).split()
    assert a==tag and list(map(f,v))==expected,(a,v,expected)
nb=nt=ns=0
for j,row in enumerate(rows):
    for k,item in enumerate(row['steps']):
        for a,lo,hi,b,mask in item['calls']:
            if lo==[-6,-6,-6]:
                assert hi==[6,6,6] and mask==0x810011
                verify('B',a+b)
                nb+=1
            else:
                assert a[:2]==b[:2]==[11,22] and lo==[-15,-15,0] and hi[:2]==[15,15] and mask==0x2000011
                verify('T',[j,k,a[2],b[2],hi[2]])
                nt+=1
        verify('S',[j,k,item['flags']&3,item['position'][2],*item['before'],*item['after']])
        verify('L',item['local'])
        ns+=1
verify('T',[3,5,33,32.75,50])
assert next(lines)=='exchanges=60 restores=360' and next(lines,None)==None
assert (ns,nb,nt)==(20,16,32)
print('matched',ns,'box',nb,'capsule or fit',nt)
