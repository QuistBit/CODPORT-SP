"""Verify the worker histories, unchanged compiler closures, binary calls and proposed capacity change, keeping the overflow rejected locally."""
from pathlib import Path
import json,sys,hashlib,subprocess,zipfile
if not __debug__:raise RuntimeError('assertions required')
lead=Path.cwd().resolve()
w=lead/'build/native-game-runtime/iteration-0655'
root=Path(sys.argv[1]).resolve()
source=root/'docs/coordination/work'
worker=root/'build/worker'
sha='011804187ae5e7d0a61e9a4e9ad20f51b50bb034'
def git(*a):return subprocess.check_output(['git','-C',root,*a])
assert git('merge-base','--is-ancestor',sha,'HEAD')==b''
assert git('rev-parse',sha).decode().strip()==sha
assert git('branch','--show-current').decode().strip()=='optimization/sp-audio-loop'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def provide(p,b):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
import runpy
carried=["audio-a36/account.py","audio-a36/projection.py","audio-a36/pack.py","audio-a36/RESULT.json","audio-a37/prepare37.py","audio-a37/verify37.py","audio-a37/pack.py","audio-a37/RESULT.json"]
for k in carried:
    blob=git('show',sha+':docs/coordination/work/'+k).replace(b'\r\n',b'\n')
    assert blob==(source/k).read_bytes().replace(b'\r\n',b'\n'),k
    provide(w/k,blob)
case=source/'audio-a37';kit=worker/'a37/set01'
val=read(w/'audio-a37/RESULT.json')
code="""import runpy,sys,json
from pathlib import Path
d,root,kit=[Path(s).resolve() for s in sys.argv[1:]]
sys.path.insert(0,str(d))
api=runpy.run_path(str(d/'verify37.py'),run_name='verify')
expected=json.loads((d/'RESULT.json').read_bytes())
found=api['full'](Path.cwd(),root,kit)
assert found==expected
print('A37 objects, compilation and dependencies verified')
"""
test=subprocess.run([sys.executable,'-I','-B','-c',code,case,root,kit])
assert not test.returncode
folder=w/'capacity'
folder.mkdir(exist_ok=True)
module=folder/'cgamex86.dll'
provide(module,(kit/'bin/cgamex86.dll').read_bytes())
test=subprocess.run([sys.executable,'-B',w/'audio-a37/verify37.py',module],capture_output=True,check=True)
assert not test.stderr and json.loads(test.stdout)==pin(module.read_bytes())==val['dll']
if not (folder/'link36.pyz').exists():
    subprocess.run([sys.executable,'-I','-B',w/'audio-a36/pack.py',folder/'link36.pyz'],check=True)
assert pin((folder/'link36.pyz').read_bytes())==read(w/'audio-a36/RESULT.json')['reader']
patch=runpy.run_path(str(w/'audio-a37/pack.py'))['patch']
for stem,previous in [('training',w/'training34.pyz'),('link',folder/'link36.pyz')]:
    key=stem+'37.pyz'
    provide(folder/key,(kit.parent/key).read_bytes())
    assert pin((folder/key).read_bytes())==val['readers'][key]
    with zipfile.ZipFile(previous) as p,zipfile.ZipFile(folder/key) as z:
        assert p.namelist()==z.namelist()
        for name in p.namelist():
            assert z.read(name)==patch(stem if name=='__main__.py' else name,p.read(name))
for k,v in val['drivers_lf'].items():assert pin((case/k).read_bytes().replace(b'\r\n',b'\n'))==v
data=read(w/'PAIR.json')
console=lead/'build/native-campaign-runtime'/data['trial']/'profile/main/console.log'
old=read(w/'full34.json')
assert pin(console.read_bytes())['sha256']==val['rejected_interval']==old['interval_sha256']
assert old['failures']==['A28C'] and not old['accepted']
test=subprocess.run([sys.executable,'-I','-B',folder/'training37.pyz',console],capture_output=True)
assert test.returncode==2 and not test.stderr and json.loads(test.stdout)==old
abi=w.parent/'iteration-0624/pair.exe'
testabi=subprocess.run([abi,w/'game-fields/bin/qagamex86.dll',module],capture_output=True,check=True)
assert testabi.stdout==(w/'ABI_OBSERVER.txt').read_bytes() and not testabi.stderr
provide(folder/'ABI.txt',testabi.stdout)
ok=dict(commit=sha,checked=carried,drivers={k:pin((w/k).read_bytes())for k in carried},
    previous_rejected=test.returncode,interval=old['interval_sha256'],unchanged_result=pin(test.stdout),
    abi=pin(testabi.stdout),module=val['dll'],readers=val['readers'],used_in_game=False)
provide(w/'CAPACITY.json',(json.dumps(ok,sort_keys=True,indent=2)+'\n').encode())
print('rejected A28C as expected, ABI confirmed, proposed CGAME',val['dll'])
