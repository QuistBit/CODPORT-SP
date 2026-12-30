"""Observe first appearances of startup messages in a private, already running log."""
from pathlib import Path
import os,math,sys,json,time,hashlib
w=Path('build/native-game-runtime/iteration-0662')
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
report=r/'report.json'
assert pair['trial']=='e0664-first-contact' and r.resolve()==Path.cwd()/r
def digest(b):return hashlib.sha256(b).hexdigest()
markers={'m67_first':b'[M67] end=0 ', 'm67_last':b'[M67] end=1 ', 'm65':b'[M65] f=', 'm66':b'[M66] f=', 'start':b'[X42] start','sample_row':b'[X42] sample','holder':b'[X48]','orientation':b'[M48]','result':b'[E0659] result','gate':b'[E0659] held','finish':b'[X42] finish','cg_loop':b'[A06 CG]','refuse':b'[E0659 refused]', 'cgame':b'CL_InitCGame:', 'fields':b'[Campaign] prepared 288 ordinary BSP script fields',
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
            os.fsync(o.fileno())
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
