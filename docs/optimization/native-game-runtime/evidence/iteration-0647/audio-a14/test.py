"""In-memory counterfactuals after digest checks. No raw bytes or records are written."""
from trace import G,C,D,Path,sys,check,evidence

rows=evidence(Path(sys.argv[1]))
reference=check(rows)
assert reference['revisit_cookies']==[1,5,37,45,51,59,89,96]
assert reference['before_start']==88 and reference['repins']==95
print('observed',reference)


def reject(name,changed):
    try:
        check(changed)
    except AssertionError:
        print('refused',name)
        return
    raise RuntimeError(name)


for channel in (G,C,D):
    indices=[i for i,r in enumerate(rows) if r['channel']==channel]
    for i in [indices[0],indices[len(indices)//2],indices[-1]]:
        reject(channel+' omitted '+str(rows[i]['n']),rows[:i]+rows[i+1:])
    reject(channel+' duplicate',rows[:i]+[rows[i]]+rows[i:])
    reject(channel+' lost',rows[:i]+[dict(rows[i],lost=1)]+rows[i+1:])

for name,channel,n,patch in [
        ('pending replaced',C,5,dict(c=1)),('owner generation',C,11,dict(g=2)),
        ('alias change',C,12,dict(c=29)),('frame gap',C,60,dict(f=155)),
        ('sequence reset',C,90,dict(s=6)),('retirement ACK',C,120,dict(c=0)),
        ('server resend',G,6,dict(c=1)),('server prior',G,9,dict(y=1)),
        ('server refused',G,17,dict(y=0)),('first replacement',D,3,dict(cookie=2)),
        ('occupied slot',D,9,dict(old=1)),('lane swap',D,18,dict(slot=1)),
        ('stale resource',D,23,dict(ok=0)),('rollback',D,23,dict(dev=0)),
        ('wrong boundary',D,87,dict(paint0=1234)),('partial batch',D,6,dict(total=3)),
        ('orphan PIN',D,101,dict(tag='REJECT')),('clear',D,388,dict(tag='CLEAR')),
        ('terminal drop',D,388,dict(ok=0))]:
    i=next(i for i,r in enumerate(rows) if r['channel']==channel and r['n']==n)
    assert any(rows[i][k]!=v for k,v in patch.items()),name
    reject(name,rows[:i]+[dict(rows[i],**patch)]+rows[i+1:])

for tag in ('A01 STOP','E0606 SAMPLE','E0607 STOP','E0607 RETIRE'):
    reject('missing '+tag,[r for r in rows if r['tag']!=tag])
i=next(i for i,r in enumerate(rows) if r['channel']==D and r['n']==9)
changed=rows.copy()
for j in (i,i+1):
    changed[j]=dict(rows[j],cookie=1,pin=1)
reject('coherent pair reusing dropped cookie',changed)
# Move REFRESH ahead of its PIN and keep strictly increasing line numbers.
changed=rows[:i]+[rows[i+2],rows[i],rows[i+1]]+rows[i+3:]
reject('reversed refresh association',[dict(row,line=j) for j,row in enumerate(changed,1)])
print('40 negative checks passed')
