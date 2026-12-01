"""Replay both measured FaceFrame routes, including the full route's incomplete Elder branch."""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import runpy
import sys


def read(directory, name):
    return json.loads((directory / name).read_bytes())


def check(directory, evidence, mode):
    tools=Path(__file__).resolve().parents[1]
    actor=runpy.run_path(str(tools/'compare_training_actors.py'))
    route=read(directory,'route-comparison.json')
    text=(directory/'observed-actor-route.log').read_text(encoding='utf8')
    course=text.split('Server: training',1)[1].split('z:        got2carbine',1)[0]
    assert 'z:        got2carbine' in text
    goals=defaultdict(list)
    for owner,step,node in actor['GOAL'].findall(course):
        goals[owner].append([step,node])
    landings=defaultdict(dict)
    for name,step,coord in actor['LADDER'].findall(course):
        assert step not in landings[name]
        landings[name][step]=[float(v) for v in coord.split(',')]
    assert goals==route['goals'] and len(goals)==7
    assert {n:{s:v['port'] for s,v in z.items()} for n,z in route['landings'].items()}==landings
    assert sum(map(len,goals.values()))==route['assignments']
    assert sum(map(len,landings.values()))==route['exits']
    if mode=='full':
        assert route['assignments']==133 and route['exits']==12
        assert goals['223/1']==[['1','117']] and 'Elder' not in landings
        assert all(len(seq)==22 for owner,seq in goals.items() if owner!='223/1')
    else:
        actor['capture'](directory/'observed-actor-route.log')
        assert route['assignments']==154 and route['exits']==14
    all_moving=sum(float(phase)>0 and float(distance)>0 for phase,distance in actor['WALK'].findall(course))
    assert all_moving==route['moving_foley_rows']
    # Only the second assignment defines the corridor used to select retail joined poses.
    with (directory/'foley-movement.log').open(encoding='utf8') as f:
        moving=[s for s in f if 'assignment=2 moving=1 blocked=0 arrived=0 active=1' in s]
    assert len(moving)==route['moving_foley_assignment2_rows'] and moving

    hardware=evidence/'stage-4/presentation/hardware'
    sys.path.insert(0,str(hardware))
    scene=directory/'present-scene.bin.gz'
    joints=directory/'accepted-joints.bin.gz'
    renderer=runpy.run_path(str(hardware/'verify.py'))
    data,_=renderer['load'](scene)
    visible=renderer['verify'](data)
    del data
    cadets=set(renderer['CADETS'])
    post={v['slot'] for v in visible['coverage'] if v.get('unique_post_cull',0)}
    visible['observed_cadets']=sorted(cadets & post)
    visible['absent_cadets']=sorted(cadets-post)
    assert not visible['absent_cadets']
    assert json.loads(json.dumps(visible))==read(directory,'visible.json')
    compare=runpy.run_path(str(tools/'actor_owner_observer/compare_renderer_joints.py'))
    sample=compare['produce'](evidence/'stage-1/retail-pose-samples.json',joints,scene,directory/'foley-movement.log')
    assert json.loads(json.dumps(sample))==read(directory,'retail-joints.json')
    joined=runpy.run_path(str(hardware/'verify_selected.py'))['compare'](scene,joints,directory/'retail-joints.json')
    assert joined==read(directory,'linked-submissions.json')
    runpy.run_path(str(tools/'actor_owner_observer/verify_submitted_owners.py'))['verify'](directory)

    settings=read(directory,'startup.json')
    assert settings['route']==mode
    assert (settings['debug_move'],settings['shared_dobj'],settings['shared_render'],settings['shared_compare'])==(2,1,1,0)
    assert settings['sv_framerate_smoothing']==1
    status=read(directory,'route-result.json')
    assert status['ok'] and status['exit']==0
    last='client acknowledged the first briefing voice' if mode=='full' else 'Moody gave the next range instruction'
    assert last in status['steps']
    print(f"{mode}: {route['assignments']} goals, {route['exits']} landings, {all_moving} moving Foley observations ({len(moving)} on assignment 2); {joined['selected']} visible retail cases")
    return settings['modules']


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    args=p.parse_args()
    directory=args.archive.resolve()
    evidence=directory.parent.parent
    assert check(directory,evidence,'full')==check(directory/'course-repeat',evidence,'short')
