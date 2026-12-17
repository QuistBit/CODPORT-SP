from pathlib import Path
import sys,subprocess as sp,json,hashlib
w=Path('build/native-game-runtime/iteration-0642')
def run(*a):
 r=sp.run([sys.executable,'-B',*a],capture_output=True,timeout=80)
 if r.stderr:print(r.stderr.decode('utf-8','replace'),flush=True)
 assert not r.returncode and not r.stderr
 return r.stdout
def h(b):return hashlib.sha256(b).hexdigest()
motion=w/'motion-m07';x=w/'x07'
pins=json.loads((motion/'pins.json').read_bytes())
prior=w.parent/'iteration-0638/candidate-src';last=w.parent/'iteration-0640/candidate-src';new=w.parent/'iteration-0641/candidate-src'
checked=json.loads(run(motion/'check.py',prior,last))
assert checked==json.loads((motion/'check.json').read_bytes())
print(checked['synthetic'])
oracle=run(x/'oracle.py',prior).decode().splitlines()
print(*oracle,sep='\n')
changes=json.loads((new.parent/'source.json').read_bytes())['changes']
current={k:h((new/k).read_bytes()) for k in pins['E0640']}
delta={k:v for k,v in current.items() if v!=pins['E0640'][k]}
assert delta and all(changes[k]['sha256']==v for k,v in delta.items())
print('M07 revised',list(delta))
review=dict(motion='1bed23440e8760b2aca96b150837749b31618d08',animation='11a00fc7d801561f027b72873347ed7ce258e7c7',
 checks=checked['synthetic'],output=oracle,delta=delta,current=current,files={p.relative_to(w).as_posix():h(p.read_bytes()) for d in [motion,x] for p in sorted(d.iterdir()) if p.is_file()})
buf=(json.dumps(review,indent=2,sort_keys=True)+'\n').encode()
p=w/'REVIEW.json'
if not p.exists():p.write_bytes(buf)
assert p.read_bytes()==buf
