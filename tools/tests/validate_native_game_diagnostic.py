"""Independent, metadata-only validation of owned live WOW64 diagnostics.

No process, sampler, compiler or GAME invocation. Negative checks mutate only
deep-copied records and enter the semantic/type/resolver checks directly, not
an outer file-hash guard. Original capture and resources are never modified.
"""
import argparse
import bisect
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[2]
PARENT = '73610916329bc2f6bd6a74c88006e552d4b25911'
SRC = '5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
GAME_SHA = '472ac3a71bdc44fac5ad53ec452584d525a13a5462b0425c7d768088b0b16860'
COUNTERS = {'suspend_attempts', 'successful_suspends', 'resume_attempts', 'successful_resumes'}
RESOLUTION = 'nearest preceding f-marked executable CODE map symbol; not function extent/source-line proof'
OWNER_FIELDS = {'pid', 'image', 'creation_time', 'creation_time100ns', 'creation_time_unit',
                'image_sha256', 'machine', 'python_bitness', 'ownership'}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: '+key)
        result[key] = value
    return result


def parse(text):
    def forbidden(value):
        raise ValueError('Nonfinite JSON constant: '+value)
    return json.loads(text, object_pairs_hook=unique, parse_constant=forbidden)


def load(path):
    return parse(Path(path).read_bytes())


def integer(value, low=0, high=(1 << 64)-1):
    return type(value) is int and low <= value <= high


def number(value, low=0, high=float('inf')):
    return type(value) in (int, float) and math.isfinite(value) and low <= value <= high


def same_path(a, b):
    return type(a) is str and type(b) is str and os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def pe_metadata(path):
    # Independent byte-offset parser; never calls sampler's PE/map resolver.
    b = Path(path).read_bytes()
    require(len(b) >= 64 and b[:2] == b'MZ', 'Native PE header')
    p = int.from_bytes(b[60:64], 'little')
    require(b[p:p+4] == b'PE\0\0' and int.from_bytes(b[p+4:p+6], 'little') == 0x14c,
            'PE32 machine i386')
    n = int.from_bytes(b[p+6:p+8], 'little'); size = int.from_bytes(b[p+20:p+22], 'little')
    optional = p+24
    require(int.from_bytes(b[optional:optional+2], 'little') == 0x10b and 0 < n <= 96,
            'PE32 optional-header/sections')
    base = int.from_bytes(b[optional+28:optional+32], 'little')
    image_size = int.from_bytes(b[optional+56:optional+60], 'little')
    sections = []
    for k in range(n):
        at = optional+size+40*k
        require(at+40 <= len(b), 'Truncated PE section')
        name = b[at:at+8].split(b'\0')[0].decode('ascii')
        virtual, rva, raw = struct.unpack_from('<III', b, at+8)
        flags = struct.unpack_from('<I', b, at+36)[0]
        if flags & 0x20000000 and flags & 0x20:
            sections.append({'name': name, 'start': rva, 'end': rva+max(virtual, raw)})
    require(sections, 'Executable CODE sections')
    return {'base': base, 'size': image_size, 'code': sections}


def code_section(pe, rva):
    return next((row for row in pe['code'] if row['start'] <= rva < row['end']), None)


def map_resolver(image, map_path, expected_map_sha):
    require(sha(image) == GAME_SHA and sha(map_path) == expected_map_sha, 'Pinned actual GAME image/MAP')
    pe = pe_metadata(image); text = Path(map_path).read_text(encoding='utf-8-sig')
    preferred = re.search(r'Preferred load address is\s+([0-9A-Fa-f]+)', text)
    require(preferred and int(preferred[1], 16) == pe['base'], 'Independent MAP/PE preferred base')
    table = {}
    for line in text.splitlines():
        fields = line.split()
        if len(fields) < 5 or not re.fullmatch(r'[0-9A-Fa-f]{4}:[0-9A-Fa-f]+', fields[0]):
            continue
        if not re.fullmatch(r'[0-9A-Fa-f]{8,16}', fields[2]) or 'f' not in fields[3:]:
            continue
        rva = int(fields[2], 16)-pe['base']; section = code_section(pe, rva)
        if section:
            owner = ' '.join(x for x in fields[3:] if x not in ('f', 'i'))
            table.setdefault(rva, set()).add((fields[1], owner, section['name']))
    require(table, 'Independent executable function symbol table')
    return {'pe': pe, 'table': table, 'rvas': sorted(table), 'map_sha256': expected_map_sha}


