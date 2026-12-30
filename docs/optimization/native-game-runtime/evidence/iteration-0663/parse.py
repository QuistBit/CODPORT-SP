"""Preserve an unmodified reader result and its exact exit code, even when a check fails."""
from pathlib import Path
import sys,hashlib,subprocess,json,os
if not __debug__:raise RuntimeError('assertions required')
work=Path('build/native-game-runtime/iteration-0663')
which=sys.argv[2]
assert which =='cadence'
w=work
base=work.parent/'iteration-0656'
case=sys.argv[1]
assert case in ('38','link','35','46')
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
assert json.loads((r/'report.json').read_bytes())['owned_child_reaped']
src=w/'full38.json'
table={
'38':(base/'training38.pyz',[console],'294801c8eb7d3db8b2952fa530275bcbe9c02ad3acb2b77a5fa3ff75291c1c9f'),
'link':(base/'link38.pyz',[src,console],'dd411fe04f8fc432c6324fbc534752c583a5f8274ae8221cc402b9aa76c80995'),
'35':(work.parent/'iteration-0655/course35.pyz',[src],'501a27c98148adaca3df191999e72f9b344598d90be9c6df2c4aaabc41f08ac0'),
'46':(work.parent/'iteration-0658/profile46-v2.pyz',[console],'a4cefb995b44a785e8808632b042530643287335ac47aa84173b256a61a0b4bc')}
tool,args,expected=table[case]
assert pin(tool)['sha256']==expected
target=w/('full'+case+'.json')
if case in ('35','link'):
    parent=json.loads(src.read_bytes())
    assert parent['accepted'] and parent['A32_accepted'] and not parent['failures']
pins=[*args,tool,console]
inputs={p.name:pin(p)for p in pins}
with target.open('xb',buffering=0) as sink:
    run=subprocess.run([sys.executable,'-I','-B',tool,*args],stdout=sink)
    os.fsync(sink.fileno())
result=dict(exit_code=run.returncode,inputs=inputs,output=pin(target))
with (w/('read'+case+'.json')).open('xb') as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
assert inputs=={p.name:pin(p)for p in pins}
print('reader',case,run.returncode,result['output'],flush=True)
if target.stat().st_size:
    data=json.loads(target.read_bytes())
    if run.returncode:print('issues',data.get('failures'),data.get('issue'))
    elif case=='38':
        assert data['accepted'] and data['course']['sampled_tail']
        assert data['interval_sha256']==data['A38']['interval']==inputs[console.name]['sha256']
        print('checked',sorted(data['A38']))
    elif case=='link':
        assert data['accepted'] and data['input_sha256']==pin(src)['sha256'] and data['A38']==parent['A38']
        print('link',sorted(data))
    elif case=='35':
        print('bins',{k:v.get('eligible_bins')for k,v in data['spans'].items()})
        assert data['input_sha256']==pin(src)['sha256'] and data['interval']==inputs[console.name]['sha256']
    else:
        assert data['valid_input'] and data['interval']==inputs[console.name]['sha256']
        print('aligned',len(data['aligned']),'by_bin',len(data['by_bin']),'A40',data.get('A40'))
        if case=='46':
            assert data['A40']['complete_emission'] and data['A46']['variant']==int(which=='candidate')
            assert data['A46']['interval']==data['interval']
            print("A42",sorted(data['A42']),"A43",sorted(data['A43']),"A46",data['A46']['transferred'])
assert run.returncode==0 and target.stat().st_size
