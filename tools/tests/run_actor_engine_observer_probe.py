"""Run actual dedicated ENGINE with a separately linked read-only GAME observer.

Each output is new and isolated; original PK3 are read only. Timings describe
whole functional children, not provider cost or performance improvement.
"""
from console_log import console_log_path
import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import run_actor_engine_observer_test as builder
from run_native_game_runtime import MemoryCounters, ROOT, git_output, require_x86, windows_api

ENGINE = ROOT / 'build/native-game-runtime/iteration-0027/windows-x86/bin/WolfSP.exe'
ENGINE_MANIFEST = ROOT / 'docs/optimization/native-game-runtime/evidence/iteration-0027/build-manifest.json'
SRC = '5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
SETTINGS = ROOT / 'docs/optimization/native-game-runtime/evidence/iteration-0033/settings.json'
SETTINGS_SHA256 = 'd9cc353f215e0b3a109bc469631d802508816e2f9776fc21fa0a26752a00df8b'
REFERENCE_SETTINGS = SETTINGS.with_name('reference-settings.json')
REFERENCE_SETTINGS_SHA256 = '96010853e53fa65214e12ed7d96432e581d2312ba7cae79174b8eb8e5ed43131'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=True) + '\n', encoding='utf-8', newline='\n')


def json_object(text):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            require(key not in value, 'Duplicate JSON key')
            value[key] = item
        return value
    return json.loads(text, object_pairs_hook=unique)


def config_text(maps, settings, observer=True):
    lines = ['set ' + key + ' ' + value for key, value in settings.items()]
    for name in maps:
        lines += ['set g_cod1GscTestScript maps/' + name + '.gsc',
                  'echo NGR_MAP_BEGIN_' + name, 'spmap ' + name]
        if observer:
            lines += ['ngr_observer_state ' + name + '_before',
                      'ngr_observer_state', 'ngr_observer_state bad extra']
        lines += ['ngr_observer_unknown', 'cod1_graph_prepare', 'cod1_graph_check']
        if observer:
            lines += ['ngr_observer_state ' + name + '_after']
        lines += ['echo NGR_MAP_END_' + name]
    return '\n'.join(lines + ['echo NGR_OBSERVER_COMPLETED', 'quit', ''])