def _owner(row):
    require(type(row) is dict and set(row) == OWNER_FIELDS, 'Exact owner fields')
    require(integer(row['pid'], 1, (1 << 32)-1) and integer(row['creation_time'], 1)
            and row['creation_time'] == row['creation_time100ns']
            and row['creation_time_unit'] == 'Windows FILETIME 100ns'
            and type(row['image']) is str and type(row['image_sha256']) is str
            and re.fullmatch('[0-9a-f]{64}', row['image_sha256'])
            and type(row['machine']) is int and row['machine'] == 0x14c
            and type(row['python_bitness']) is int and row['python_bitness'] == 64
            and row['ownership'] == 'Exact live subprocess.Popen handle creation identity at bind',
            'Typed owned image/birth/architecture')


def _site(site, raw_address, kind, resolver, expected_game_path):
    require(type(site) is dict and integer(raw_address, 0, (1 << 32)-1), 'Typed frame address/site')
    wanted = raw_address if kind == 'eip' else raw_address-1 if raw_address else 0
    require(type(site.get('address')) is int and site['address'] == raw_address
            and site.get('kind') == kind and type(site.get('lookup_address')) is int
            and site['lookup_address'] == wanted and site.get('lookup_basis') == (
                'current EIP unchanged' if kind == 'eip' else 'return-address-minus-one callsite estimate'),
            'Current EIP versus explicit return callsite semantics')
    module = site.get('module')
    require(module is None or type(module) is str, 'Typed module name')
    if module is None:
        require(site.get('rva') is None and site.get('symbol') is None, 'Unresolved means unresolved')
        return False
    require(integer(site.get('module_base'), 1) and integer(site.get('module_size'), 1)
            and integer(site.get('rva')) and site['rva'] == wanted-site['module_base']
            and 0 <= site['rva'] < site['module_size']
            and site.get('module_snapshot_still_present') is True, 'Live module base/RVA extent')
    if module.casefold() != 'qagamex86.dll':
        return False
    require(same_path(site.get('module_path'), expected_game_path)
            and site['module_size'] == resolver['pe']['size']
            and site.get('image_sha256') == GAME_SHA
            and site.get('map_sha256') == resolver['map_sha256'], 'Actual GAME module/file/MAP binding')
    section = code_section(resolver['pe'], site['rva'])
    require(section is not None and site.get('executable_CODE') is True
            and site.get('resolution') == RESOLUTION, 'Executable CODE qualified resolution')
    index = bisect.bisect_right(resolver['rvas'], site['rva'])-1
    require(index >= 0, 'No predecessor function symbol')
    nearest = resolver['rvas'][index]
    aliases = {(name, owner, segment) for name, owner, segment in resolver['table'][nearest]
               if segment == section['name']}
    require(aliases and integer(site.get('symbol_rva')) and site['symbol_rva'] == nearest
            and integer(site.get('symbol_offset')) and site['symbol_offset'] == site['rva']-nearest
            and type(site.get('symbol')) is str and any(name == site['symbol'] for name, _, _ in aliases),
            'Independent nearest executable function RVA/name')
    actual = site.get('symbol_aliases')
    require(type(actual) is list and all(type(x) is dict and set(x) == {'symbol', 'rva', 'section', 'owner'}
            and x['rva'] == nearest and type(x['symbol']) is str and type(x['owner']) is str
            and type(x['section']) is str for x in actual), 'Typed map aliases')
    require(len(actual) == len(aliases) and {(x['symbol'], x['owner'], x['section']) for x in actual} == aliases,
            'Exact executable aliases/object owners')
    return True


