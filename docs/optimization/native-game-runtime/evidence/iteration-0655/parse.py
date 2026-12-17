"""Preserve an unmodified reader result and its exact exit code, even when a check fails."""
from pathlib import Path
import sys,hashlib,subprocess,json,os
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0655')
case=sys.argv[1]
assert case in ('32','34','35')
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
assert json.loads((r/'report.json').read_bytes())['owned_child_reaped']
tool=w/(('training'if case!='35'else 'course')+case+'.pyz')
expected={'32':'2468592326d8095407d58b62bb0c612675c1e67163807d22b756ccd6f8bb4fea',
          '34':'98195cafa453e947426141c51adb96c538eae4d72564046a198a5bc69568d4f0',
          '35':'501a27c98148adaca3df191999e72f9b344598d90be9c6df2c4aaabc41f08ac0'}
assert pin(tool)['sha256']==expected[case]
src=w/'full34.json' if case=='35' else console
target=w/('full'+case+'.json')
if case=='35':
    parent=json.loads(src.read_bytes())
    assert parent['accepted'] and parent['A32_accepted'] and not parent['failures']
inputs={p.name:pin(p)for p in (src,tool,console)}
with target.open('xb',buffering=0) as sink:
    run=subprocess.run([sys.executable,'-I','-B',tool,src],stdout=sink)
    os.fsync(sink.fileno())
result=dict(exit_code=run.returncode,inputs=inputs,output=pin(target))
with (w/('read'+case+'.json')).open('xb') as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
assert inputs=={p.name:pin(p)for p in (src,tool,console)}
print('reader',case,result,flush=True)
if target.stat().st_size:
    data=json.loads(target.read_bytes())
    if case!='35':
        print('accepted',data['accepted'],'issues',data['failures'],'blocks',data['blocks'])
        print('route',data['course']['last24'],data['course']['sampled_tail'])
        assert data['interval_sha256']==inputs[console.name]['sha256']
        assert not run.returncode and data['accepted'] and data['course']['sampled_tail']
    else:
        print('bins',{k:v.get('eligible_bins')for k,v in data['spans'].items()})
        assert data['input_sha256']==inputs[src.name]['sha256'] and data['interval']==inputs[console.name]['sha256']
assert run.returncode==0 and target.stat().st_size
