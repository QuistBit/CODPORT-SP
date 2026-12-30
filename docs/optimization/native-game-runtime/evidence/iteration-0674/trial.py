"""Check a supervised direct Pathfinder run from the repository root, offline."""
import hashlib
import json
import math
import re
import sys
from pathlib import Path


def load(path):
    return json.loads(path.read_bytes())


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def check(name):
    assert __debug__ and re.fullmatch(r'e[0-9]{4}-[a-z0-9-]+', name)
    base = Path('build/native-game-runtime')
    directory = base / ('iteration-%04d' % (int(name[1:5])-2)) / name
    session = directory / 'session'
    dest = (Path('build/native-campaign-runtime') / name).resolve()
    report = load(dest / 'report.json')
    recipe = load(directory / 'PAIR.json')
    assert report['status'] == 'executed' and report['case'] == 'port'
    assert report['experiment'] == recipe['experiment'] == name[:5].upper()
    assert report['source_head'] == recipe['parent']
    assert report['production_src_tree'] == recipe['production_src_tree']
    assert report['command'][-2:] == ['+spmap', 'pathfinder']
    assert report['map'] == 'pathfinder' and str(report['settings']['sv_fps']) == '20'
    assert report['runtime_unchanged'] and report['original_assets_unchanged']
    assert report['owned_child_reaped'] and not report['process']['terminated']
    assert report['process']['exit_code'] == 0
    assert load(session / 'owner-results.json') == dict(supervisor=0, timeline=0, child=0, reaped=True, status='executed')
    game = dest / 'profile/main'
    log = (game / 'console.log').read_bytes()
    events = list(map(json.loads, (session / 'startup.jsonl').read_bytes().splitlines()))
    assert events[0]['pid'] == report['owner']['pid']
    assert events[0]['creation'] == report['owner']['creation_filetime']
    required = recipe['artifacts']
    for path, digest in required.items():
        assert pin((dest / 'runtime' / path).read_bytes()) == digest
    loaded = []
    for row in map(json.loads, (session / 'plan.txt').read_bytes().splitlines()):
        if row['status'] != 'running':
            continue
        assert row['owner'] == report['owner']
        modules = {Path(m['path']).name: m for m in (row.get('loaded_modules') or {}).get('modules', [])}
        if set(required) - {'WolfSP.exe'} - modules.keys():
            continue
        for path in set(required) - {'WolfSP.exe'}:
            assert Path(modules[path]['path']) == dest / 'runtime' / path
            assert required[path] == {k: modules[path][k] for k in ('bytes', 'sha256')}
        loaded.append(round(row['elapsed_seconds'], 3))
    assert len(loaded) >= 2
    plans, results = [], []
    for event in events:
        if 'prefix' in event:
            assert pin(log[:event['prefix']['bytes']]) == event['prefix']
        if event['event'] == 'status_request':
            data = (dest.with_name(name + '-commands') / event['file']).read_bytes()
            assert pin(data) == event['source'] and data == b'status\n'
        if event['event'] == 'input_start':
            data = (session / (event['label'] + '.json')).read_bytes()
            assert pin(data) == event['source'] and json.loads(data) == event['plan']
            plans.append(event['plan'])
        if event['event'] == 'input_end':
            assert pin((session / (event['label'] + '.log')).read_bytes()) == event['output']
            results.append(event['exit_code'])
    assert len(plans) == len(results) and plans[0] == [['sample'], ['turn', 15, 0], ['pulse', 'F', 640]]
    steps = sorted((game / 'e0330route').glob('step*.bin'))
    assert [f.name for f in steps] == ['step%04d.bin' % (i+1) for i in range(len(steps))]
    commands = [s.read_bytes() for s in steps]
    assert all(re.fullmatch(rb'[A-Za-z]\d{3}\n', z) for z in commands)
    received, released, poses = {}, [], {}
    for key, kind, number, detail in re.findall(rb'^\[(E0330 ROUTE|E0334 STANCE)\] (\w+) seq=(\d+) (.*)', log, re.M):
        seq = int(number)
        if key == b'E0334 STANCE':
            if kind != b'request':
                continue
            assert seq == len(received)+1
            assert commands[seq-1] in (b'N000\n', b'T000\n', b'C000\n')
            assert detail.strip().endswith(b'button='+commands[seq-1][:1])
            received[seq] = kind
            continue
        if kind == b'release':
            assert received[seq] == b'press' and seq not in released
            released.append(seq)
            continue
        assert seq == len(received)+1
        received[seq] = kind
        if kind == b'press':
            assert b'button=' + commands[seq-1][:1] + b' ' in detail
        else:
            assert kind == b'sample' and commands[seq-1] == b'P000\n'
            pose = re.match(rb'time=(\d+) snap=(\d+) cmd=(\d+) xyz=([-0-9. ]+) eye=.* yaw=([-0-9.]+)', detail)
            assert pose
            poses[seq] = dict(seq=seq, snap=int(pose[2]), cmd=int(pose[3]),
                              xyz=list(map(float, pose[4].split())), yaw=float(pose[5]))
    forward = commands.index(b'F064\n') + 1
    assert forward in released and poses[1]['xyz'] == poses[forward-1]['xyz']
    assert poses[1]['yaw'] - poses[forward-1]['yaw'] > 13
    delta = math.dist(poses[1]['xyz'], poses[forward+1]['xyz'])
    assert delta > 65
    frames = re.findall(rb'^\[E0595 SCENE\] n=(\d+) snap=(\d+) .*?player=([0-9.,-]+) link=0 ground=1022 pm=0 ignore=0', log, re.M)
    assert len(frames) >= 3 and int(frames[0][1]) < poses[1]['snap']
    failures = re.findall(rb'^(?:\[GSC R77\] (?:frame|start) failed:|\[R227\] sound completion failed:|ERROR:).*', log, re.M)
    triggers = re.findall(rb'^\[GSC R86\] entity event entity=(\d+) generation=(\d+) name=trigger awakened=(\d+)', log, re.M)
    assert (b'282', b'1', b'1') in triggers and b'[delete refused] owner=282/1' not in log
    return dict(trial=name, parent=recipe['parent'], src=recipe['production_src_tree'], modules=required,
                loaded_samples=len(loaded), observed=[loaded[0], loaded[-1]], assets_unchanged=True,
                log=pin(log), report=pin((dest / 'report.json').read_bytes()), events=pin((session / 'startup.jsonl').read_bytes()),
                process=report['process'], commands=pin(b''.join(commands)), plans=pin(json.dumps(plans, sort_keys=True).encode()),
                input_exits=results, submitted=len(commands), answered=len(received), released=len(released),
                unanswered=list(range(len(received)+1, len(commands)+1)),
                missing_release=[s for s, k in received.items() if k == b'press' and s not in released],
                landing=int(frames[0][1]), poses=[poses[k] for k in (1, forward-1, forward+1, max(poses))],
                forward_delta=round(delta, 4), triggers=[list(map(int, row)) for row in triggers],
                errors=[x.decode('ascii', 'replace').strip() for x in failures],
                saves_refused=log.count(b'CoD1 save refused:'), fx_refused=log.count(b'CoD1 FX refused:'),
                display_release_failed=b'...releasing DC: failed' in log)


if __name__ == '__main__':
    print(json.dumps(check(sys.argv[1]), indent=2))
