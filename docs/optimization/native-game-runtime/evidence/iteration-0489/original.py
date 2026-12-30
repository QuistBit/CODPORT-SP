"""Changed comparison only. Reuse E0484's private x86 input loader and controlled ten-node definition."""
from pathlib import Path
import hashlib,json
e=Path("docs/optimization/native-game-runtime/evidence/iteration-0482")
def read(name):
    data=(e/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((e/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=read('original.py')
s=s[:s.index('    for index,slot in ((0,144)')]
s=change(s,"for line in (w/'plain.txt').read_text(encoding=\"utf-8\").splitlines():","for line in read('plain.txt').splitlines():")
s=change(s,"w=Path('build/native-game-runtime/iteration-0482')","w=Path('build/native-game-runtime/iteration-0489')")
s=change(s,'def run(count,leaf=None):','def run(count,leaf,case,disabled,initial_time,duration,pitch):')
s=change(s,"        assert arg(1)==0 and arg(2)==tree\n        refs.append(label)\n        ret(active)",'''        assert arg(2)==tree
        refs.append(('node',arg(1)))
        ret(order.index(binding[arg(1)]))''')
s=change(s,'109:7','109:7,110:7')
s=s[:s.index('        if op==109:')]+'''        if op in (109,110):
            assert args[1]==tree and args[-2:]==[0,0]
            edits.append([op,order[args[2]],*args[3:]])
'''+s[s.index('        services.append(op)'):]
s+=r'''
    slot=144
    tree=trees[0];ent=pool+712*slot
    m.mem_write(ent,b'\x0b');h(ent+6,slot);put(ent+0x108,actor);put(actor,ent)
    put(0x202db258,17050);put(0x20295d6c,0)
    # Supply a floating script getter returning the selected float32 on x87.
    def floating():
        refs.append(('float',arg(1)))
        m.mem_write(0x3000d000,struct.pack('<f',scalars[arg(1)]))
    f=0x30000900
    m.mem_write(f,b'\xd9\x05'+words(0x3000d000)+b'\xc3')
    intercept(f,floating);put(0x200e9948,f)
    intercept(0x20001b90,lambda:ground.append(1))
    refs=[];edits=[];ground=[]
    label='first';binding={0:273}
    execute(0x20037580,slot)
    assert len(edits)==1 and edits[0][:2]==[109,273]
    assert refs==[('node',0)]
    if case:
        label='nodes';binding={2:283,3:255,4:281};scalars=[-45.,45.]
        execute(0x20067140,slot)
        assert refs[1:]==[('float',0),('float',1),('node',2),('node',3),('node',4)]
        assert [get(actor+0x16c+i*4) for i in range(3)]==[order.index(n) for n in (283,255,281)]
    put(actor+0x18c,disabled,initial_time,duration&0xffffffff)
    m.mem_write(actor+0x19c,struct.pack('<ff',0.,pitch))
    label='update'
    binding={0:282,1:284};scalars={2:1.,3:.1,4:1.}
    def snap():
        rows={}
        for i,n in enumerate(order):
            index=half(tree+8+i*2)
            if index:
                row=0xa6d010+68*index
                assert not any(m.mem_read(row+12,28))
                rows[n]=flat(struct.unpack('<ffHHffff',m.mem_read(row+40,28)))
        return dict(rows=rows,angle=get(actor+0x184),start=get(actor+0x190),
                    duration=struct.unpack('<i',m.mem_read(actor+0x194,4))[0])
    before=snap()
    samples=[]
    for i in range(2 if case==8 else 1):
        refs.clear();edits.clear()
        execute(0x20067230,slot)
        assert not ground
        samples.append(dict(snap(),calls=edits[:],getters=refs[:]))
    return dict(case=case,disabled=disabled,start=initial_time,duration=duration,pitch=pitch,before=before,updates=samples)
cases=[(0,0,0,0),(0,0,0,0),(0,16950,100,-22.5),(0,16949,100,22.5),
       (0,16950,-100,0),(0,16949,-100,0),(1,16949,100,0),(0,16950,0,60),(0,16950,0,15)]
results=[run(len(order),order.index(273),i,*args) for i,args in enumerate(cases)]
for x in results:
    for y in x['updates']:
        assert y['rows'][273]==x['before']['rows'][273]
        active=x['case'] in (2,3,4,7,8)
        assert y['getters']==([('node',0),('node',1),('float',2),('float',3),('float',4)] if active else []),(x['case'],y['getters'])
        assert [v[:2] for v in y['calls']]==([[109,282],[109,284],[110,283],[110,255],[110,281]] if active else [])
        print(x['case'],y['start'],y['duration'],y['angle'],len(y['rows']),[a[2] for a in y['calls']])
(w/'REFERENCE.json').write_bytes((json.dumps(dict(game=digest(raw),fixed_engine=digest(engine),unicorn=uc.__version__,order=order,cases=results),indent=1)+'\n').encode())
'''
exec(compile(s,'E0491_original','exec'))
