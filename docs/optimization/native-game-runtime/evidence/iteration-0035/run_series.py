"""E0037 bounded calibration / frozen formal series. No compilation."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import time

ROOT = Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
RUNNER = ROOT / 'tools/tests/run_weapon_registry_cost_test.py'
BASE = ROOT / 'build/native-game-runtime/iteration-0035'
MAIN = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def pins():
    paths = [RUNNER, ROOT / 'tools/tests/weapon_registry_cost_test.c', Path(__file__),
             ROOT / 'docs/optimization/native-game-runtime/evidence/iteration-0035/acceptance.md',
             ROOT / 'docs/optimization/native-game-runtime/evidence/iteration-0035/functional-batches-v2.json',
             BASE / 'functional-v2/functional.json']
    for config in ('plain', 'asan'):
        build = BASE / 'build-v3' / config
        paths += [build / 'weapon-registry-cost.exe', build / 'weapon-registry-cost-manifest.json']
    return [{'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in paths]


def find_bench(node):
    found = []
    if isinstance(node, dict):
        if 'scoped_thread_user_100ns' in node and 'scoped_thread_kernel_100ns' in node:
            found.append(node)
        else:
            for value in node.values():
                found.extend(find_bench(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(find_bench(value))
    return found


def run(label, route, config, iterations, initial_pins):
    if pins() != initial_pins:
        raise ValueError('Frozen series inputs changed before child')
    out = BASE / 'series' / label
    cmd = [sys.executable, str(RUNNER), '--reuse-build', str(BASE / 'build-v3' / config),
           '--main', str(MAIN), '--output', str(out), '--mode', route, '--iterations', str(iterations)]
    started = time.time()
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=90)
    outer = BASE / 'series' / (label + '-outer.json')
    save(outer, {'argv': cmd, 'exit': result.returncode, 'started_unix': started,
                 'wall_seconds': time.time()-started,
                 'stdout': result.stdout.decode('utf-8'), 'stderr': result.stderr.decode('utf-8')})
    if result.returncode or result.stderr:
        raise ValueError(f'Runner failed {label}; see {outer}')
    report_path = out / 'report.json'
    report = json.loads(report_path.read_bytes())
    benches = find_bench(report.get('validation', {}))
    if len(benches) != 1:
        raise ValueError(f'Expected one native benchmark record: {label}: {len(benches)}')
    bench = benches[0]
    cpu = (bench['scoped_thread_user_100ns'] + bench['scoped_thread_kernel_100ns']) / 1e7
    wall = bench['wall_qpc_ticks'] / bench['qpc_frequency']
    if pins() != initial_pins:
        raise ValueError('Frozen series inputs changed after child')
    row = {'label': label, 'route': route, 'configuration': config, 'iterations': iterations,
           'scoped_thread_cpu_seconds': cpu, 'scoped_wall_seconds': wall,
           'report': str(report_path), 'report_bytes': report_path.stat().st_size,
           'report_sha256': sha(report_path), 'benchmark': bench}
    print(json.dumps({k: row[k] for k in ('label', 'iterations', 'scoped_thread_cpu_seconds', 'scoped_wall_seconds')}), flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=('pilot', 'formal'))
    ns = ap.parse_args()
    dest = BASE / 'series'
    dest.mkdir(parents=True, exist_ok=True)
    initial = pins()
    if ns.phase == 'pilot':
        receipt = {'schema': 1, 'role': 'non-formal calibration only', 'primary': 'scoped thread CPU',
                   'initial_pins': initial, 'runs': [], 'selected': {}, 'status': 'INCOMPLETE'}
        try:
            for route in ('car', 'mask'):
                n = 128
                for attempt in range(7):
                    rows = [run(f'pilot-{route}-{attempt}-{config}', route, config, n, initial)
                            for config in ('plain', 'asan')]
                    receipt['runs'] += rows
                    fast = min(r['scoped_thread_cpu_seconds'] for r in rows)
                    slow = max(r['scoped_thread_cpu_seconds'] for r in rows)
                    if fast >= .25 and slow <= 30:
                        receipt['selected'][route] = n
                        break
                    if fast <= 0:
                        n *= 8
                    else:
                        proposed = max(128, math.ceil((n * .4 / fast) / 128) * 128)
                        if slow * proposed / n > 30:
                            # Preserve both declared bounds; prefer headroom below
                            # the slow bound rather than demanding the optional .4s target.
                            limit = math.floor((n * 27 / slow) / 128) * 128
                            if limit < 128 or fast * limit / n < .25:
                                raise ValueError(f'Calibration cannot satisfy identical-N timing bounds for {route}')
                            proposed = limit
                        n = proposed
                else:
                    raise ValueError('Calibration attempts exhausted')
            receipt['status'] = 'READY_FOR_FORMAL'
        except Exception as error:
            receipt['failure'] = repr(error)
            raise
        finally:
            save(dest / 'pilot.json', receipt)
        # This immutable receipt is written before the first formal child.
        save(dest / 'formal-freeze.json', {'schema': 1, 'pins': initial,
             'selected': receipt['selected'], 'pairs_per_route': 8,
             'order': 'even pair plain/asan; odd pair asan/plain',
             'minimum_each_scoped_thread_cpu_seconds': .25, 'per_child_timeout_seconds': 60,
             'pilot_sha256': sha(dest / 'pilot.json'), 'production_candidate': False})
    else:
        frozen_path = dest / 'formal-freeze.json'
        frozen = json.loads(frozen_path.read_bytes())
        if frozen['pins'] != initial or sha(dest / 'pilot.json') != frozen['pilot_sha256']:
            raise ValueError('Formal freeze/pilot/inputs mismatch')
        receipt = {'schema': 1, 'status': 'INCOMPLETE', 'freeze_sha256': sha(frozen_path),
                   'runs': [], 'cells': {}, 'production_speed_claim': False}
        try:
            for route in ('car', 'mask'):
                n = frozen['selected'][route]
                for pair in range(8):
                    order = ('plain', 'asan') if pair % 2 == 0 else ('asan', 'plain')
                    for config in order:
                        row = run(f'formal-{route}-{pair}-{config}', route, config, n, initial)
                        row['pair'] = pair
                        receipt['runs'].append(row)
                        save(dest / 'formal.json', receipt)
                        if row['scoped_thread_cpu_seconds'] < .25:
                            raise ValueError('Formal child failed predeclared CPU floor')
                for config in ('plain', 'asan'):
                    rows = [r for r in receipt['runs'] if r['route'] == route and r['configuration'] == config]
                    values = [r['scoped_thread_cpu_seconds'] / n * 1e6 for r in rows]
                    receipt['cells'][route + '/' + config] = {
                        'children': len(rows), 'iterations_per_child': n,
                        'median_cpu_us_per_check': statistics.median(values),
                        'minimum_cpu_us_per_check': min(values), 'maximum_cpu_us_per_check': max(values),
                        'median_scoped_wall_us_per_check': statistics.median(r['scoped_wall_seconds']/n*1e6 for r in rows)}
            receipt['status'] = 'PASS_BOUNDED_CONFIGURATION_BASELINE'
        except Exception as error:
            receipt['failure'] = repr(error)
            raise
        finally:
            receipt['post_inputs_unchanged'] = pins() == initial
            save(dest / 'formal.json', receipt)


if __name__ == '__main__':
    main()
