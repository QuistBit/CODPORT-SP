from pathlib import Path
import sys,copy,json,struct
if not __debug__:raise RuntimeError('assertions required')
sys.path[:0]=[str(Path(__file__).parent),sys.argv[1]]
import trace41 as t
import join
control=json.loads(Path(sys.argv[2]).read_bytes())
rows=join.block(Path(sys.argv[3]).read_bytes().splitlines(True),b'[A28C]')[1]
result=t.trace(control,rows)
assert result['tracked_insertions']==42 and result['clock']['concurrent_owner_frames']=={7:6}
assert result['clock']['conditional_cautions']==[[1,'A30_edge'],[4,'at_next_snapshot']]
assert result['proof']['unique_first_reads']==14 and result['proof']['tracked_build_bounds']==[14,14]
for slot in t.slots:
    assert result['windows'][0][slot]['tracked_build_bounds']==[2,2]
    assert result['owners'][slot]['adjacent_boundaries']['next_becomes_current']==1
n=0
def refuse(fn,*args):
    global n
    try:fn(*args)
    except AssertionError:n+=1;return
    raise AssertionError('false acceptance')
for i,row in enumerate(rows):
    refuse(t.trace,control,rows[:i]+rows[i+1:])
    refuse(t.trace,control,rows[:i]+[row]+rows[i:])
    modified=copy.deepcopy(rows)
    modified[i][22]+=1
    refuse(t.trace,control,modified)
for field,value in ((25,0x3e000000),(26,0x3f000000),(30,1)):
    changed=copy.deepcopy(rows)
    for i in [0,1]:changed[i][field]=value
    if field==30:
        for i in [0,1]:changed[i][26]=changed[i][25]
    refuse(t.trace,control,changed)
for field,value in ((0,9),(1,9),(5,1),(6,3),(12,5),(31,2)):
    d=copy.deepcopy(control)
    d['measurements']['cgame']['windows'][0]['owners']['141'][field]=value
    refuse(t.trace,d,rows)
for field,value in ((11,5),(14,5)):
    d=copy.deepcopy(control)
    d['measurements']['cgame']['windows'][0]['raw'][field]=value
    refuse(t.trace,d,rows)
for subset in ([rows[0]],[rows[1]],rows[:2]):
    assert len(t.groups(subset))==1 and t.groups(subset)[0]['blend']
extra=copy.deepcopy(rows[2])
extra[23]=extra[24]=6;extra[29]=1;extra[33]=0
refuse(t.groups,[rows[2],extra])
v=control['measurements']['cgame']['windows'][0]['owners']['141']
assert t.account(v,5,4)['tracked_build_bounds']==[1,2]
assert t.account(v,3,1)['tracked_build_bounds']==[0,2]
for k in (18,14):
    u=list(v);u[k]=1
    assert 'tracked_build_bounds' not in t.account(u,6,4)
for delta in (1,2,3,17,50,100,150,999,2**22):
    for step in {1,delta,max(1,delta//2)}:
        f=struct.unpack('<I',struct.pack('<f',step/delta))[0]
        assert t.inverse(900,900+delta,f)==900+step
assert t.inverse(10,110,0x3f000001) is None
assert t.inverse(10,10+2**22+1,0x3f000000) is None
d=copy.deepcopy(control)
d['measurements']['cgame']['windows'][0]['owners']['141'][18]=1
assert not t.trace(d,rows)['proof']['closed_normal_path']
d=copy.deepcopy(control)
d['measurements']['cgame']['windows'][0]['owners']['141'][1:3]=[9,1]
d['measurements']['cgame']['windows'][0]['owners']['141'][5:7]=[1,1]
refuse(t.trace,d,rows)
print(json.dumps(dict(synthetic=True,refusals=n,submits=result['tracked_insertions'],clock=result['clock'])))
