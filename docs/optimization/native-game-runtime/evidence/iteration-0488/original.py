"""Run only the changed no-DObj same-tick sequence on the E0484 x86 fixture."""
from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0482')
def read(name):
    data=(ev/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((ev/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=change(read('original.py'),"w=Path('build/native-game-runtime/iteration-0482')","w=Path('build/native-game-runtime/iteration-0488')")
paths=[line for line in read('plain.txt').splitlines() if line.startswith('path ')]
assert len(paths)==10
s=change(s,"for line in (w/'plain.txt')","for line in paths+(w/'plain.txt')")
s=change(s,'                state=flat(struct.unpack(\'<ffHHffff\',m.mem_read(addr+40,28)))\n                assert state==port[step,n],(step,n,state,port[step,n])',"""                halves=[flat(struct.unpack('<ffHHffff',m.mem_read(addr+off,28))) for off in (12,40)]
                comparisons.append(dict(index=index,step=step,ordinal=n,fields=halves,match=[x==port[step,n] for x in halves]))""")
s=change(s,'def run(count,leaf=None):','comparisons=[]\ndef run(count,leaf=None):')
s=s[:s.index('        def bind():')]+"""        active=leaf
        label='first'
        execute(0x20037580,slot)
        steps.append(sample())
        match(0)
        target=half(tree+8+2*leaf)
        root=half(tree+8)
        assert root and target and root!=target
        for step,label in enumerate(('immediate','correction_A','correction_B','again'),1):
            active=order.index(targets[step])
            execute(0x20037580,slot)
            steps.append(sample())
            match(step)
            assert steps[-1]['rows']==[root,target]
        assert all(not x['dobj'] and not x['region'] for x in steps)
"""+s[s.index('        assert trees==headers() and get(0xa6d000)==pre+len(order)'):]
s=change(s,'[94,92]+[109]*6+[94,92]+[109]*4','[109]*10')
s=change(s,'controlled_widths=[run(n) for n in (4,50,2078)]','rows=comparisons')
s=change(s,'print(\'PASS\',order,result[\'comparison\'][\'allocations\'])',"""assert len(comparisons)==80
print('row matches +12/+40',*[sum(x['match'][j] for x in comparisons) for j in (0,1)])
for x in comparisons:
    if x['index']==0 and x['ordinal']==273:print(x)""")
exec(compile(s,'E0484_same_tick','exec'))
