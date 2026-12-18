from pathlib import Path
import sys,hashlib,copy,json,io
if not __debug__:raise RuntimeError('assertions required')
archive,logs,synthetic,accepted,target=map(Path,sys.argv[1:])
sys.path[:0]=[str(archive),str(Path(__file__).parent)]
import verify42 as q,verify40
d=json.loads(accepted.read_bytes())
src=synthetic.read_bytes()
assert hashlib.sha256(src).hexdigest()==d['interval_sha256'] and src.count(b'[A30G] B')==1
def get(i):return (logs/f'mode{i}.log').read_bytes().splitlines(True)
def compose(lines):return src.replace(b'[A30G] B',b''.join(lines)+b'[A30G] B')
def inspect(lines,alter=None):
    data=compose(lines)
    report=copy.deepcopy(d)
    report['A38']['interval']=report['interval_sha256']=hashlib.sha256(data).hexdigest()
    report['course']['last']=data.count(b'\n')
    stream=io.BytesIO(data)
    rows,proof=verify40.verify(stream,report)
    stream.seek(0)
    if alter:alter(rows['native_other'])
    return q.split(stream,report,rows,proof)
negative=0
def refuse(lines,change=None):
    global negative
    try:inspect(lines,change)
    except AssertionError:negative+=1;return
    raise AssertionError('false acceptance')
lines=get(0)
result=inspect(lines)
assert result['parent']==dict(calls=85,paused=1,failed=0,sum_ticks=452)
assert len(result['rows'])==3 and result['rows'][-1]['last']==1550
for j,s in enumerate(q.names):
    t=result['totals'][s]
    assert t['calls']==12+(j==5) and t['sum_ticks']==t['calls']*(2+j+(j>=5))
assert not get(4)
for i in [1,2,3,4,6]:refuse(get(i))
assert len(inspect(get(5))['rows'])==1536
assert inspect(get(7))['totals']['triggers']['calls']==0
assert inspect(get(8))['totals']['goals']['failed']==1
for i,line in enumerate(lines):
    if b'[A42]' not in line and b'native_other' not in line:continue
    refuse(lines[:i]+lines[i+1:])
    refuse(lines[:i]+[line]+lines[i:])
    if line.startswith(b'[A42]'):
        parts=line.split()
        for k in range(2,len(parts)):
            v=parts[:];v[k]=str(int(v[k])+1).encode()
            refuse(lines[:i]+[b' '.join(v)+b'\r\n']+lines[i+1:])
for k in q.fields:
    refuse(lines,lambda rows:rows[0].update({k:rows[0][k]+1}))
refuse([l for l in lines if not l.startswith(b'[A42]')])
refuse([l for l in lines if not (b'native_other' in l or b'[A42]' in l)])
target.open('xb').write(compose(lines))
print(json.dumps(dict(synthetic=True,parent=result['parent'],tested_cap=1536,negative=negative,
     lines=len(result['rows'])+1,max_line=max(len(l) for l in lines if l.startswith(b'[A42]')),
     bytes=sum(len(l) for l in lines if l.startswith(b'[A42]')))))
