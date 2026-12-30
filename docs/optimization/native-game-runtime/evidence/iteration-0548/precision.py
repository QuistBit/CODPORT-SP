from pathlib import Path
w=Path('build/native-game-runtime/iteration-0548')
source=(w/'original.py').read_text(encoding='utf-8-sig')
assert source.count('def adjacent(')==1
exec(source.split('def adjacent(')[0])
from unicorn.x86_const import UC_X86_REG_FPCW as CW
assert get(0x520164)+0x520168==0x528fe1
assert (get(0x52b3e9)+0x52b3ed)&0xffffffff==0x528fe1
precision={}
for word in (0x7f,0x27f,0x37f):
    m.reg_write(CW,word)
    go(0x528fe1)
    precision[hex(word)]=hex(reg(CW))
    assert (reg(CW)&~0x40)==0x23f
engine_cw=reg(CW)

def cases():
    with (w/'contacts.bin').open('rb') as f:
        while t:=f.read(28):
            j,m,p,n,*o=struct.unpack('<4I3f',t)
            yield j,m,p,o,list(struct.iter_unpack('<3fii',f.read(n*20)))

def hit(q,lo,planes,narrow):
    if any(v<lo[k]or v>lo[3+k] for k,v in enumerate(q)):return 0
    f=f32 if narrow else float
    for x,y,z,distance in planes:
        dot=f(f(f(x*q[0])+f(y*q[1]))+f(z*q[2]))
        if f(dot-distance)>0:return 0
    return 1
doc=json.loads((w/'ORIGINAL.json').read_bytes())
assert sha((w/'contacts.bin').read_bytes())==doc['records']['sha256']
assets={(r[0],r[2]):r for r in take(sys.argv[3])}
total=Counter()
for j,idx,n,o,rows in cases():
    meta,brushes=assets[j,idx][3:5]
    assert len(brushes)==1
    _,lo,planes=brushes[0]
    assert len(planes)==n
    total['models']+=1
    if n:
        assert setup(idx,meta,brushes[0])==o and reg(CW)==0x27f
        total['inclined']+=1
    for x,y,z,expected,kind in rows:
        q=(x,y,z)
        total['points']+=1
        wide=hit(q,lo,planes,False)
        narrow=hit(q,lo,planes,True)
        assert expected==wide
        if n:
            total['inclined_points']+=1
            m.reg_write(CW,0x7f)
            result24=touch(q)
            assert reg(CW)==0x7f
            total['cw24_vs_narrow']+=int(result24!=narrow)
            total['cw24_vs_default']+=int(result24!=wide)
            m.reg_write(CW,engine_cw)
            assert touch(q)==wide and reg(CW)==engine_cw
        if expected!=narrow:
            assert n
            total['only_narrow' if narrow else 'only_wide']+=1
print(total)
assert total["cw24_vs_narrow"]==0 and total["cw24_vs_default"]==134
assert total['only_narrow']==116 and total['only_wide']==18
raw=(json.dumps(dict(cases=doc['records'],counts=total,precision=precision,
    scope='Controlled x87 environments in the original ENGINE routine. Comparison to explicitly rounded products and sums for each sampled plane. No claim about the process control word across frames.'),
    indent=2,sort_keys=True)+'\n').encode()
(w/'PRECISION.json').write_bytes(raw)
print(sha(raw))
