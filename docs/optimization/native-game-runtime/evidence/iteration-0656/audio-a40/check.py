"""Supply only the artificial A38 fixture and local driver.exe outputs."""
from pathlib import Path
import sys,hashlib,io,json,statistics,copy
if not __debug__:raise RuntimeError('assertions required')
archive,logs,synthetic,accepted,target=map(Path,sys.argv[1:])
sys.path[:0]=[str(archive),str(Path(__file__).parent)]
from verify40 import verify
d=json.loads(accepted.read_bytes())
src=synthetic.read_bytes()
assert d['interval_sha256']==hashlib.sha256(src).hexdigest()
raw=lambda i:(logs/f'mode{i}.log').read_bytes()
assert not raw(6)
rows=raw(0).splitlines(keepends=True)
def body(lines):
    assert src.count(b'[A30G] B')==1
    return src.replace(b'[A30G] B',b''.join(lines)+b'[A30G] B')
def inspect(lines,changes=None):
    data=body(lines)
    report=copy.deepcopy(d)
    report['A38']['interval']=report['interval_sha256']=hashlib.sha256(data).hexdigest()
    report['course']['last']=data.count(b'\n')
    if changes:changes(report)
    return verify(io.BytesIO(data),report)
good,proof=inspect(rows)
assert proof['course_note']==3 and not proof['game_requests_and_span_match']
assert [r['first'] for r in good['course_note']]==[1050,1300,1550]
assert [r['tail'] for r in proof['receipts']]==[5,9,18]
assert inspect([raw(7)])[1]['course_note']==0
negative=0
def refuse(lines,change=None):
    global negative
    try:inspect(lines,change)
    except AssertionError:negative+=1;return
    raise AssertionError('false acceptance')
for i in range(1,7):refuse([raw(i)])
for i in range(len(rows)):
    refuse(rows[:i]+rows[i+1:])
    refuse(rows[:i]+[rows[i]]+rows[i:])
for prefix in (b'[OPT_FRAME]',b'[OPT_ANIM]',b'[A40]',b'[OPT_ANIM] stage=course_note '):
    refuse([r for r in rows if not r.startswith(prefix)])
refuse(rows[:proof['receipts'][0]['first_tail']-1-src.split(b'[A30G] B')[0].count(b'\n')])
refuse([l for l in rows if not (b'[OPT_ANIM]' in l and b' first=1250 ' in l)])
def extra(x):x['measurements']['game']['windows'][0]['owners']['141'][11]=4
refuse(rows,extra)
swapped=list(rows)
indices=[i for i,l in enumerate(rows) if b'[OPT_ANIM]' in l]
swapped[indices[0]],swapped[indices[1]]=swapped[indices[1]],swapped[indices[0]]
refuse(swapped)
perf=[list(map(int,l.split())) for l in raw(9).splitlines()]
hz,size,it=perf.pop(0)
assert len(perf)==12 and hz>0 and size==20
ns=lambda v:round(v*1e9/hz/it,2)
delta=[y-x for x,y in perf]
result=dict(synthetic=True,negative=negative,receipt=proof,bytes=len(raw(0)),
    receipt_bytes=sum(len(r) for r in rows if r.startswith(b'[A40]')),ledger_bytes=3*size,
    trials=len(perf),pairs=it,baseline_ns=ns(statistics.median(x for x,y in perf)),
    instrumented_ns=ns(statistics.median(y for x,y in perf)),paired_ns=list(map(ns,[min(delta),statistics.median(delta),max(delta)])))
target.open('xb').write(body(rows))
print(json.dumps(result))