def validate_records(report, bursts, resolver):
    """Semantic validator for in-memory copies; no outer file-SHA short circuit."""
    require(type(report) is dict and type(report.get('schema')) is int and report['schema'] == 1
            and report.get('status') == 'captured' and report.get('source_parent') == PARENT
            and report.get('production_src_tree') == SRC
            and all(report.get(k) is False for k in ('production_changed', 'performance_claim',
                'full_E0035_acceptance', 'graph_completion_claim'))
            and report.get('post_run_input_verification') is True, 'Diagnostic scope/source status')
    require(report.get('planned_bursts') == 3 and type(report['planned_bursts']) is int
            and report.get('samples_per_burst') == 5 and type(report['samples_per_burst']) is int
            and report.get('actual_context_samples') == 15 and type(report['actual_context_samples']) is int
            and type(bursts) is list and len(bursts) == 3 and len(report.get('bursts', [])) == 3
            and type(report.get('watchdog_seconds')) is int and report['watchdog_seconds'] == 240
            and type(report.get('burst_interval_seconds')) is int and report['burst_interval_seconds'] == 12,
            'Exact planned fifteen-context matrix')
    _owner(report['owner']); owner = report['owner']; process = report['process']
    require(type(process) is dict and type(process.get('pid')) is int and process['pid'] == owner['pid']
            and process.get('stop_reason') == 'diagnostic_capture_complete'
            and type(process.get('exit_code')) is int and process['exit_code'] == 1
            and number(process.get('wall_seconds'), 0, 240)
            and number(process.get('cpu_seconds')) and number(process.get('kernel_cpu_seconds'))
            and number(process.get('user_cpu_seconds'))
            and process['cpu_seconds'] == process['kernel_cpu_seconds']+process['user_cpu_seconds'],
            'Owned controlled diagnostic stop/accounting; not normal graph exit')
    phase = report['phase']; require(type(phase) is dict and phase.get('marker') == 'NGR_DIAG_GRAPH_START'
            and number(phase.get('observed_wall_seconds'), 0, process['wall_seconds']), 'Graph phase window')
    state = phase['state']; require(type(state) is dict and state.get('label') == 'training_before'
            and state.get('mapname') == 'training' and state.get('build_id') == report['build_id']
            and state.get('collection_ready') is True and type(state.get('lease_count')) is int
            and state['lease_count'] == 10 and state.get('snapshots_unchanged') is True, 'Actual pre-graph authority')
    game_path = str(Path(report['cwd'])/'qagamex86.dll')
    require(same_path(owner['image'], str(Path(report['cwd'])/'WolfSP.exe')), 'Owned isolated image path')
    previous_time = phase['observed_wall_seconds']; total_sites = 0; site_bursts = 0; pauses = []; bases = set(); tid = None
    for bi, packet in enumerate(bursts):
        require(type(packet) is dict and type(packet.get('schema')) is int and packet['schema'] == 1
                and packet.get('status') == 'sampled' and packet.get('balanced_suspends') is True
                and packet.get('all_threads_resumed') is True and type(packet.get('memory_writes')) is int
                and packet['memory_writes'] == 0 and packet.get('not_performance_acceptance') is True,
                'Only successfully balanced diagnostic packets')
        require({k: packet.get(k) for k in OWNER_FIELDS} == owner
                and all(type(packet[k]) is type(owner[k]) for k in OWNER_FIELDS), 'Exact per-burst owner/birth')
        require(packet.get('unwind_method') == 'bounded EBP chain; not full debugger unwind'
                and type(packet.get('counters')) is dict and set(packet['counters']) == COUNTERS
                and all(type(v) is int and v == 5 for v in packet['counters'].values())
                and type(packet.get('requested_sample_count')) is int and packet['requested_sample_count'] == 5
                and packet.get('max_pause_seconds') == .1 and type(packet['max_pause_seconds']) is float
                and type(packet.get('max_frame_read_bytes')) is int and packet['max_frame_read_bytes'] == 8,
                'Bounded requested context/read/resume matrix')
        require(type(packet.get('samples')) is list and len(packet['samples']) == 5, 'Five real contexts per burst')
        require(integer(packet.get('sampled_tid'), 1, (1 << 32)-1), 'Typed actual thread')
        tid = packet['sampled_tid'] if tid is None else tid
        require(packet['sampled_tid'] == tid, 'Same sampled live graph thread')
        times = packet.get('thread_times'); require(type(times) is list and times, 'Actual CPU-time thread ranking')
        for t in times:
            require(type(t) is dict and integer(t.get('tid'), 1, (1 << 32)-1)
                    and integer(t.get('creation_time'), owner['creation_time']) and type(t.get('exit_time')) is int and t['exit_time'] == 0
                    and integer(t.get('kernel_100ns')) and integer(t.get('user_100ns'))
                    and number(t.get('cpu_seconds')) and t['cpu_seconds'] == (t['kernel_100ns']+t['user_100ns'])/1e7,
                    'Typed actual thread owner/time record')
        require(times[0]['tid'] == tid and all(times[k]['cpu_seconds'] >= times[k+1]['cpu_seconds']
                for k in range(len(times)-1)), 'Ranked cumulative CPU selection, not asserted TID')
        descriptor = report['bursts'][bi]
        require(type(descriptor) is dict and set(descriptor) == {'path','sha256','bytes','observed_wall_seconds'}
                and type(descriptor['path']) is str and type(descriptor['sha256']) is str
                and re.fullmatch('[0-9a-f]{64}', descriptor['sha256']) and integer(descriptor['bytes'], 1), 'Typed raw burst descriptor')
        configured = packet.get('module_maps')
        require(type(configured) is list and len(configured) == 1 and configured[0].get('module','').casefold() == 'qagamex86.dll'
                and configured[0].get('map_sha256') == resolver['map_sha256']
                and configured[0].get('image_sha256') == GAME_SHA
                and integer(configured[0].get('function_symbol_count'),1)
                and integer(configured[0].get('enumeration_duplicates')), 'Bound configured GAME map metadata')
        stamp = descriptor['observed_wall_seconds']
        require(number(stamp, previous_time, process['wall_seconds'])
                and (bi == 0 or stamp-previous_time >= report['burst_interval_seconds']), 'Ordered graph sampling window')
        previous_time = stamp; found_sites = 0
        for ci, context in enumerate(packet['samples']):
            require(type(context) is dict and type(context.get('index')) is int and context['index'] == ci
                    and integer(context.get('eip'), 1, (1 << 32)-1)
                    and integer(context.get('esp'), 1, (1 << 32)-1) and integer(context.get('ebp'), 0, (1 << 32)-1)
                    and context.get('resumed') is True and type(context.get('prior_suspend_count')) is int
                    and context['prior_suspend_count'] == 0 and type(context.get('resume_return_count')) is int
                    and context['resume_return_count'] == 1 and number(context.get('pause_seconds'), 0, .1)
                    and 0 < context['pause_seconds'] < .1 and integer(context.get('context_flags'))
                    and context['context_flags'] & 0x10003 == 0x10003, 'Typed valid WOW64 control/pause/resume')
            pauses.append(context['pause_seconds']); frames = context.get('frames'); stack = context.get('stack')
            require(type(frames) is list and len(frames) <= 40 and type(stack) is list and len(stack) == len(frames)+1,
                    'Bounded frame-pointer chain/address correspondence')
            addresses = [(context['eip'], 'eip')]; last = None
            for frame in frames:
                require(type(frame) is dict and set(frame) == {'frame_pointer', 'return_address'}
                        and integer(frame['frame_pointer'], context['esp'], min((1 << 32)-1, context['esp']+16*1024*1024))
                        and not frame['frame_pointer'] & 3 and integer(frame['return_address'], 0, (1 << 32)-1)
                        and (last is None and frame['frame_pointer'] == context['ebp']
                             or last is not None and 0 < frame['frame_pointer']-last <= 1024*1024), 'Actual monotone EBP links')
                last = frame['frame_pointer']; addresses.append((frame['return_address'], 'return_address'))
            for site, (address, kind) in zip(stack, addresses):
                if _site(site, address, kind, resolver, game_path):
                    found_sites += 1; bases.add(site['module_base'])
        require(packet.get('last_pause_seconds') == packet['samples'][-1]['pause_seconds']
                and packet.get('last_suspend_return') == 0 and packet.get('last_resume_return') == 1,
                'Last-pause bookkeeping belongs to last context')
        require(type(packet.get('resolved_GAME_sites')) is int and packet['resolved_GAME_sites'] == found_sites,
                'Independent executable GAME-site recount')
        total_sites += found_sites; site_bursts += bool(found_sites)
    require(len(bases) == 1 and site_bursts >= 2 and type(report.get('resolved_GAME_sites')) is int
            and report['resolved_GAME_sites'] == total_sites, 'Live GAME base and multiple resolved bursts')
    return {'schema': 1, 'status': 'passed', 'diagnostic_only': True, 'full_E0035_acceptance': False,
            'graph_completion_claim': False, 'performance_claim': False, 'owner': owner,
            'bursts': 3, 'contexts': 15, 'successful_suspends': 15, 'successful_resumes': 15,
            'max_pause_seconds': max(pauses), 'resolved_GAME_sites': total_sites,
            'bursts_with_GAME_sites': site_bursts, 'actual_GAME_base': next(iter(bases)),
            'thread_id': tid, 'method': 'Exact owner/control/EBP-chain records; independent PE+f CODE MAP predecessor resolution, not source-line or CPU percentage'}


