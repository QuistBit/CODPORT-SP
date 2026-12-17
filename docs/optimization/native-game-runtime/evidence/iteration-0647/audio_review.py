"""Cross-check the live diagnostic against a separate parser and destructive in-memory controls."""
import subprocess,sys,json,hashlib,runpy
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0647')
e=Path(__file__).parent
sha='faf935eac15c017b124344456c0abeec59a6a620'
names={}
for name in ('trace.py','test.py','pins.json'):
    k='audio-a14/'+name
    p=e/k
    if e.resolve()==w.resolve():
        data=subprocess.check_output(['git','show',sha+':docs/coordination/work/'+k])
        if not p.exists():
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(data)
        assert p.read_bytes()==data
    data=p.read_bytes().replace(b'\r\n',b'\n')
    names[k]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
assert names['audio-a14/trace.py']['sha256']=='51357e35e9523458669d5279ea6958c9fa055a95d9224b1448c75c35c5c9e4f8'
code=runpy.run_path(str(e/'audio-a14/trace.py'))
answer=code['check'](code['evidence'](Path('build')))
r=subprocess.run([sys.executable,'-B',e/'audio-a14/test.py','build'],capture_output=True,timeout=40)
print(r.stdout.decode(),end='')
assert not r.returncode and not r.stderr and r.stdout.splitlines()[-1]==b'40 negative checks passed'
assert r.stdout.count(b'refused ')==40
prior=json.loads((e/'ENTRY.json').read_bytes())['pathfinder']['loop_retirement']['diagnostic']
assert answer['drops']==prior['counts']['A07']['DROP']==96 and answer['repins']==prior['replacements']
assert answer['before_start']==prior['phases']['before_start'] and len(answer['revisit_cookies'])==prior['phases']['revisit']
assert answer['refreshes']==prior['counts']['A06 CG']['REFRESH']
q={'sha':sha,'inputs':names,'observed':answer,'negative':40,'exit':r.returncode}
p=e/'A14.json'
if not p.exists() and e.resolve()==w.resolve():
    with p.open('xb') as f:f.write((json.dumps(q,sort_keys=True,indent=2)+'\n').encode())
assert json.loads(p.read_bytes())==q
print(answer)
