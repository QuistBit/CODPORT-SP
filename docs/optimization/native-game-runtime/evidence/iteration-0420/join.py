"""Correlate within one run. Do not mix the E0338 leaf timeline into these rows."""
from pathlib import Path
import hashlib,json,re
w=Path('build/native-game-runtime/iteration-0420')
p=Path('build/native-campaign-runtime/e0330-e0422-wire')
def pin(f):return hashlib.sha256(f.read_bytes()).hexdigest()
r=json.loads((p/'report.json').read_bytes())
assert r['status']=='executed' and r['experiment']=='E0422' and r['source_head']=='1d8e58adb78cd27b8edf85cbbd999204fc12297e'
assert r['owned_child_reaped'] and r['original_assets_unchanged'] and r['runtime_unchanged']
assert r['termination_reason']=='owned supervisor request'
modules={Path(d['path']).name:d['sha256'] for d in r['loaded_modules']['modules']}
assert modules['qagamex86.dll']==json.loads((w/'INPUTS.json').read_bytes())['new']['dll']
log=(p/'profile/main/console.log').read_text(errors='replace')
assert '[E0337 UI] stock pregame click start=1 pause=0 catcher=0' in log
assert 'Final snapshot objective states: [3, 3, 3, 4]' in (w/'gate.log').read_text()
actors={}
rows=[s.split() for s in (p/'stderr.log').read_text(errors='replace').splitlines() if s.startswith('[E0422] ')]
def one(rr):
    assert len(rr)==1,rr[:3]
    return rr[0]
moves=[s for s in rows if s[1]=='move' and s[7]=='1087']
assert len(moves)==7
for move in moves:
    _,_,t,slot,gen,epoch,task,_,passed,*xyz=move
    assert passed=='1' and slot not in actors
    own=[a for a in rows if a[3:6]==[slot,gen,epoch]]
    main=[a for a in own if a[6]==task]
    def offset(a):return int(a[2])-int(t)
    def line(n):return [a for a in main if a[1]=='row' and int(a[10])==n]
    flow=[one(line(n)) for n in (1087,1088,1089,1091)]
    assert len({a[7] for a in flow})==1 and all(a[9].lower()=='crouchruntoprone' for a in flow)
    assert list(map(offset,flow))==[0,0,1450,1450]
    cmds=[a for a in main if a[1]=='anim' and a[7]=='1186']
    assert [a[9] for a in cmds]==['229','273','268','276']
    assert all(a[8]=='12' and a[10]=='5' and a[11]=='transAnimDone2' for a in cmds)
    assert list(map(offset,cmds[:3]))==[0,1450,2250]
    frames=line(1186)
    assert [a[2] for a in frames]==[a[2] for a in cmds] and all(x[9].lower()=='playtransitionanimation' for x in frames)
    assert len(frames)==4 and len({a[7] for a in frames})==4
    waits=[a for a in main if a[1] in ('wait','wake')][:8]
    assert [a[1] for a in waits]==['wait','wake']*4
    assert list(map(offset,waits))==[0,750,750,1450,1450,1900,1900,2250]
    assert len({x[7] for x in waits})==2
    for i in range(2):
        group=waits[4*i:4*i+4]
        assert len({x[7] for x in group})==1 and all(x[8]=='7' for x in group)
        assert frames[i][7]==line(1193)[i][7]==line(1197)[i][7]
        assert all(x[-1]=='1' and int(x[-2])*50==int(x[2]) for x in group+[frames[i]])
    order=[flow[0],move,flow[1],frames[0],cmds[0],line(1193)[0],*waits[:4],line(1197)[0],
           flow[2],flow[3],frames[1],cmds[1],line(1193)[1],*waits[4:],line(1197)[1],cmds[2]]
    indices=[next(j for j,s in enumerate(main) if s is x) for x in order]
    assert all(a<b for a,b in zip(indices,indices[1:]))
    updates=[a for a in own if a[1]=='anim' and a[8:11]==['9','282','284']]
    assert [u[7] for u in updates]==['1062','1233','982','895']
    assert [u[6]==task for u in updates]==[True,False,True,True]
    assert list(map(offset,updates[:3]))==[0,700,2350]
    timer=updates[1][6]
    assert [int(a[10]) for a in own if a[1]=='row' and a[6]==timer and a[10] in ('1226','1233')]==[1226,1233]
    commits=re.findall(r'POSTURE_COMMIT\] owner='+slot+'/'+gen+r' host=(\d+) before=(\d+) after=(\d+) first=282 second=284 rev_before=(\d+) rev_after=(\d+) probe=0 prone_tick=(\d+)',log)
    assert len(commits)==4
    for j,c in enumerate(commits):
        host,before,after,rev,new,pt=map(int,c)
        assert host-int(updates[j][2])==950 and before==after and rev+1==new
        assert host-before==[50,0,0,50][j] and host-pt==[0,50,50,0][j]
    actors[slot]=dict(generation=int(gen),epoch=int(epoch),task=int(task),start_vm_ms=int(t),caller=int(flow[0][7]),
        movement_xyz_bits=xyz,transition_frames=[int(x[7]) for x in frames],half_timer_task=int(timer),
        wait_frames=[int(waits[x][7]) for x in [0,4]],clip_offsets_ms=list(map(offset,cmds)),posture_offsets_ms=list(map(offset,updates)))
assert len(re.findall(r'E0333 POSTURE_COMMIT',log))==28
assert sum(s[1]=='anim' and s[9] in ('229','273') for s in rows)==14
for leaf,name in [(229,'crouchrun2prone_straight'),(273,'crouch2prone_gunsupport'),(268,'prone_aim2crawl'),(276,'prone2crouchrun_straight')]:
    assert f'ordinal={leaf} name={name} ' in log
assert set(actors)=={'141','220','221','222','223','224','225'}
assert len({a['task'] for a in actors.values()})==7
result=dict(trial=p.name,source=r['source_head'],assets_unchanged=True,stop=r['termination_reason'],reaped=True,
    proof={s:pin(p/s)for s in ('stderr.log','profile/main/console.log','report.json')},loaded=modules,
    helpers={n:pin(w.parent/"iteration-0335"/n) for n in ("walk_to_gate.py","send_route_step.py","range_driver.py","run_weapon_observer.py")},driver_log=pin(w/'gate.log'),
    assertions_per_actor=dict(move=True,caller_lines=[1087,1088,1089,1091],clips=[229,273,268,276],
    wait_wake_ms_since_first=[[0,750],[750,1450],[1450,1900],[1900,2250]],
    posture_lines=[1062,1233,982,895],host_minus_vm_ms=950,tree_lag_ms=[50,0,0,50],prone_tick_lag_ms=[0,50,50,0]),
    actors=actors)
(w/'LIVE.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('PASS',len(actors),'actors')
