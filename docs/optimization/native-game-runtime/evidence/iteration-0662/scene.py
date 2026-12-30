"""Verify a single owned direct map observation against its pinned inputs."""
from pathlib import Path
import hashlib,json,sys,re,runpy
root=Path('build/native-game-runtime').resolve()
docs=Path('docs/optimization/native-game-runtime/evidence')
source=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def prev(n,name):
    f=docs/('iteration-%04d'%n)/name
    m=read(docs/('iteration-%04d'%n)/'MANIFEST.json')
    b=lf(f)
    assert pin(b)==m.get('files',m)[name],f
    return b
def previous(n,name):return json.loads(prev(n,name))
if not __debug__:raise RuntimeError('checks required')
def put(p,d):
    b=(json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
w=root/'iteration-0662'
console=Path('build/native-campaign-runtime/e0664-first-contact/profile/main/console.log')
entry=read(w/'ENTRY.json')
assert digest(console)==entry['private_hashes']['console.log']
rows=console.read_bytes().decode('cp1252','replace').splitlines()
def matches(pat):return [(i,m) for i,l in enumerate(rows,1) if (m:=re.search(pat,l))]
def one(pat):
    answer=matches(pat)
    assert len(answer)==1,(pat,len(answer))
    return answer[0]
def scenes(first):
    items=[]
    for i,m in matches(r'^\[E0595 SCENE\] (.*)'):
        assert i>first
        data={k:(list(map(float,v.split(','))) if k in ('pos','player') else int(v))for k,v in (w.split('=',1) for w in m[1].split())}
        assert data['n']==len(items)+1 and data['flight']<=data['vehicles']
        assert not items or items[-1]['snap']<data['snap']
        items.append(dict(line=i,**data))
    return items

ss=scenes(entry['stock_buttons'][0])
assert all(z['ui']==0 and z['fog']==1 and z['state']==4 and z['org']==z['key']==1 for z in ss)
assert ss[-1]['line']<entry['failed']['line'] and ss[-1]['snap']==entry['audio']['last_snapshot']
ground=[z for z in ss if z['ground']==1022]
assert ground and ss[0]['link']==ss[0]['ignore']==1 and ss[-1]['link']==ss[-1]['ignore']==0
assert ss[0]['ground']==1023 and ss[0]['snap']>1200 and ss[0]['player']!=ground[0]['player']
assert len(ss)==87 and all(not z['flight'] for z in ss)
events=[int(m[1]) for _,m in matches(r'^\[GSC R86\] entity event entity=(\d+) generation=1 name=trigger awakened=1$')]
assert events==[283,282]
ambient=one(r'^\[E0607 AMBIENT\] time=(\d+) accepted=1 loop=1 .+alias=ambient_pathfinder_quiet$')
transitions=[z for i,z in enumerate(ss) if not i or any(z[k]!=ss[i-1][k]for k in ('ground','ignore','pm','link'))]
assert len(transitions)>=2
s=dict(first=ss[0],last=ss[-1],ground_count=len(ground),first_ground=ground[0]['snap'],last_ground=ground[-1]['snap'],
       scenes=len(ss),fog=True,org_key=True,flight_seen=False,triggers=events,ambient=int(ambient[1][1]),
       distinct_player_positions=len(set(tuple(z['player'])for z in ss)),transitions=transitions,
       gap_after_m67=[1200,ss[0]['snap']],movement_control_tested=False)
put(w/'SCENE.json',s)
print(s['scenes'],s['ground_count'],s['distinct_player_positions'],[(z['snap'],z['link'],z['ground'],z['ignore'])for z in transitions])
