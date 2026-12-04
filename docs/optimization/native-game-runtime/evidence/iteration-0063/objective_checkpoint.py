"""One offline, numeric-only objective/goal checkpoint from a private port log.

No process access, authentication, input, cvar changes, game/client launches,
resource extraction, objective strings, or original/retail memory access.
Only complete log lines from the latest native Training epoch segment count.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

REPO = Path(__file__).resolve().parents[3]
PRIVATE = REPO/'build/native-campaign-runtime'
MAX_LOG_BYTES = 64*1024*1024
SOURCE_TREE = '0fe962e5eb7495f8727f177ddc42b0a228895658'
MODULES = {'qagamex86.dll': '6a3f24a1d45892c1acf75e1f6c77d7811cbbf740fc3735392e2b2a0a7d928c2c',
           'cgamex86.dll': 'efd5312a7020eddb4ebf38da11c2758fcaae379c8f0d9a27c0609a9915857263'}
FIRST_SLOT, SLOT_COUNT = 1647, 16
NATIVE = re.compile(rb'^\[Campaign R47E\] native map profile=([a-z0-9_]+) epoch=([0-9]+)\r?\n$')
COMPILED = re.compile(rb'^\[GSC R76\] program compiled before BSP allocation epoch=([0-9]+) id=([0-9]+)\r?\n$')
STARTED = re.compile(rb'^\[GSC R77\] started at game time ([0-9]+)ms\r?\n$')
CONFIG = re.compile(rb'^serverCommand:\s*([0-9]+)\s*:\s*cs\s+([0-9]+)\s+"(.*)"\r?\n$')
CONFIG_HEADER = re.compile(rb'^serverCommand:\s*([0-9]+)\s*:\s*cs\s+([0-9]+)(?:\s|$)')
FRAGMENT = re.compile(rb'^serverCommand:\s*([0-9]+)\s*:\s*bcs[012]\s+([0-9]+)(?:\s|$)')
COMPLETE = re.compile(rb'^serverCommand:\s*([0-9]+)\s*:\s*obj_complete(?:\s|$)')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def blob_pin(path, data):
    return {'path': str(Path(path).resolve()), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def file_pin(path):
    return blob_pin(path, Path(path).read_bytes())


def objective_numbers(payload):
    result = {'state': 0, 'state_key_present': False, 'record_empty': not payload,
              'org_key_present': False, 'origin_int3': None,
              'effective_has_origin': False,
              'target_entity': None, 'target_entity_observed': False}
    selected = {}
    if payload:
        need(payload.startswith(b'\\'), 'Noncanonical objective info record rejected')
        fields = payload[1:].split(b'\\')
        need(len(fields) % 2 == 0, 'Incomplete objective info record rejected')
        # Match Info_ValueForKey: first case-insensitive matching key wins.
        # Keep only admitted numeric keys. str and unknown fields are discarded.
        for key, value in zip(fields[::2], fields[1::2]):
            key = key.lower()
            if key in (b'state', b'org') and key not in selected:
                selected[key] = value
    if b'state' in selected:
        value = selected[b'state']
        need(re.fullmatch(rb'[0-5]', value) is not None, 'Invalid numeric objective state rejected')
        result['state'], result['state_key_present'] = int(value), True
    if b'org' in selected:
        value = selected[b'org']
        need(re.fullmatch(rb'-?(?:0|[1-9][0-9]*) -?(?:0|[1-9][0-9]*) -?(?:0|[1-9][0-9]*)', value) is not None,
             'Objective origin must be three canonical signed decimal int32 values')
        parts = value.split(b' ')
        need(all(len(part) <= 11 for part in parts), 'Objective origin int32 token too long')
        origin = [int(part) for part in parts]
        need(all(-2147483648 <= number <= 2147483647 for number in origin), 'Objective origin outside int32 range')
        need(all(str(number).encode('ascii') == part for number, part in zip(origin, parts)),
             'Noncanonical objective origin rejected')
        result['org_key_present'], result['origin_int3'] = True, origin
    result['effective_has_origin'] = result['state'] != 0 and result['origin_int3'] is not None
    return result


def extract(data):
    need(len(data) <= MAX_LOG_BYTES, 'Private log exceeds bounded collector size')
    end = data.rfind(b'\n')+1
    complete = data[:end]
    lines = complete.splitlines(keepends=True)
    marker = None
    ordinal = 0
    offset = 0
    for line_no, line in enumerate(lines, 1):
        match = NATIVE.fullmatch(line)
        if match:
            ordinal += 1
            marker = {'ordinal': ordinal, 'line': line_no, 'byte_offset': offset,
                      'epoch': int(match[2]), 'training': match[1] == b'training'}
        offset += len(line)
    result = {'complete_prefix_bytes': end, 'trailing_incomplete_bytes': len(data)-end,
              'trailing_fragment_ignored_explicitly': len(data) != end,
              'native_epoch_marker_found': marker is not None,
              'epoch': marker, 'events': [], 'latest_state': [None]*SLOT_COUNT,
              'latest_records': [None]*SLOT_COUNT,
              'completion_message_commands': [], 'session_id': None, 'started_game_time_ms': None,
              'individual_lookat_hits_measured': False, 'gameplay_acceptance_claim': False,
              'target_entity': None, 'target_entity_observed': False,
              'fragmented_objective_configstrings_supported': False}
    if marker is None:
        return result
    need(marker['training'] and marker['epoch'] > 0, 'Latest native epoch is not qualified Training')
    # CL_GetServerCommand logs before bcs assembly/rescan. SV emits the slot
    # in bcs0, bcs1 and bcs2. Refuse rather than carry a stale short CS record.
    fragment = FRAGMENT.match(data[end:])
    need(not fragment or not FIRST_SLOT <= int(fragment[2]) < FIRST_SLOT+SLOT_COUNT,
         'Fragmented objective configstring rejected; assembly is unsupported')
    previous_command = -1
    for line_no in range(marker['line'], len(lines)+1):
        line = lines[line_no-1]
        fragment = FRAGMENT.match(line)
        need(not fragment or not FIRST_SLOT <= int(fragment[2]) < FIRST_SLOT+SLOT_COUNT,
             'Fragmented objective configstring rejected; assembly is unsupported')
        match = COMPILED.fullmatch(line)
        if match:
            need(int(match[1]) == marker['epoch'], 'Compiled/native map epoch mismatch')
            need(result['session_id'] is None, 'Multiple compiled sessions inside one native epoch segment')
            result['session_id'] = int(match[2])
        match = STARTED.fullmatch(line)
        if match:
            need(result['started_game_time_ms'] is None, 'Multiple starts inside one native epoch segment')
            result['started_game_time_ms'] = int(match[1])
        match = CONFIG.fullmatch(line)
        header = CONFIG_HEADER.match(line)
        if header and FIRST_SLOT <= int(header[2]) < FIRST_SLOT+SLOT_COUNT:
            need(match is not None, 'Malformed complete objective configstring rejected')
        if match and FIRST_SLOT <= int(match[2]) < FIRST_SLOT+SLOT_COUNT:
            command, slot = int(match[1]), int(match[2])
            need(command > previous_command, 'Nonmonotonic objective commands in epoch segment')
            previous_command = command
            numbers = objective_numbers(match[3])
            index = slot-FIRST_SLOT
            result['events'].append({'line': line_no, 'command': command, 'slot': slot,
                                     'index': index, **numbers})
            # Each configstring is a full record, never a field delta.
            # A later record without org must discard any older origin.
            result['latest_state'][index] = numbers['state']
            result['latest_records'][index] = {'line': line_no, 'command': command,
                                                'slot': slot, 'index': index, **numbers}
        match = COMPLETE.match(line)
        if match:
            result['completion_message_commands'].append(int(match[1]))
    if result['events']:
        need(result['session_id'] is not None and result['started_game_time_ms'] is not None,
             'Objective commands lack compiled/running session markers')
    result['objective_1_latest_done'] = result['latest_state'][1] == 3
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    log, out = args.log.resolve(strict=True), args.out.resolve()
    need(log.is_relative_to(PRIVATE) and log.name == 'rtcwconsole.log', 'Private port console log required')
    need(out.is_relative_to(PRIVATE/'e0065') and not out.exists(), 'Fresh E0065 metadata output required')
    trial = log.parents[2]
    report_path = trial/'report.json'
    report_bytes = report_path.read_bytes()
    report = json.loads(report_bytes.decode('utf-8-sig'))
    need(report['case'] == 'port' and report['production_src_tree'] == SOURCE_TREE, 'Accepted port source binding required')
    need(report.get('status') in ('running', 'executed'), 'Qualified launcher owner report is not ready')
    need(log == Path(report['profile']).resolve()/'main/rtcwconsole.log'
         and Path(report['output']).resolve() == trial, 'Exact private launcher/log binding required')
    owner = report['owner']
    need(type(owner['pid']) is int and owner['pid'] > 0 and type(owner['creation_filetime']) is int,
         'Launcher-owned identity receipt required')
    image = Path(owner['image']).resolve()
    need(image == Path(report['command'][0]).resolve() and image.parent == trial/'runtime', 'Owned runtime image binding required')
    pins = []
    for name, expected in MODULES.items():
        rows = [row for row in report['runtime_copies'] if Path(row['path']).name.casefold() == name]
        need(len(rows) == 1 and rows[0]['sha256'] == expected, 'Accepted producer/consumer module receipt required')
        actual = file_pin(rows[0]['path'])
        need(all(actual[key] == rows[0][key] for key in ('path', 'bytes', 'sha256')), 'Actual producer/consumer file changed')
        pins.append(actual)
    need(log.stat().st_size <= MAX_LOG_BYTES, 'Private log exceeds bounded collector size')
    with log.open('rb') as stream:
        data = stream.read(MAX_LOG_BYTES+1)
    checkpoint = extract(data)
    result = {'schema': 1, 'experiment': 'E0065', 'log': blob_pin(log, data),
              'launcher_report': blob_pin(report_path, report_bytes), 'owner': owner,
              'launcher_report_status': report['status'],
              'producer_consumer_files': pins, 'collector': file_pin(__file__),
              'first_slot': FIRST_SLOT, 'slot_count': SLOT_COUNT, 'checkpoint': checkpoint,
              'read_only': True, 'process_access': False, 'source_or_cvar_changes': False,
              'strings_resources_or_payloads_exported': False, 'atomic_snapshot_claim': False,
              'epoch_binding_from_ordered_log_markers_only': True}
    encoded = json.dumps(result, indent=2, allow_nan=False)+'\n'
    with out.open('x', encoding='utf-8') as stream:
        stream.write(encoded)
    print(json.dumps({'events': len(checkpoint['events']),
                      'native_epoch_marker_found': checkpoint['native_epoch_marker_found'],
                      'objective_1_latest_done': checkpoint.get('objective_1_latest_done', False),
                      'out': str(out), 'process_access': False}))


if __name__ == '__main__':
    main()
