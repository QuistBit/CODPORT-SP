from pathlib import Path
import sys,hashlib,copy,json,io
if not __debug__:raise RuntimeError('assertions required')
archive,logs,synthetic,accepted,target=map(Path,sys.argv[1:])
sys.path[:0]=[str(archive),str(Path(__file__).parent)]
import verify43 as q,verify42,verify40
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
    prior=verify42.split(stream,report,rows,proof)
    stream.seek(0)
    if alter:alter(rows,prior)
    return q.verify(stream,report,rows,prior)
negative=0
def refuse(lines,change=None):
    global negative
    try:inspect(lines,change)
    except AssertionError:negative+=1;return
    raise AssertionError('false acceptance')
lines=get(0)
result=inspect(lines)
r=result.pop('rows')
assert result['empty']['generations']==8 and result['nonempty']['generations']==4
assert not r[0]['initial'] and not r[0]['early']['dispatches'] and r[0]['late']['source_calls']==1
assert not r[1]['initial'] and r[1]['early']['source_calls']==1
assert r[2]['initial']==2 and r[2]['after_wave_one']==1 and r[2]['notified']==2 and r[2]['early']['calls']==2
assert r[3]['initial']==r[4]['initial']==1 and not r[3]['notified'] and not r[4]['notified']
assert r[5]['drains']==2 and r[5]['early']['paused']==1 and r[5]['initial']==r[5]['notified']==1
assert r[6]['late']['paused']==1 and r[6]['late']['calls']==2
assert r[7]['early']['dispatches']==1 and not r[7]['early']['source_calls']
assert not get(4)
for i in [1,2,3,4]:refuse(get(i))
overflow=inspect(get(5))
assert overflow['immediate_calls']==overflow['immediate_woken']==1 and overflow['rows'][9]['notified']==256
assert not inspect(get(6))['total']['woken']
for i,line in enumerate(lines):
    if b'[A43]' not in line:continue
    refuse(lines[:i]+lines[i+1:]);refuse(lines[:i]+[line]+lines[i:])
    if line.startswith((b'[A43] R 1 ',b'[A43] E')):
        parts=line.split()
        for k in range(2,len(parts)):
            v=parts[:];v[k]=str(int(v[k],16 if parts[1]==b'R' and k>2 else 10)+1).encode()
            refuse(lines[:i]+[b' '.join(v)+b'\r\n']+lines[i+1:])
for k in ('calls','paused','failed','sum_ticks'):
    for idx in (0,1):
        def corrupt(rows,prior):
            p=rows['vm_current'][0] if idx else prior['rows'][0]['stages']['triggers']
            p[k]=0 if k=='sum_ticks' else p[k]+1
        refuse(lines,corrupt)
refuse([l for l in lines if not l.startswith(b'[A43]')])
target.open('xb').write(compose(lines))
print(json.dumps(dict(synthetic=True,negative=negative,total=result['total'],empty=result['empty'],
    max_line=max(len(l) for l in lines if l.startswith(b'[A43]')),bytes=sum(len(l) for l in lines if l.startswith(b'[A43]')))))
