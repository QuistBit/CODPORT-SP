"""Replay the retained audit without executing the component."""
import json, re, sys, hashlib
from pathlib import Path
if not __debug__:
    raise RuntimeError('Assertions required')
sha=lambda b:hashlib.sha256(b).hexdigest()
load=lambda p:json.loads(p.read_bytes())
def verify(output):
    assert sha(output)=='0e53199d310bfa1bc9e06799219f48836cb4211460df5b0d18b15fd0d0feba59'
    lines=output.decode('ascii').splitlines()
    events=[s for s in lines if s.startswith('leaf=')]
    assert events==[f'leaf={n} frequency=0 intervals=0 sync=0 set={a},{b} resets=0,0,0,0'
                    for a,b in [(1,1),(2,2),(2,3),(2,4)] for n in (282,284)]
    rows=[s for s in lines if ' time=' in s]
    assert [s.split()[0] for s in rows]==['initial','early','begin','step','frame1','early','begin','step','refused','frame2']
    assert [int(s.split(' rev=')[1].split()[0]) for s in rows]==[2,3,4,5,5,6,7,8,8,9]
    assert [float(s.split(' 166=')[1]) for s in rows]==[.25]*3+[.075000003]*4+[.150000006]*3
    assert lines[-2:]==['A61 PASS','child_exit 0']

def retained(root):
    logs=root/'logs'
    for tag in ['p2','p3']:
        folder=(root/tag).resolve()
        source=load(logs/f'prep{tag}.log')
        for n,h in source.items():
            assert sha((folder/n).read_bytes())==h,n
        for op in ('prep','cl','run'):
            rec=load(logs/f'{op}{tag}.json')
            assert rec.get('actual',rec.get('rc'))==0
            assert sha((logs/f'{op}{tag}.log').read_bytes())==rec['log']['sha256']
        deps=folder/'deps.json'
        assert sha(deps.read_bytes())==next(i['sha256'] for i in load(logs/f'cl{tag}.json')['outputs']
                                              if i['path'].endswith('deps.json'))
        files=[Path(n) for n in load(deps)['Data']['Includes']]
        local=[p.relative_to(folder).as_posix() for p in files if p.is_relative_to(folder)]
        assert len(local)==210 and len(files)==272
        assert set(local)<={n.lower() for n in source}
        assert {'src/game/gsc_host/clock61.inc','src/qcommon/cod1_xanim_clock.h',
                'src/game/gsc_host/g_cod1_face_frame_workspace45.h',
                'src/qcommon/cod1_actor_aim_weight14.h','src/qcommon/cod1_actor_generic_tree14.h'}<=set(local)
    control=(logs/'runp2.log').read_bytes()
    assert sha(control)=='3845bc4338032084b620a2126087bb166913c46b9a3dd024360bc353899be601'
    output=(logs/'runp3.log').read_bytes()
    common=[re.sub(rb' 166=\S+',b'',s) for s in output.splitlines() if not s.startswith(b'leaf=')]
    assert common==control.splitlines()
    verify(output)
if __name__=='__main__':
    p=Path(sys.argv[1])
    if p.is_file():
        verify(p.read_bytes())
    else:
        retained(p)
    print('A61 verified')
