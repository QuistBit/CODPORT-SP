"""Observe first appearances of startup messages in a private, already running log."""
from pathlib import Path
import math,sys,json,time,hashlib
w=Path('build/native-game-runtime/iteration-0651')
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
report=r/'report.json'
assert pair['trial']=='e0653-context-cycle' and r.resolve()==Path.cwd()/r
def digest(b):return hashlib.sha256(b).hexdigest()
markers={'game_loop':b'[A06 G]','cg_loop':b'[A06 CG]','dma_loop':b'[A07]','early':b'[E0649 birth]','placed':b'[E0649 assign]','strict':b'[X12]','area':b'[M15 area]','filter':b'[M15 filters]','candidates':b'[M15 result]','neighbor':b'[M13]','admission':b'[X10]','main_state':b'[X11]','history':b'[E0649 HISTORY]','route':b'[E0649 STATE]','result':b'[E0649 RESULT]','plan':b'[E0649 PLAN]','identity':b'[M07 I]','position':b'[M07 P]','node_vm':b'[M07 V]','ctrl':b'[E0649 CTRL]','return4':b'[E0649 RETURN]','refuse':b'[E0649 REFUSE]', 'cgame':b'CL_InitCGame:', 'fields':b'[Campaign] prepared 288 ordinary BSP script fields',
    'late':b'[Campaign] late owners=', 'map':b'level.script: pathfinder', 'main':b'[GSC R77] started at game time ',
    'button':b'[E0337 UI] stock pregame click ', 'scene':b'[E0595 SCENE] ', 'trigger':b'[GSC R86] entity event entity=',
    'ambient':b'[E0607 AMBIENT]', 'stop':b'[E0607 STOP]', 'retire':b'[E0607 RETIRE]',
    'sample':b'[E0606 SAMPLE]', 'failure':b'[GSC R77] frame failed:', 'shutdown':b'----- Server Shutdown -----'}
if __name__=='__main__':
    dst=w/'startup.jsonl'
    origin=time.perf_counter_ns()
    finish=origin+890*10**9
    owner=None
    last=None
    remaining=dict(markers)
    with dst.open('x',encoding='ascii') as o:
        def save(data):
            print(json.dumps(data,sort_keys=True),file=o,flush=True)
        while time.perf_counter_ns()<finish:
            time.sleep(.5)
            if owner is None:
                if not report.exists():
                    if (w/'launcher-exit.json').is_file():break
                    continue
                try:data=json.loads(report.read_bytes())
                except (PermissionError,ValueError):continue
                assert data['experiment']==pair['experiment'] and data['source_head']==pair['parent']
                assert data['diagnostic_scope']['candidate_sources']==pair['candidate']
                assert data['status']=='running' and data['owner']['pid']>0
                assert Path(data['owner']['image']).resolve()==(r/'runtime/WolfSP.exe').resolve()
                owner=data['owner']
                save(dict(pid=owner['pid'],creation=owner['creation_filetime'],trial=pair['trial']))
            first=time.perf_counter_ns()
            if not console.exists():continue
            try:b=console.read_bytes()
            except PermissionError:continue
            end=time.perf_counter_ns()
            stamp=time.time_ns()
            for k,token in list(remaining.items()):
                i=b.find(token)
                if i==-1:continue
                save(dict(event=k,offset=i,lower_ns=last,upper_ns=end,when_utc_ns=stamp,length=len(b),sha256=digest(b)))
                remaining.pop(k)
            last=first
            if 'shutdown' not in remaining:break
            try:
                if report.exists() and b'"owned_child_reaped": true' in report.read_bytes():break
            except PermissionError:pass
        save(dict(pending=sorted(remaining)))
    print('startup',list(k for k in markers if k not in remaining))
