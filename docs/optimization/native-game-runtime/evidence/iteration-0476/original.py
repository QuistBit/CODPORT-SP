"""E0478. Body pool lifetime. Extend E0477 at the allocation boundary."""
import json,hashlib
from pathlib import Path
p=Path("docs/optimization/native-game-runtime/evidence/iteration-0475")
data=(p/'original.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(data).hexdigest()==json.loads((p/'MANIFEST.json').read_bytes())['files']['original.py']['sha256']
base,setup=data.decode().split("exec(src+suffix+'''\n    def setup():")
exec(base)
setup='    def setup():'+setup.split("    slot=int(label==")[0]
setup=setup.replace("        rec['before']=peers()",'').replace("        rec['claim_before']=claim()",'')
setup=setup.replace("if label=='model':","if True:")
src=src.replace("        if op==92:", """        if op==67:
            assert arg(2)==pool+712*expected_old
            calls.append('unlink')
        elif op in (105,90):
            calls.append('tree'+str(op))
            rec['drain'].append([op,arg(2),get(0x202dfcf0),get(record),get(0x202de5d0),get(0x202dd5cc)])
        elif op==92:""")
src=src.replace("            calls.append('free94')","""            assert arg(3)==0 and arg(2) in (expected_old,144)
            calls.append('free94:'+str(arg(2)))
            # Controlled engine service looks up the current tree synchronously.
            m.reg_write(AX,pool+712*arg(2))
            m.reg_write(PC,0x20044860)
            return""")
exec(src+suffix+setup+'''
    player,origins,slot,empty=profiles[label]
    cap=len(origins)
    record=0x202dfd70+32*slot
    expected_old=40+slot
    old=pool+712*expected_old
    rec=dict(label=label,cap=cap,slot=slot,empty=empty,marks=[],dist=[],lookups=[],drain=[])
    def at_conversion():
        put(0x202db268,cap)
        put(0x20295e8c,cap)
        put(pool+0xe0,*map(bits,player))
        put(0x202db230,0,0)
        put(0x202de5d0,0)
        put(0x202dd5cc,0)
        for k,pos in enumerate(origins):
            e=pool+712*(40+k)
            put(0x202dfd70+k*32,0x34343434+k,0xffffffff if k in empty else 40+k)
            if k in empty:continue
            put(e,13)
            put(e+6,40+k)
            put(e+0x98,31+k)
            put(e+0xe0,*map(bits,pos))
            m.mem_write(e+0x118,bytes([1]))
        rec.update(player=vec(pool+0xe0,3),origins=[vec(pool+712*(40+k)+0xe0,3) for k in range(cap)])
        if label=='owned':put(old+0x2c0,0x67676767)
        if label=='tail':
            put(0x202db230,pool+712*110,pool+712*110)
    def mark(pc):
        if pc==0x2004cd65:
            rec['dist'].append(get(m.reg_read(SP)+12))
            return
        if pc in (0x20046296,0x20044908):
            rec['lookups'].append(m.reg_read(AX))
        rec['marks'].append([hex(pc),*vec(record,2),get(0x202dfcf0),get(old+0x98),get(old+0x118)&255,
            get(0x202de5d0),get(0x202dd5cc)])
    for pc in (0x2004cca0,0x2004cd65,0x20046200,0x20046296,0x20046314,0x20046472,0x200464c0,
               0x2004cda3,0x2004d631,0x2004d66d,0x200448f0,0x20044908,0x2004d689,0x20046a00,0x2001fa3c):hook(pc,mark)
    stop=frame()
    assert stop==end and get(0x202dc160)==7
    rec.update(events=calls[calls.index('convert_entry'):],row=vec(record,2),tree=get(0x202dfcf0),
        free=[int(get(0x202db230)==old),int(get(0x202db234)==old),int(get(pool+712*110+0x2c4)==old)],
        inuse=get(ent+0x118)&255,deadline=get(ent+0x1a4))
    m.reg_write(AX,ent)
    rec['lookup']=run(0x20044860)
    results.append(rec)
    print(label,len(rec['dist']),rec['lookups'],rec['row'],rec['free'])
''')
z=(0,0,0)
profiles={
    'single':(z,[z],0,[]),
    'zero':(z,[z,z,z],0,[]),
    'tie':(z,[(3,4,0),(0,0,-5),(-5,0,0)],0,[]),
    'far':(z,[(3,4,0),(0,0,6),(0,2,1)],1,[]),
    'tail':((11,-2,5),[(11,0,6),(0,-2,5),(11,0,-8)],2,[]),
    'owned':(z,[(1,0,0),(0,-2,0),(0,0,0)],1,[]),
    'rounded':(z,[(4096,0,0),(4096,1,0)],0,[]),
    'next':(z,[(4096,0,0),(4096,1,1)],1,[]),
    'hole':(z,[(100,100,100),z,z,z],1,[1,3]),
    'last':(z,[(i,i*.375,-i) for i in range(64)],63,[]),
}
for label in profiles:trial(label)
out=Path('build/native-game-runtime/iteration-0476')
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results),indent=1)+'\n').encode())