def _inputs(report_path, check_files):
    report_path = Path(report_path).resolve(); report = load(report_path)
    records = report['bursts']; bursts = [load(row['path']) for row in records]
    game = Path(report['cwd'])/'qagamex86.dll'
    map_path = ROOT/'build/native-game-runtime/iteration-0033/final/asan/observer.map'
    mapping = bursts[0]['module_maps']
    require(len(mapping) == 1 and mapping[0]['module'].casefold() == 'qagamex86.dll', 'Single configured GAME resolver')
    resolver = map_resolver(game, map_path, mapping[0]['map_sha256'])
    pins = [{'path': str(report_path), 'sha256': sha(report_path)},
            {'path': str(map_path), 'sha256': sha(map_path)}]
    if check_files:
        for row in records:
            require(sha(row['path']) == row['sha256'] and Path(row['path']).stat().st_size == row['bytes'], 'Raw burst bytes/SHA')
        for row in report['source_pins']:
            require(sha(row['path']) == row['sha256'], 'Diagnostic source changed')
        for row in report['runtime']:
            require(sha(row['source']) == row['sha256'] == sha(Path(report['cwd'])/row['name']), 'Runtime source/copy bytes')
        require(sha(report['console']['path']) == report['console']['sha256']
                and sha(report['config']['path']) == report['config']['sha256']
                and Path(report['config']['path']).read_text() == report['config']['text'], 'Console/config bytes')
        console = Path(report['console']['path']).read_text(encoding='utf-8')
        require(console.count('NGR_DIAG_GRAPH_START') == 1, 'One actual graph diagnostic marker')
        state_lines = [parse(line[len('NGR_OBSERVER_STATE '):]) for line in console.splitlines()
                       if line.startswith('NGR_OBSERVER_STATE ')]
        require(state_lines and state_lines[0] == report['phase']['state'], 'Actual raw pre-graph state')
        require(sha(report['fixture_report']['path']) == report['fixture_report']['sha256'], 'Guard-fixed fixture report')
        fixture = load(report['fixture_report']['path'])
        require(fixture['status'] == 'passed' and fixture['child']['exit_code'] == 0
                and fixture['architecture_child']['exit_code'] == 0 and len(fixture['negatives']) == 6
                and fixture['probe_hits'] == 10 and len(fixture['samples']['samples']) == 10, 'Actual finite fixture sanity')
        for row in fixture['negatives']:
            require(all(type(row['receipt']['counters'][k]) is int and row['receipt']['counters'][k] == 0
                        for k in COUNTERS), 'Six actual zero-suspension preflight refusals')
        faults = {row['name']: row['receipt'] for row in fixture['exception_faults']}
        require(set(faults) == {'fixture_context_preallocation_memory_error', 'fixture_frame_read_memory_error'}, 'Two declared exception faults')
        for name, expected in (('fixture_context_preallocation_memory_error', 0), ('fixture_frame_read_memory_error', 1)):
            row = faults[name]
            require(row['status'] == 'refused' and row['reason'] == name
                    and row['balanced_suspends'] is row['all_threads_resumed'] is True
                    and all(type(row['counters'][k]) is int and row['counters'][k] == expected for k in COUNTERS),
                    'Actual guarded preallocation/read exception cleanup')
        import run_wow64_sampling_test as fixture_harness
        require(fixture_harness.verify_inputs(Path(report['fixture_report']['path']).parent) == fixture['inputs'],
                'Actual fixture compiler/source/object provenance')
    pins += [{'path':row['source'],'sha256':row['sha256']} for row in report['runtime']]
    pins += [{'path':str(Path(report['cwd'])/row['name']),'sha256':row['sha256']} for row in report['runtime']]
    pins += records + report['source_pins'] + report['runtime'] + [report['fixture_report'], report['console'], report['config']]
    return report, bursts, resolver, [{'path': row['path'], 'sha256': sha(row['path'])}
        for row in pins if 'path' in row]