def parse_receipts(text, maps, build_id):
    """Strict ordered map/label identity; no global epoch continuity across DLLs."""
    require(type(text) is str and type(maps) is list and len(maps) == len(set(maps)) and maps,
            'Typed console/map input')
    require(type(build_id) is str and re.fullmatch('[0-9a-f]{64}', build_id), 'Typed observer build identity')
    rows = []
    previous_end = -1
    require(text.count('NGR_MAP_BEGIN_') == text.count('NGR_MAP_END_') == len(maps), 'Unexpected map markers')
    for name in maps:
        begin, end = 'NGR_MAP_BEGIN_' + name, 'NGR_MAP_END_' + name
        require(text.count(begin) == 1 and text.count(end) == 1, 'Missing/duplicate map marker')
        require(previous_end < text.index(begin) < text.index(end), 'Nested/reordered map markers')
        previous_end = text.index(end)
        left, segment = text.split(begin, 1)
        segment, right = segment.split(end, 1)
        require(not any('NGR_MAP_BEGIN_' + later in left for later in maps[maps.index(name) + 1:]),
                'Map order changed')
        states, refusals, kinds = [], [], []
        for line in segment.splitlines():
            if line.startswith('NGR_OBSERVER_STATE '):
                states.append(json_object(line.removeprefix('NGR_OBSERVER_STATE ')))
                kinds.append('state')
            if line.startswith('NGR_OBSERVER_REFUSED '):
                refusals.append(json_object(line.removeprefix('NGR_OBSERVER_REFUSED ')))
                kinds.append('refusal')
        require(len(states) == 2 and len(refusals) == 2, 'Expected exactly two state and two refusal receipts per map')
        require(kinds == ['state', 'refusal', 'refusal', 'state'], 'Receipt phase order changed')
        for refusal in refusals:
            require(type(refusal) is dict and set(refusal) == {'schema', 'build_id', 'reason'}
                    and type(refusal['schema']) is int and refusal['schema'] == 1
                    and refusal['build_id'] == build_id and refusal['reason'] == 'argc', 'Typed malformed-argc refusal')
        for phase, state in zip(('before', 'after'), states):
            require(type(state) is dict and type(state.get('schema')) is int and state['schema'] == 1,
                    'Typed state schema')
            require(set(state) == {'schema', 'label', 'build_id', 'mapname', 'map_epoch', 'map_available',
                    'collection_ready', 'entity_count', 'captured_entities', 'validated_entities', 'collect_status',
                    'lease_count', 'lease_current_count', 'lease_read_count', 'pool_read_status', 'pool_actors',
                    'pool_sentients', 'snapshots_unchanged', 'read_only_scope', 'actors'}, 'Unexpected state fields')
            require(state.get('label') == name + '_' + phase and state.get('mapname') == name
                    and state.get('build_id') == build_id, 'State identity/order mismatch')
            for key in ('map_epoch', 'entity_count', 'captured_entities', 'validated_entities',
                        'lease_count', 'lease_current_count', 'lease_read_count',
                        'pool_actors', 'pool_sentients'):
                require(type(state.get(key)) is int, 'Typed integer ' + key)
            for key in ('map_available', 'collection_ready', 'collect_status', 'pool_read_status', 'snapshots_unchanged'):
                require(type(state.get(key)) is bool, 'Typed boolean ' + key)
            require(state['snapshots_unchanged'] and state.get('read_only_scope') == 'public-lease-pool-snapshots',
                    'Observer modified declared state extent')
            require(0 < state['map_epoch'] < (1 << 64) - 1 and state['entity_count'] >= 0
                    and 0 <= state['validated_entities'] <= state['captured_entities'] <= state['entity_count'] <= 1024
                    and 0 <= state['lease_read_count'] <= state['lease_current_count'],
                    'Allocation/lease accounting')
            actors = state.get('actors')
            require(type(actors) is list, 'Typed actors')
            if state['collect_status']:
                require(0 <= state['lease_count'] <= 32 and len(actors) == state['lease_count']
                        and state['lease_current_count'] <= state['lease_count'], 'Actor count')
            else:
                require(state['lease_count'] == -1 and not actors and state['lease_current_count'] == state['lease_read_count'] == 0,
                        'Refused collection must remain refused')
            require((0 <= state['pool_actors'] <= 32 and state['pool_actors'] <= state['pool_sentients'] <= 36) if state['pool_read_status']
                    else state['pool_actors'] == state['pool_sentients'] == -1, 'Pool refusal accounting')
            if state['pool_read_status'] and state['collect_status']:
                require(state['pool_actors'] == state['lease_count'], 'Pool/collection counts differ')
            slots = set()
            previous_actor_index = -1
            for actor in actors:
                require(type(actor) is dict and type(actor.get('slot')) is int and actor['slot'] not in slots,
                        'Typed unique actor slot')
                require(set(actor) == {'slot', 'generation', 'actor_index', 'lease_serial', 'generic_present',
                        'lease_current', 'lease_read', 'alive', 'initialized', 'native_data_initialized',
                        'dobj_present', 'dobj_busy', 'dobj_models', 'dobj_topology'}
                        and 128 <= actor['slot'] < min(1022, state['entity_count']), 'Actor fields/slot bounds')
                slots.add(actor['slot'])
                require(type(actor.get('generation')) is int and 0 < actor['generation'] < 1 << 32, 'Typed actor generation')
                for key in ('actor_index', 'lease_serial', 'generic_present'):
                    require(type(actor.get(key)) is int, 'Typed actor identity ' + key)
                require(previous_actor_index < actor['actor_index'] < 32 and 0 < actor['lease_serial'] < 1 << 64,
                        'Actor index/lease serial domain')
                previous_actor_index = actor['actor_index']
                require(actor['generic_present'] in (-1, 0, 1), 'Generic observation domain')
                for key in ('lease_current', 'lease_read'):
                    require(type(actor.get(key)) is bool, 'Typed actor flag ' + key)
                for key in ('alive', 'initialized', 'native_data_initialized', 'dobj_present', 'dobj_busy', 'dobj_models', 'dobj_topology'):
                    require(type(actor.get(key)) is int, 'Typed actor snapshot ' + key)
                require(all(actor[k] in (0, 1) for k in ('alive', 'initialized', 'native_data_initialized')),
                        'Reservation flag domain')
                if actor['lease_read']:
                    require(actor['dobj_present'] in (0, 1) and 0 <= actor['dobj_models'] <= 8
                            and all(0 <= actor[k] < 1 << 64 for k in ('dobj_busy', 'dobj_topology')),
                            'Read DObj snapshot domain')
                else:
                    require(all(actor[k] == -1 for k in ('dobj_present', 'dobj_busy', 'dobj_models', 'dobj_topology')),
                            'Refused lease snapshot domain')
            require(sum(a['lease_current'] for a in actors) == state['lease_current_count']
                    and sum(a['lease_read'] for a in actors) == state['lease_read_count'], 'Lease row totals')
        publications = [dict(zip(('receipt', 'nodes', 'links', 'begin_refs'), map(int, match)))
                        for match in re.findall(r'pre-player graph published receipt=(\d+) nodes=(\d+) links=(\d+) BeginRefs=(\d+)', segment)]
        checks = [dict(zip(('nodes', 'links', 'begin_refs', 'target_status'), map(int, match)))
                  for match in re.findall(r'graph after continuation nodes=(\d+) links=(\d+) BeginRefs=(\d+) target_status=(-?\d+)', segment)]
        rows.append({'map': name, 'states': states, 'refusals': refusals,
                     'publications': publications, 'graph_checks': checks,
                     'early_program_compiled': 'program compiled before BSP allocation' in segment,
                     'native_constructors_complete': 'native constructors complete' in segment,
                     'diagnostics': [line for line in segment.splitlines()
                                     if re.search(r'failed|refus|fatal|error|unavailable|requires explicit', line, re.I)]})
    require(text.count('NGR_OBSERVER_COMPLETED') == 1 and text.index('NGR_OBSERVER_COMPLETED') > previous_end,
            'Completion marker/order')
    require(sum(line.startswith('NGR_OBSERVER_STATE ') for line in text.splitlines()) == 2 * len(maps),
            'Unexpected state outside selected maps')
    require(sum(line.startswith('NGR_OBSERVER_REFUSED ') for line in text.splitlines()) == 2 * len(maps),
            'Unexpected refusal outside selected maps')
    return rows


