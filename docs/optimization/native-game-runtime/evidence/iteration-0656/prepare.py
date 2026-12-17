"""Reproduce the two capture points in the existing E0657 observations, including the independent A37 capacity change."""
from pathlib import Path
import shutil,json,hashlib,runpy
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0656')
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
root=w/'candidate-src'
parent=w.parent/'iteration-0655'
base=parent/'candidate-src'
control=w.parent/'iteration-0646/candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def grab(p):return json.loads(p.read_bytes())
def put(p,b):
    if __name__!='verify' and (not p.is_file() or p.read_bytes()!=b):p.write_bytes(b)
    assert p.read_bytes()==b,p
def sub(s,a,b):
    assert s.count(a)==1,(a[:90],s.count(a))
    return s.replace(a,b)
def prior(n,f):
    p=ev/f'iteration-{n:04d}'
    b=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==grab(p/'MANIFEST.json')['files'][f],f
    return json.loads(b)
v=runpy.run_path(str(ev/'iteration-0655/prepare.py'),run_name='verify')
source=prior(655,'source.json')
assert v['meta']==source==grab(parent/'source.json')
assert source['after']['sha256']=='80daa633a2ef5313bb4592919dc593716a3cc7344a42388d857096ed8b00d12c'
before=scan(base)
assert len(before)==1999 and aggregate(before)==source['after']
patch,apply,canon,lf=(v[k]for k in ('patch','apply','canon','lf'))
transfer=grab(where/'TRANSFER.json')
for k,h in transfer['drivers'].items():assert pin(lf(where/k))==h,k
host='src/game/gsc_host/g_cod1_entity_host.c'
client='src/cgame/cg_cod1_turret_actor.inc'
inputs={host:(base/host).read_bytes(),client:v['computed']['cgame'][client]}
assert inputs[host]==v['computed']['extra'][host] and pin(inputs[host])==prior(655,'audio-a34/RESULT.json')['source'][host]
b=prior(655,'audio-a37/RESULT.json')['inputs']
c=sub(inputs[client],b'A28_MAX=1024',b'A28_MAX=32768')
assert pin(c)==b[client]
assert transfer['codec']['words']==190 and transfer['abi']==[86,61]
a=grab(where/'audio-a38/RESULT.json')
assert a['codec']==transfer['codec'] and a['dll']==transfer['module']
assert a['keys']==1024 and a['capacity']==32768
expected=grab(where/'audio-a38/SOURCE.json')
assert expected[host]==transfer['game']==a['game'] and expected[client]==a['inputs'][client]
assert sorted(k for k in b if b[k]!=a['inputs'][k])==[client] and set(a['inputs'])==set(b)
got={}
deltas={}
for k,start in inputs.items():
    text=c if k==client else start
    for anchor,extra,first in [
      (b'static void A28Flush(void){',lf(where/'audio-a38/capture.inc'),True),
      (b' if(!a28.n&&!a28.bad)return;',b'\n A38Flush();',False),
      (b'x[5]=A28Digest(2166136261u,w,190);',b'\n A38Visit(x,w);',False)]:
        text=sub(text,anchor,(extra+anchor)if first else (anchor+extra))
    assert pin(text)==expected[k]
    d=patch(start,text)
    assert apply(d,start)==text and apply(d,text,True)==start
    deltas[k]=d
    got[k]=text
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
assert (root/host).read_bytes() in (inputs[host],got[host])
put(root/host,got[host])
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert changes=={host:expected[host]} and set(before)==set(after)
revision_headers=source['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
meta=dict(before=source['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers,
    reverse=1,edits={k:len(d['edits'])for k,d in deltas.items()},client=expected[client],
    prior_capacity=1024,capacity=32768,distinct_keys=1024,additional=transfer['commits'])
put(w/'DELTA.json',canon(deltas))
put(w/'source.json',canon(meta))
print('two reversible overlays, GAME host only, capture limits',meta['edits'],meta['after'])
