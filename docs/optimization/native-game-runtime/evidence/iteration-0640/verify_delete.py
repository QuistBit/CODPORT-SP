from pathlib import Path
import json,re,hashlib
w=Path('build/native-game-runtime/iteration-0640')
trial=json.loads((w/'PAIR.json').read_bytes())['trial']
r=Path('build/native-campaign-runtime')/trial
assert trial=='e0642-controller-grant'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
raw=(r/'profile/main/console.log').read_bytes()
lines=raw.decode('cp1252','replace').splitlines()
def pairs(s):
    bits=[part.split('=',1) for part in s.split()]
    assert all(len(p)==2 for p in bits) and len({k for k,v in bits})==len(bits)
    return {k:int(v) if re.fullmatch(r'-?\d+',v) else v for k,v in bits}
def scan(label):
    prefix='[E0641 '+label+'] '
    return [dict(line=n,**pairs(l[len(prefix):]))for n,l in enumerate(lines,1) if l.startswith(prefix)]
events=[(n,m.groups())for n,l in enumerate(lines,1)if (m:=re.fullmatch(r'\[E0641 EVENT\] t=(\d+) slot=(\d+) payload=(.*?) status=(\d+) wakes=(\d+)',l))]
start=[(n,int(t),int(slot),int(status),int(wakes))for n,(t,slot,payload,status,wakes) in events if payload=='attach gun left']
rows=scan('R204')
assert rows and len(start)==1
p,t,s,status,wakes=start[0]
assert (status,wakes)==(1,2)
ops=[]
for entry in rows:
    if entry['phase']=='request':
        ops.append([])
    assert ops
    if ops[-1]:
        assert all(ops[-1][0][key]==entry[key] for key in ('t','slot','birth'))
    ops[-1].append(entry)
target=[q for q in ops if q[0]['t']==t and q[0]['line']>p]
assert len(target)==1
op=target[0]
first=op[0]
seq=[q['phase'] for q in op]
items=[row for row in scan('ITEM') if row['line']<p and row['item']==first['slot'] and row['generation']==first['birth']]
links=[row for row in scan('LINK') if row['line']<p and row['item']==first['slot']]
later=[row for row in scan('CLOCK')+scan('CONTROL') if row['t']>t and row['line']>op[-1]['line']]
later.sort(key=lambda x:x['line'])
after=[(n,int(m[1])) for n,l in enumerate(lines,1) if n>op[-1]['line'] and (m:=re.search(r'^\[E0595 SCENE\].*\bsnap=(\d+)',l)) and int(m[1])>t]
errors=[(n,l) for n,l in enumerate(lines,1) if l.startswith(('[GSC R77] frame failed:','ERROR:','[E0641 FAIL]','[E0641 CURRENT]'))]
print('event',start,'target',first,'rows',seq,'items',len(items),'link samples',len(links))
print('later',later[:1],after[:1],'errors',errors[:2])
expected=['request','capture','death','validated','guard','guard','free','retired','result']
verified=seq==expected
if verified:
    capture=op[1]
    assert first['epoch'] and capture['parentEpoch']==first['epoch'] and capture['linked']==1
    assert [(z['stage'],z['linked']) for z in op[4:6]]==[(1,0),(2,0)]
    assert [op[6][k]for k in ('stage','live','linked')]==[2,0,0]
    assert op[8]['ok']==op[8]['item']==1
    assert items and all(z['parent']==capture['parent'] and z['named'] for z in items)
    assert links and all(z['parent']==capture['parent'] and z['status']==1 for z in links)
    assert not any(n<op[-1]['line'] for n,l in errors)
record=dict(sha256=sha(raw),event=dict(line=p,tick=t,actor=s,wakes=wakes),transactions=len(ops),
    target=op,item_samples=[z['line']for z in items],link_samples=[z['line']for z in links],
    verified=verified,first_subsequent_call=later[0] if later else None,first_subsequent_snapshot=after[0] if after else None,
    first_error_line=errors[0][0] if errors else None)
out=w/'R204.json'
buf=(json.dumps(record,indent=2,sort_keys=True)+'\n').encode()
if Path(__file__).parent.resolve()==w.resolve() and not out.exists() and __name__!='verify':out.write_bytes(buf)
assert read(out)==read(Path(__file__).parent/'R204.json')==json.loads(buf)
