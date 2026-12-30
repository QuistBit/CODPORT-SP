"""Cross-check early VM costs, direct server relative phases and zero-weight windows."""
import json,sys,runpy,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
w=Path('build/native-game-runtime/iteration-0658')
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
helper=here/'audio-a51/cost.py'
assert sha(helper.read_bytes().replace(b'\r\n',b'\n'))=='2ef3e7809e0f15aab65b45a080e3ff477513a2ac044a6ccec94ed01bbc9dc7ba'
v=runpy.run_path(str(helper))
presentation=read(w/'PRESENTATION.json')
native=read(w/'NATIVE.json')
account=read(w/'ACCOUNTING.json')
def relative(h):
    rows={}
    for name in ('229','273','276'):
        a=[(x['tick'],x['active'][name]) for x in h if name in x['active']]
        rows[name]=[[t-a[0][0],x['phase_bits'],x['weight_bits']] for t,x in a]
    return rows
pairs=[]
results={}
for i,side in enumerate(('baseline','candidate')):
    p=w/side
    f=read(p/'full46.json')
    entry=read(p/'ENTRY.json')
    link=read(p/'fulllink.json')
    x=read(p/'COST.json')
    n=native['reports'][i]
    console=Path('build/native-campaign-runtime')/('e0660-training-'+side)/'profile/main/console.log'
    report=v['report'](p,i,console)
    assert report['interval']==entry['private_hashes']['console.log']['sha256']==n['interval']==x['interval']
    assert report['logical_bytes']==account['runs'][i]['bytes']
    refs=n['session']
    assert report['all_early']==dict(generations=refs['vm']['generations'],**refs['vm']['early'])
    assert report['initially_empty']==dict(generations=refs['initially_empty']['generations'],**refs['initially_empty']['early'])
    assert report['initially_empty']['no_source']==0
    early=report['all_early']
    report['phase_partition']={
      'scan':early['scan_ticks'],
      'dispatch_excluding_source':early['dispatch_ticks']-early['source_ticks'],
      'source_including_nested':early['source_ticks'],
      'other':early['phase_ticks']-early['dispatch_ticks']-early['scan_ticks']}
    assert min(report['phase_partition'].values())>=0 and sum(report['phase_partition'].values())==early['phase_ticks']
    owner_rows={}
    for tag in presentation[side]['owners']:
        sk=str(tag['slot'])
        owner_rows[sk]=relative(link['owners'][sk]['projection_history'])
        for key,z in owner_rows[sk].items():
            assert tag['normalized'][key]['relative_phase_weight']==sha(json.dumps(z,sort_keys=True,separators=(',',':')).encode())
    pairs.append(owner_rows)
    points=[]
    for col in report['by_game_bin']:
        idx=col[0]
        if str(idx) not in x['bins']:continue
        row=x['bins'][str(idx)]
        roll=[g for g in f['A43']['rows'] if g['tick']//2000==idx]
        assert [z['tick'] for z in roll]==list(range(idx*2000,idx*2000+2000,50))
        counts=v['summarize'](roll)
        assert col[1]==counts['source_ticks'] and col[2]==counts['source_calls']
        assert row['game']['work']['clone_bytes']==col[4]
        assert row['stages']['native_other'][3]>=counts['phase_ticks']>=col[1]
        points.append([idx,counts['phase_ticks'],col[1],col[2],col[3],row['game']['work']['resume_step'],row['stages']['bucket_vm'][3],row['game']['cpu_ms']])
    report['measured_windows']=points
    assert len(points)==len(x['bins'])
    results[side]=report
    print(side,report['phase_partition'],report['selected_current']['rows'],report['zero_weights']['source_ticks'])
assert pairs[0]==pairs[1] and len(pairs[0])==7
result=dict(runs=results,identical_relative_series=21,
   fields=['bin','early_ticks','source_ticks','source_calls','weight_calls','resumes','bucket_vm_ticks','game_cpu_ms'],
   complete_pair=account['comparison']['accepted'],scope='QPC at 10 MHz. Source includes synchronous work. Separate runs and windows, no timing gain attributed.')
dst=w/'EARLY.json'
b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
if __name__=='__main__'and not dst.exists():
    with dst.open('xb') as f:f.write(b)
assert dst.read_bytes()==b and (here/dst.name).read_bytes().replace(b'\r\n',b'\n')==b
