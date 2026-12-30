from pathlib import Path
import sys,hashlib,runpy,json,zipfile
source=Path(__file__).parent
w=Path('build/native-game-runtime/iteration-0604')
def text(p):return p.read_text('utf-8-sig').strip()
def run(p):return runpy.run_path(str(p),run_name='verify')
def digest(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
for name,target in {'patches.py':'patches.py','kit.py':'kit.py','kit_check.py':'kit_check.py','replay.py':'portable/replay.py',
                    'KIT.txt':'portable/README.txt','plan.json':'portable/plan.json'}.items():
    assert text(source/name)==text(w/target),name
linked=run(w/'patches.py')
original=linked['after']
trial=linked['plan']
assert trial==read(source/'plan.json')
assert trial['normalized']==read(source/'SET.json')['normalized']
assert len(trial['selected'])==50
assert trial['basis']==read(source/'BUILD_INPUTS.json')['parent']
assert trial['added']==80 and trial['removed']==1 and trial['modified']==312
assert trial['patches']['client']['files']==29
repro=run(w/'portable/replay.py')
assert trial==repro['record']
assert len(repro['actual'])==len(original)==1999
for name,item in repro['actual'].items():assert linked['pin'](original[name])==item
bundle=run(w/'kit.py')['b']
assert digest(bundle)==dict(bytes=584379,sha256='fc08510d1b705a85688c3b29f8afa7e8a471d323bf18fcda733c20afd7711859')
with zipfile.ZipFile(bundle) as z:
    assert not z.testzip() and len(z.namelist())==9
    for name in z.namelist():
        assert name in ['README.txt','replay.py','plan.json'] or name in [k+'.patch'for k in trial['patches']]
        data=z.read(name)
        assert b'\x00' not in data and data== (w/'portable'/name).read_bytes()
        assert b'Users\\Administrator' not in data and b'Users/Administrator' not in data
print('KIT',trial['normalized']['sha256'],len(original))
