from pathlib import Path
import subprocess as sp,sys,os,json,time,hashlib
if not __debug__:raise RuntimeError('assertions required')
which=sys.argv[2]
assert which in ('baseline','candidate')
folder=Path('build/native-game-runtime/iteration-0659')
w=folder/which
trial=Path('build/native-campaign-runtime')/('e0661-ordinary-'+which)
pair=json.loads((w/'PAIR.json').read_bytes())
assert trial.name==pair['trial']
def git(*a):return sp.check_output(['git',*a]).decode().strip()
assert git('status','--porcelain')=='' and git('branch','--show-current')=='optimization/native-game-runtime'
assert git('rev-parse','HEAD')==git('rev-parse','origin/optimization/native-game-runtime')==pair['parent']
assert all(not Path(str(trial)+s).exists() for s in ('','-commands','-build-manifest.json'))
session=w/'session'
session.mkdir()
assert not any((session/f).exists() for f in ('plan.txt','run.err','startup.jsonl','startup.log','owner-results.json','gate.log'))
sp.run(['pwsh','-NoProfile','-NonInteractive','-Command','if(Get-Process -Name WolfSP,CoDSP,CoDMP,CoDUOSP -ErrorAction SilentlyContinue){throw "other active 3D process"}'],check=True)
def write(name,obj):
    with (session/name).open('xb') as f:f.write((json.dumps(obj,indent=2)+'\n').encode());f.flush();os.fsync(f.fileno())
with (session/'plan.txt').open('xb',buffering=0) as plan,(session/'run.err').open('xb',buffering=0) as err,(session/'startup.log').open('xb',buffering=0) as watch:
    launcher=sp.Popen([sys.executable,'-B','-u',folder/'live.py',which,'--out',trial],stdout=plan,stderr=err,stdin=sp.DEVNULL)
    observer=sp.Popen([sys.executable,'-B','-u',folder/'timeline.py',sys.argv[1],which],stdout=watch,stderr=sp.STDOUT,stdin=sp.DEVNULL)
    write('owner-launch.json',dict(launcher=launcher.pid,observer=observer.pid,started=time.time(),trial=trial.name,parent=pair['parent']))
    print('launcher',launcher.pid,'observer',observer.pid,flush=True)
    code=launcher.wait()
    os.fsync(plan.fileno());os.fsync(err.fileno())
    write('launcher-exit.json',dict(launcher=launcher.pid,exit_code=code,ended=time.time()))
    status=observer.wait()
    os.fsync(watch.fileno())
report=trial/'report.json'
r=json.loads(report.read_bytes()) if report.exists() else {}
codes=dict(supervisor=code,timeline=status,child=r.get('process',{}).get('exit_code'),reaped=r.get('owned_child_reaped'),status=r.get('status'))
write('owner-results.json',codes)
print(codes)
assert code==0 and status==0 and codes['reaped'] and r['status']=='executed'
assert codes['child']==0 and not r['process']['terminated']
