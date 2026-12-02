"""Replay the actor route, drawn surfaces and retail comparison from recorded observations."""
import json
import argparse
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
STAGES = HERE.parent.parent
REPO = STAGES.parents[3]
HELPERS = REPO / 'tools/tests'
HARDWARE = STAGES / 'stage-4/presentation/hardware'
sys.path.insert(0, str(HARDWARE))


def read(path):
    return json.loads(path.read_bytes())


def verify():
    scene = HERE / 'present-scene.bin.gz'
    joints = HERE / 'accepted-joints.bin.gz'
    hardware = runpy.run_path(str(HARDWARE / 'verify.py'))
    buffer, _ = hardware['load'](scene)
    visible = hardware['verify'](buffer)
    post = {r['slot'] for r in visible['coverage'] if r.get('unique_post_cull', 0)}
    cadets = set(hardware['CADETS'])
    visible['observed_cadets'] = sorted(cadets & post)
    visible['absent_cadets'] = sorted(cadets - post)
    assert json.loads(json.dumps(visible)) == read(HERE / 'visible.json')
    assert not visible['absent_cadets'], visible['absent_cadets']
    del buffer
    route = read(HERE / 'route-comparison.json')
    helper = runpy.run_path(str(HELPERS / 'compare_training_actors.py'))
    goals, ends, walk = helper['capture'](HERE / 'observed-actor-route.log')
    assert json.loads(json.dumps(goals)) == route['goals']
    assert sum(map(len, goals.values())) == route['assignments'] == 154
    assert sum(map(len, ends.values())) == route['exits'] == 14
    assert walk == route['moving_foley_rows'] and walk > 0
    for actor, visits in ends.items():
        for step, xyz in visits:
            assert [float(x) for x in xyz.split(',')] == route['landings'][actor][step]['port']
    compare = runpy.run_path(str(HELPERS / 'actor_owner_observer/compare_renderer_joints.py'))
    selected = compare['produce'](STAGES / 'stage-1/retail-pose-samples.json', joints,
                                  scene, HERE / 'foley-movement.log')
    assert json.loads(json.dumps(selected)) == read(HERE / 'retail-joints.json')
    join = runpy.run_path(str(HARDWARE / 'verify_selected.py'))['compare']
    linked = join(scene, joints, HERE / 'retail-joints.json')
    assert linked == read(HERE / 'linked-submissions.json')
    cfg = read(HERE / 'startup.json')
    assert cfg['shared_render'] == cfg['shared_dobj'] == cfg['sv_framerate_smoothing'] == 1
    assert cfg['shared_compare'] == 0 and cfg['debug_move'] == 2
    path = read(HERE / 'route-result.json')
    assert path['ok'] and path['exit'] == 0 and 'client acknowledged the first briefing voice' in path['steps']
    print(f"{len(goals)} cadets, 154 assignments, 14 landings, {walk} Foley samples.")
    print(f"{visible['queued']} accepted submissions and {visible['drawn_surfaces_after_cull']} visible surfaces.")
    print(f"{linked['selected']} of {linked['cases']} retail cases matched to an actual post-cull submission.")


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,default=HERE)
    HERE=parser.parse_args().archive.resolve()
    verify()
