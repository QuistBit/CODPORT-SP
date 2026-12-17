"""Only artificial data from A38 fixture.py, no real console input."""
from pathlib import Path
import sys,hashlib,copy,json
sys.path.insert(0,str(Path(__file__).parent))
sys.path.insert(1,sys.argv[1])
from profile39 import *
from course import characterize
if not __debug__:raise RuntimeError('assertions required')
d=json.loads(Path(sys.argv[2]).read_bytes())
original=Path(sys.argv[3]).read_bytes()
assert hashlib.sha256(original).hexdigest()==d['interval_sha256']
def make(x,split=False):
    lines=[]
    durations=dict(game=100,gsc=45,entities=10,ai=2,game_post=3,native=30,course=10,actors=5,
                   vm_current=5,vm_exclusive=5,native_other=5,course_bucket=8,bucket_vm=4)
    for s in MAIN+HOST+['course_begin','course_step','course_drain','course_bucket','course_note']:
        kind='FRAME' if s in FRAME else 'ANIM'
        per=durations.get(s,1)
        y=x+(200 if not split else 240)
        fields=dict(epoch=3,first=x,last=y,hz=10000000,ticks=5,calls=5,failed=0,paused=0,sum_ticks=5*per,
                    max_tick_ticks=per,max_call_ticks=per,actors=4,ladder_actors=0,iterations=0,max_iter=0,
                    max_nodes=0,max_leaves=0,ladder_mask=0)
        lines.append((f'[OPT_{kind}] stage={s} '+' '.join(k+'='+str(fields[k]) for k in FMT[kind].split())+'\r\n').encode())
    return lines
def parsed(lines):
    h=hashlib.sha256(b''.join(lines)).hexdigest()
    d['interval_sha256']=d['A38']['interval']=h
    d['course']['first']=1;d['course']['last']=len(lines)
    return parse(lines,d)
lines=sum([make(i) for i in range(2000,4000,250)],[])
rows=parsed(lines)
for side,series in d['measurements'].items():
    if side not in ('game','cgame'):continue
    for i in [1,2]:
        v=copy.deepcopy(series['windows'][0]);r=v['raw']
        r[:6]=[2000*i,2000*i+1950,40,40,40,3000]
        r[11]=40;r[13:15]=[19+(i-1)*40,18+40*i]
        for x in v['owners'].values():x[10]=1
        series['windows'].append(v)
for actor in d['course']['owners'].values():
    for k,v in zip(('15','16','17','21','24'),(1700,4200,5000,5400,5700)):
        actor['route'][k][1]=v
group=characterize(d)
def check(r):return summarize(d,r,group)['common']['15-16']['profile']
one=check(rows)
assert one['aligned_frame_counts'] and one['selected_note_entries']==7 and one['contained']['course_bucket']['calls']==40
assert one['contained']['course_begin']['peak_actors']==4
bad=0
def refuse(data,fn=parsed):
    global bad
    try:fn(data)
    except (AssertionError,ValueError):bad+=1;return
    raise AssertionError('false acceptance')
for key,v in [('epoch',2),('hz',7),('ticks',0),('calls',0),('paused',6),('failed',6),('last',2250),
              ('max_tick_ticks',0),('max_call_ticks',500),('sum_ticks',99)]:
    refuse([re.sub((key+'=[0-9]+').encode(),(key+'='+str(v)).encode(),lines[0])]+lines[1:])
refuse(lines[:1]+lines);refuse(lines[::-1]);refuse([lines[0].rstrip()]+lines[1:])
refuse(lines[:-1]+[lines[-1].replace(b'actors=4',b'actors=6')])
refuse(lines[:-1]+[lines[-1].replace(b'ladder_mask=0',b'ladder_mask=16')])
refuse([v for v in lines if b'stage=course_begin ' not in v])
refuse(lines[:-1],lambda v:parse(v,d))
for s in MAIN+HOST+['course_bucket']:
    sample=copy.deepcopy(rows);sample[s].pop()
    assert not check(sample)['aligned_frame_counts'];bad+=1
mixed=check(parsed(make(1810,True)+lines[len(make(2000)):]))
assert not mixed['aligned_frame_counts'] and mixed['crossing_lines']['game']==[1] and mixed['contained']['game']['calls']==35
partial=copy.deepcopy(rows);partial['course_note'].pop()
assert check(partial)['aligned_frame_counts'] and check(partial)['contained']['course_note']['calls']==35
Path(sys.argv[4]).open('xb').write(b''.join(lines)+original)
print(json.dumps(dict(synthetic=True,rejections_or_unaligned=bad,split=35,bucket_calls=40,
                      optional_note_loss_undetectable=True)))
