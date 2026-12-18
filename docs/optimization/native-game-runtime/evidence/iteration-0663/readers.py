"""Run retained readers against one complete unfiltered interval. Resume only from matching receipts."""
from pathlib import Path
import hashlib,sys,json,subprocess
if not __debug__:raise RuntimeError('assertions required')
work=Path('build/native-game-runtime/iteration-0663')
which=sys.argv[1]
assert which =='cadence'
w=work
base=work.parent/'iteration-0656'
prior=work.parent/'iteration-0655'
console=Path('build/native-campaign-runtime')/('e0665-training-'+which)/'profile/main/console.log'
def seal(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(p):return json.loads(p.read_bytes())
procs={'38':base/'training38.pyz','link':base/'link38.pyz','35':prior/'course35.pyz','46':work.parent/'iteration-0658/profile46-v2.pyz'}
status=[]
for label,tool in procs.items():
    record=w/('read'+label+'.json')
    dst=w/('full'+label+'.json')
    if not record.exists():
        r=subprocess.run([sys.executable,'-I','-B',work/'parse.py',label,which])
        if r.returncode:
            status.append([label,r.returncode])
            continue
    rec=read(record)
    files=[tool,console]
    if label in ('35','link'):files.append(w/'full38.json')
    assert rec['inputs']=={p.name:seal(p) for p in files}
    assert rec['output']==seal(dst) and rec['exit_code']==0
    print(which,label,rec['output'],flush=True)
assert not status,status
