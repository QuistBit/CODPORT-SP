from pathlib import Path
import hashlib,json,os,subprocess as sp,sys
w=Path('build/native-game-runtime/iteration-0643')
d=Path('docs/optimization/native-game-runtime/evidence')
e=Path(__file__).parent
before=d/'iteration-0642'
log=Path('build/native-campaign-runtime/e0644-retained-goal/profile/main/console.log')
def h(b):return hashlib.sha256(b).hexdigest()
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def checked(name):
    t=lf(before/name)
    mark=json.loads((before/'MANIFEST.json').read_bytes())['files'][name]
    assert mark==dict(bytes=len(t),sha256=h(t))
    return t
for key in ('motion-m07/observe.py','motion-m07/pins.json'):checked(key)
assert not (e/'motion-m07').exists()
entry=json.loads(checked('ENTRY.json'))
assert h(log.read_bytes())==entry['private_hashes']['console.log']['sha256']
links={'motion-m08/check.py':'987f84c22a087d36254990eefe3b3c9e26bdd6b780a4c7f29f74c39356e29807',
'x08/check.py':'493ffd3468300f93bc6283de56a9ed4b1df0cdab7c859de8bfa2ef3a7306873f',
'x08/inputs.json':'538f845efa94edfc599a8b3d7d9c7d2c45653cbc710cd7a868997b88651e5bab',
'x08/test_check.py':'c5208de8fbff47814960dc685abd26591c1c896cca50bd6134b11be22e616fee'}
assert all(h(lf(e/k))==v for k,v in links.items())
env=dict(os.environ,PYTHONPATH=str((before/'motion-m07').resolve()))
def run(*a,unit=False):
    p=sp.run([sys.executable,'-B',*a],env=env,capture_output=True,timeout=60)
    if p.returncode:print(p.stderr.decode('utf-8','replace'),flush=True)
    assert p.returncode==0
    if unit:
        assert b'OK' in p.stderr and b'Ran ' in p.stderr
        print(p.stderr.decode().strip())
    else:assert not p.stderr
    return p.stdout.decode('utf-8').strip()
motion=json.loads(run(e/'motion-m08/check.py',log))
assert motion['evidence']['samples']==5 and motion['edges']==3 and motion['rejected']==6
x=run(e/'x08/check.py',w.parent/'iteration-0641/candidate-src',log)
assert '19 inputs' in x and '64 scripted replacements' in x
run(e/'x08/test_check.py',unit=True)
print(x, motion['final'])
proof=dict(inputs=links,motion=motion,baseline=x,prior=h(checked('ENTRY.json')),
 motion_head='893526dabcd1368bc27ea4eeb0b001637a82fffa',animation_head='c55dd9ff86319fb492041fcbe1150b0c2ee9ca45')
buf=(json.dumps(proof,indent=2,sort_keys=True)+'\n').encode()
p=w/'REVIEW.json'
if not p.exists() and w.resolve()==e.resolve():p.write_bytes(buf)
assert p.read_bytes()==buf==lf(e/'REVIEW.json')