def run_process(command, runtime, output, timeout):
    kernel, psapi = windows_api()
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 0
    process, handle, timed_out = None, None, False
    begin = time.perf_counter()
    try:
        with (output / 'stdout.log').open('xb') as out, (output / 'stderr.log').open('xb') as err:
            process = subprocess.Popen(command, cwd=runtime, stdout=out, stderr=err, startupinfo=startup,
                                       creationflags=subprocess.CREATE_NO_WINDOW)
            handle = kernel.OpenProcess(0x0400 | 0x0010, False, process.pid)
            if not handle:
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                process.kill()
                process.wait()
            wall = time.perf_counter() - begin
            created, exited, system, user = (wintypes.FILETIME() for _ in range(4))
            if not kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited), ctypes.byref(system), ctypes.byref(user)):
                raise ctypes.WinError(ctypes.get_last_error())
            memory = MemoryCounters()
            memory.cb = ctypes.sizeof(memory)
            if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb):
                raise ctypes.WinError(ctypes.get_last_error())
    finally:
        if process and process.poll() is None:
            process.kill()
            process.wait()
        if handle:
            kernel.CloseHandle(handle)
    seconds = lambda ft: ((ft.dwHighDateTime << 32) | ft.dwLowDateTime) / 10_000_000
    return {'command': command, 'cwd': str(runtime), 'pid': process.pid, 'exit_code': process.returncode,
            'timed_out': timed_out, 'cpu_seconds': seconds(user) + seconds(system),
            'user_cpu_seconds': seconds(user), 'kernel_cpu_seconds': seconds(system), 'wall_seconds': wall,
            'peak_working_set_bytes': memory.PeakWorkingSetSize, 'peak_pagefile_bytes': memory.PeakPagefileUsage}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observer-build', type=Path, required=True)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--settings', type=Path, required=True, help='source-audited general cvar settings JSON')
    parser.add_argument('--profile', choices=('general', 'legacy-reference'), default='general')
    parser.add_argument('--maps', nargs='+', default=['training', 'burnville'])
    parser.add_argument('--timeout', type=float, default=300)
    args = parser.parse_args()
    if os.name != 'nt' or not 1 <= args.timeout <= 600:
        parser.error('Windows and finite timeout 1..600 seconds required')
    if not args.maps or len(args.maps) != len(set(args.maps)) or any(not re.fullmatch('[a-z0-9_]{1,24}', n) for n in args.maps):
        parser.error('Maps must be unique short stock map names')
    if args.profile == 'legacy-reference' and args.maps != ['training']:
        parser.error('The legacy reference is accepted only for its original Training domain')
    build, game, output, settings_path = (p.resolve() for p in (args.observer_build, args.game, args.output, args.settings))
    require(not output.exists() and not output.is_relative_to(game) and not game.is_relative_to(output)
            and not output.is_relative_to(build) and not build.is_relative_to(output)
            and not output.is_relative_to(ENGINE.parent) and not ENGINE.parent.is_relative_to(output),
            'New isolated output path required')
    source_head = git_output('rev-parse', 'HEAD')
    require(git_output('rev-parse', 'HEAD:src') == SRC and not git_output('diff', '--name-only', 'HEAD', '--', 'src')
            and not git_output('ls-files', '--others', '--exclude-standard', '--', 'src'), 'Production changed')
    verified = builder.verify_inputs(build)
    manifest = verified['manifest']
    engine_receipt = json.loads(ENGINE_MANIFEST.read_text())
    pin = next(r for r in engine_receipt['binaries'] if r['name'] == 'WolfSP.exe')
    require(engine_receipt['status'] == 'passed' and engine_receipt['production_src_tree'] == SRC
            and sha(ENGINE) == pin['sha256'] and ENGINE.stat().st_size == pin['bytes'], 'Accepted ENGINE receipt differs')
    dll = build / 'qagamex86.dll'
    for path in (ENGINE, dll):
        require_x86(path)
    runtime_inputs = [ENGINE, dll]
    if manifest['identity']['asan']:
        # Pin the compiler-matched runtime in the application directory, ahead
        # of PATH lookup. The accepted ENGINE itself is not sanitizer-built.
        sanitizer = Path(manifest['identity']['compiler']['path']).parent / 'clang_rt.asan_dynamic-i386.dll'
        require_x86(sanitizer)
        runtime_inputs.append(sanitizer)
    runtime_receipts = [{'source': str(path), 'name': path.name, 'bytes': path.stat().st_size, 'sha256': sha(path)}
                        for path in runtime_inputs]
    settings = json.loads(settings_path.read_text())
    profile, profile_sha = ((SETTINGS, SETTINGS_SHA256) if args.profile == 'general'
                            else (REFERENCE_SETTINGS, REFERENCE_SETTINGS_SHA256))
    require(sha(profile) == profile_sha and settings == json.loads(profile.read_text()),
            'Source-audited selected profile changed')
    require(type(settings) is dict and settings and all(type(k) is str and re.fullmatch('[A-Za-z0-9_]+', k)
            and type(v) is str and re.fullmatch('[A-Za-z0-9_./-]+', v) for k, v in settings.items()), 'Invalid settings')
    require(settings.get('sv_fps') == '20' and settings.get('g_cod1GscClientStartup') == '0'
            and settings.get('g_cod1GscGraphStartup') == '2', 'Dedicated graph/20Hz contract')
    pk3 = sorted((game / 'Main').glob('*.pk3'))
    require(len(pk3) == 16 and (game / 'Main/pak0.pk3').is_file(), 'Original stock PK3 set required')
    assets = [{'name': p.name, 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in pk3]
    output.mkdir(parents=True)
    runtime, profile = output / 'runtime', output / 'profile'
    runtime.mkdir()
    (profile / 'main').mkdir(parents=True)
    for src in runtime_inputs:
        shutil.copyfile(src, runtime / src.name)
        require(sha(src) == sha(runtime / src.name), 'Private runtime copy changed')
    config = profile / 'main/ngr_observer.cfg'
    config.write_text(config_text(args.maps, settings), encoding='ascii', newline='\n')
    launch = {'dedicated': '1', 'fs_basepath': str(profile), 'fs_homepath': str(profile), 'fs_cdpath': str(game),
              'fs_game': 'main', 'vm_game': '0', 'logfile': '2', 'com_introplayed': '1'}
    command = [str(runtime / 'WolfSP.exe')]
    for key, value in launch.items():
        command.extend(('+set', key, value))
    command.extend(('+exec', config.name))
    require(len(subprocess.list2cmdline(command[1:]).encode('mbcs')) < 1024, 'WinMain command line truncation')
    report = {'schema': 1, 'started_utc': datetime.now(timezone.utc).isoformat(), 'source_head': source_head,
              'production_src_tree': SRC, 'production_changed': False, 'performance_claim': False,
              'observer_manifest': manifest, 'runner_sha256': sha(__file__), 'engine_manifest_sha256': sha(ENGINE_MANIFEST),
              'runtime': runtime_receipts,
              'profile': args.profile,
              'settings': {'path': str(settings_path), 'sha256': sha(settings_path), 'values': settings},
              'original_pk3': assets, 'maps': args.maps, 'config': {'path': str(config), 'sha256': sha(config), 'text': config.read_text()},
              'status': 'PREPARED', 'full_tick_acceptance': False, 'campaign_acceptance': False}
    save(output / 'report.json', report)
    report['process'] = run_process(command, runtime, output, args.timeout)
    console = console_log_path(profile)
    report['console'] = {'path': str(console), 'sha256': sha(console) if console.exists() else None}
    report['status'] = 'EXECUTED'
    save(output / 'report.json', report)
    try:
        builder.verify_inputs(build)
        require(sha(ENGINE) == pin['sha256'] and sha(runtime / 'WolfSP.exe') == pin['sha256']
                and sha(runtime / 'qagamex86.dll') == sha(dll), 'Runtime changed during execution')
        for receipt in runtime_receipts:
            require(sha(receipt['source']) == sha(runtime / receipt['name']) == receipt['sha256'],
                    'Pinned runtime dependency changed')
        require(assets == [{'name': p.name, 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in pk3], 'Original assets changed')
        require(report['process']['exit_code'] == 0 and not report['process']['timed_out'], 'ENGINE did not exit normally')
        text = console.read_text(encoding='utf-8', errors='strict')
        report['map_results'] = parse_receipts(text, args.maps, manifest['build_id'])
        require('ASan' not in text and not (output / 'stderr.log').read_bytes(), 'Unexpected native diagnostic stream')
        report['status'] = 'OBSERVER_BOUNDARY_PASSED'
    except Exception as error:
        report['status'] = 'BOUNDARY_FAILED'
        report['failure'] = str(error)
        save(output / 'report.json', report)
        raise
    save(output / 'report.json', report)
    print(json.dumps({'status': report['status'], 'output': str(output), 'process': report['process'],
                      'map_summaries': [{'map': r['map'], 'graphs': r['publications'],
                          'states': [{k: s[k] for k in ('label', 'map_epoch', 'map_available', 'entity_count',
                                                      'lease_count', 'lease_read_count', 'snapshots_unchanged')}
                                     for s in r['states']]} for r in report['map_results']]}, indent=2))


if __name__ == '__main__':
    main()