def validate_diagnostic(report_path, check_files=True):
    report, bursts, resolver, pins = _inputs(report_path, check_files)
    result = validate_records(report, bursts, resolver)
    return {**result, 'report_sha256': sha(report_path), 'file_pins': pins,
            'validator_sha256': sha(__file__)}


def run_negative_checks(report_path):
    report, bursts, resolver, pins = _inputs(report_path, True)
    positive = validate_records(report, bursts, resolver); cases = []
    def reject(name, edit):
        r, b = copy.deepcopy(report), copy.deepcopy(bursts)
        edit(r, b)
        try:
            validate_records(r, b, resolver)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
            cases.append({'name': name, 'rejected': True, 'error_type': type(error).__name__, 'reason': str(error)})
            return
        raise ValueError('Mutation unexpectedly accepted: '+name)
    for key in ('schema', 'actual_context_samples', 'planned_bursts', 'samples_per_burst'):
        reject('report_boolean_'+key, lambda r,b,k=key:r.__setitem__(k, True))
    for key in ('production_changed', 'performance_claim', 'full_E0035_acceptance', 'graph_completion_claim'):
        reject('forbidden_claim_'+key, lambda r,b,k=key:r.__setitem__(k, True))
    reject('owner_PID_mismatch', lambda r,b:b[0].__setitem__('pid', r['owner']['pid']+1))
    reject('owner_creation_mismatch', lambda r,b:b[0].__setitem__('creation_time', r['owner']['creation_time']+1))
    reject('owner_image_mismatch', lambda r,b:b[0].__setitem__('image', 'C:/wrong.exe'))
    reject('owner_architecture', lambda r,b:r['owner'].__setitem__('machine', 0x8664))
    reject('natural_exit_is_not_capture', lambda r,b:r['process'].__setitem__('stop_reason', 'natural_exit'))
    reject('wrong_exit', lambda r,b:r['process'].__setitem__('exit_code', 0))
    reject('CPU_accounting', lambda r,b:r['process'].__setitem__('cpu_seconds', 0))
    reject('missing_burst', lambda r,b:b.pop())
    reject('phase_after_capture', lambda r,b:r['phase'].__setitem__('observed_wall_seconds', r['process']['wall_seconds']+1))
    reject('burst_order', lambda r,b:r['bursts'].reverse())
    for key in COUNTERS:
        reject('counter_'+key, lambda r,b,k=key:b[0]['counters'].__setitem__(k, 4))
    reject('unbalanced', lambda r,b:b[0].__setitem__('balanced_suspends', False))
    reject('unresumed', lambda r,b:b[0].__setitem__('all_threads_resumed', False))
    reject('target_memory_write', lambda r,b:b[0].__setitem__('memory_writes', 1))
    reject('failed_packet', lambda r,b:b[0].__setitem__('status', 'refused'))
    reject('read_payload_extent', lambda r,b:b[0].__setitem__('max_frame_read_bytes', 4096))
    reject('foreign_TID', lambda r,b:b[0].__setitem__('sampled_tid', 0xfffffffe))
    reject('missing_context', lambda r,b:b[0]['samples'].pop())
    for key in ('eip', 'esp', 'ebp', 'index', 'context_flags', 'prior_suspend_count', 'resume_return_count'):
        reject('context_boolean_'+key, lambda r,b,k=key:b[0]['samples'][0].__setitem__(k, True))
    reject('zero_pause', lambda r,b:b[0]['samples'][0].__setitem__('pause_seconds', 0))
    reject('negative_pause', lambda r,b:b[0]['samples'][0].__setitem__('pause_seconds', -1))
    reject('pause_overrun', lambda r,b:b[0]['samples'][0].__setitem__('pause_seconds', .1))
    reject('context_not_resumed', lambda r,b:b[0]['samples'][0].__setitem__('resumed', False))
    reject('return_lookup_for_EIP', lambda r,b:b[0]['samples'][0]['stack'][0].__setitem__('lookup_address', b[0]['samples'][0]['eip']-1))
    reject('raw_words_are_not_unwind', lambda r,b:b[0].__setitem__('unwind_method', 'raw stack scan'))
    reject('broken_frame_address_count', lambda r,b:b[0]['samples'][0]['stack'].pop())
    game_index = next((ci,si) for ci,c in enumerate(bursts[0]['samples']) for si,s in enumerate(c['stack'])
                      if (s.get('module') or '').casefold() == 'qagamex86.dll')
    def game_site(b): return b[0]['samples'][game_index[0]]['stack'][game_index[1]]
    for name,key,value in (('false_RVA','rva',0),('false_base','module_base',0x10000000),
        ('false_symbol_offset','symbol_offset',-1),('DATA_symbol','symbol','__L_asan_gen'),
        ('not_CODE','executable_CODE',False),('exact_source_line_claim','resolution','exact source line'),
        ('stale_module','module_snapshot_still_present',False),('wrong_map','map_sha256','0'*64),
        ('wrong_GAME_image','image_sha256','0'*64)):
        reject(name,lambda r,b,k=key,v=value:game_site(b).__setitem__(k,v))
    for field in ('module_base','rva','symbol_rva','symbol_offset'):
        reject('site_boolean_'+field,lambda r,b,k=field:game_site(b).__setitem__(k,True))
    reject('alias_owner_forgery', lambda r,b:game_site(b)['symbol_aliases'][0].__setitem__('owner','forged.obj'))
    reject('site_count', lambda r,b:b[0].__setitem__('resolved_GAME_sites', 0))
    reject('total_site_count', lambda r,b:r.__setitem__('resolved_GAME_sites', 0))
    for text in ('{"a":1,"a":1}', '{"nested":{"a":1,"a":2}}', '{"a":NaN}'):
        try: parse(text)
        except ValueError as error: cases.append({'name':'wire_'+text,'rejected':True,'error_type':type(error).__name__,'reason':str(error)})
        else: raise ValueError('Invalid raw JSON accepted')
    require(len(cases) == len({row['name'] for row in cases}), 'Unique negative cases')
    require(all(sha(row['path']) == row['sha256'] for row in pins), 'Original capture/input bytes unchanged')
    return {'schema':1,'status':'passed','positive':positive,'negative_case_count':len(cases),'negative_cases':cases,
            'actual_file_mutations':False,'original_file_pins':pins,'input_restoration_required':False,
            'original_files_unchanged':True,'native_jobs_invoked':0,'validator_sha256':sha(__file__)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', required=True, type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--negative-checks', action='store_true')
    args = parser.parse_args()
    result = run_negative_checks(args.report) if args.negative_checks else validate_diagnostic(args.report)
    if args.output:
        require(not args.output.exists(), 'Refuse to replace a frozen validator output')
        args.output.write_text(json.dumps(result,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('negative_cases','original_file_pins','file_pins')},indent=2))


if __name__ == '__main__':
    main()
