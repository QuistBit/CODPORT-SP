"""Verify the frozen E0658 sequence output and emit compact aggregates only."""
from pathlib import Path
import sys,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
d=json.loads(Path(sys.argv[1]).read_bytes())
assert d['interval']=='ec034e1a61122e9484d5705d50a433be30b97460e34bc9fdfa1e2d4404b6974b'
assert d['valid_input'] and d['proof']['closed_normal_path'] and not d['clock']['conditional_cautions']
assert d['tracked_insertions']==501 and d['proof']['tracked_pose_reads']==920
assert d['proof']['tracked_build_bounds']==[486,716]
assert d['proof']['unique_first_reads']==486
assert set(map(int,d['owners']))=={141,220,221,222,223,224,225}
count=both=blend=0;summary={}
for slot,r in d['owners'].items():
    leaves=r['leaf_summary']
    assert set(leaves)=={'229','273','276'}
    assert len(r['continuous_frame_ranges'])==2 and len(r['update_ticks'])==4
    for v in leaves.values():
        assert not v['phase_decrease'] and not v['zero_weight_only'] and len(v['covered_ranges'])==1
    assert [v['ordinal'] for v in r['transition_commands']]==[229,273,276]
    t=r['transition_commands'][1]
    assert t['verdict']=='goal_only_for_phase' and t['hits']==0 and t['tick']==t['published']
    a,b=t['observed']
    assert a[2]==3 and b[2]==2 and a[1]+1==b[0] and a[3:6]==b[3:6]
    assert a[6:] == [True,True] and b[6:]==[False,True]
    assert leaves['229']['covered_ranges'][0][1]==b[0] and leaves['273']['covered_ranges'][0][0]==a[0]
    rows={x['first']:x for x in r['runs']}
    assert len(rows)==len(r['runs']) and all(x['count']==1 for x in rows.values())
    x,y=rows[a[0]],rows[b[0]]
    assert x['next_snap']==y['current_snap'] and x['pose_hash'][0]!=y['pose_hash'][0]
    assert x['next_tick']==y['current_tick']==t['published']
    count+=len(rows)
    both+=sum(v['tracked_roles']==[2,3] for v in rows.values())
    blend+=sum(v['blend'] for v in rows.values())
    summary[slot]=dict(submits=len(rows),ordinal_ranges={k:v['covered_ranges'][0] for k,v in leaves.items()},
                       overlap=[a[0],b[0]],ticks273=leaves['273']['distinct_ticks'])
assert count==501 and both==394 and blend==419
print(json.dumps(dict(interval=d['interval'],owners=summary,proof=d['proof'],clock=d['clock'],
                      tracked=count,both=both,blends=blend,other_v29=d['other_v29']),indent=2))
