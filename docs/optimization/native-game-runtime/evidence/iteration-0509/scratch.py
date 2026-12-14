"""Follow the observed stationary scratch difference through resumed movement."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0509')
exec((w/'original.py').read_text(encoding='utf-8-sig').split('\nexec(source509)')[0])
source509=change(source509,'    phase=None','''    phase=None
    def watch(mem,kind,ptr,size,v,_):
        from unicorn import UC_MEM_READ
        first=ptr-0x200ea568
        for ix in range(first,first+size):
            if kind==UC_MEM_READ:
                if ix not in written:early.add((hex(m.reg_read(PC)),ix))
            else:written.add(ix)
    m.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,watch,begin=0x200ea568,end=0x200ea568+91)
''')
source509=change(source509,'        calls=[]','''        written=set();early=set()
        if t==50 and reset:put(0x200ea568,*([0]*23))
        if t==100:root=[0,bits(1.),bits(1.5),bits(-.25),bits(.5)]
        calls=[]''')
source509=change(source509,'        results.append(row)','''        row.update(early=sorted(early),written=len(written))
        results.append(row)''')
exec(source509)
for reset in (False,True):
    trial('resume',(0,0,0),times=(0,50,100),team=3)
summary=[]
for i in range(3):
    left,right=results[i],results[i+3]
    diff=sorted(k for k in left.keys()|right.keys() if left.get(k)!=right.get(k))
    summary.append(dict(time=left['time'],differences=diff,bytes_written=left['written'],early=left['early'],
      traces=len(left['physics']),counter=left['new_count'],life_equal=left['output']==right['output']))
    print(summary[-1])
(w/'SCRATCH.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
