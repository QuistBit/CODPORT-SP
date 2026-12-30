"""Reproduce the already-run E0065 numeric oracle checks, offline only."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy

REPO = Path(__file__).resolve().parents[3]
PRIVATE = REPO/'build/native-campaign-runtime/e0065'
COLLECTOR = PRIVATE/'objective_checkpoint.py'
BASE = (b'[Campaign R47E] native map profile=training epoch=1\n'
        b'[GSC R76] program compiled before BSP allocation epoch=1 id=1\n'
        b'[GSC R77] started at game time 750ms\n')


def pin(path):
    data = Path(path).read_bytes()
    return {'path': str(Path(path).resolve()), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def cs(number, payload):
    return b'serverCommand: '+str(number).encode()+b' : cs 1649 "'+payload+b'"\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    assert out.is_relative_to(PRIVATE) and not out.exists()
    module = runpy.run_path(str(COLLECTOR))
    parse, extract = module['objective_numbers'], module['extract']
    rows = []

    def check(name, condition):
        assert condition, name
        rows.append({'case': name, 'passed': True})

    def refused(name, data, function=parse):
        try:
            function(data)
        except ValueError:
            rows.append({'case': name, 'passed': True, 'refused': True})
        else:
            raise AssertionError(name)

    check('repo-parent-resolution', COLLECTOR.parents[3] == REPO)
    check('no-epoch-unobserved', extract(b'')['latest_records'] == [None]*16)
    record = cs(1, b'\\state\\4\\org\\1 -2 3\\str\\AUTHORED_PAYLOAD_NOT_FOR_EXPORT')
    result = extract(BASE+record+cs(2, b'\\state\\4'))
    check('full-record-no-retention', result['latest_records'][2]['origin_int3'] is None
          and not result['latest_records'][2]['org_key_present'])
    check('payload-not-exported', 'AUTHORED_PAYLOAD_NOT_FOR_EXPORT' not in str(result))
    result = extract(BASE+record+BASE+cs(1, b'\\state\\4'))
    check('repeated-epoch-segmentation', result['epoch']['ordinal'] == 2
          and len(result['events']) == 1 and result['latest_records'][2]['origin_int3'] is None)
    result = parse(b'\\state\\4\\org\\0 0 0')
    check('explicit-zero-observed', result['origin_int3'] == [0, 0, 0] and result['effective_has_origin'])
    result = parse(b'\\state\\0\\org\\1 2 3')
    check('state-zero-effective-origin-cleared', result['origin_int3'] == [1, 2, 3]
          and not result['effective_has_origin'])
    result = parse(b'\\STATE\\4\\state\\3\\ORG\\1 2 3\\org\\9 8 7')
    check('first-case-insensitive-keys', result['state'] == 4 and result['origin_int3'] == [1, 2, 3])
    check('empty-record', parse(b'')['record_empty'] and parse(b'')['origin_int3'] is None)
    check('observed-no-origin', parse(b'\\state\\4')['origin_int3'] is None)
    check('int32-boundaries', parse(b'\\state\\4\\org\\-2147483648 0 2147483647')['effective_has_origin'])
    invalid = [b'1 2', b'1 2 3 4', b'1.0 2 3', b'NaN 2 3', b'1e2 2 3',
               b'2147483648 2 3', b'-2147483649 2 3', b'+1 2 3', b'-0 2 3',
               b'01 2 3', b'', b'9'*10000+b' 2 3']
    for index, value in enumerate(invalid):
        refused('invalid-origin-'+str(index+1), b'\\state\\4\\org\\'+value)
    refused('incomplete-info-pair', b'\\state\\4\\org')
    for kind in (b'bcs0', b'bcs1', b'bcs2'):
        for ending, label in ((b'\n', 'complete'), (b'', 'tail')):
            fragment = b'serverCommand: 2 : '+kind+b' 1649 "AUTHORED_FRAGMENT"'+ending
            refused('objective-fragment-'+kind.decode()+'-'+label, BASE+record+fragment, extract)
    check('nonobjective-fragment-ignored', extract(BASE+record+b'serverCommand: 2 : bcs0 2048 "AUTHORED_OTHER"\n')['latest_records'][2]['origin_int3'] == [1, -2, 3])
    check('old-epoch-fragment-excluded', extract(BASE+b'serverCommand: 2 : bcs0 1649 "AUTHORED_OLD"\n'+BASE+record)['epoch']['ordinal'] == 2)
    refused('malformed-complete-objective', BASE+record+b'serverCommand: 2 : cs 1649 missing_quote\n', extract)
    actual_inputs = []
    for trial, expected in (('e0063-port-look', [4043, -4450, -70]),
                            ('e0064-port', [4387, -4816, -70])):
        path = REPO/'build/native-campaign-runtime'/trial/'profile/main/rtcwconsole.log'
        before = pin(path)
        check('prior-actual-'+trial, extract(path.read_bytes())['latest_records'][2]['origin_int3'] == expected)
        assert pin(path) == before
        actual_inputs.append(before)
    result = {'schema': 1, 'experiment': 'E0065', 'passed': True,
              'scope': 'Reproduction of previously run numeric parser/oracle cases only',
              'collector': pin(COLLECTOR), 'check_source': pin(__file__),
              'prior_private_log_inputs': actual_inputs, 'cases': rows,
              'no_authentication_gui_game_process_access_source_or_cvar_changes': True,
              'strings_resources_or_payloads_exported': False}
    with out.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'passed': True, 'cases': len(rows), 'out': str(out)}))


if __name__ == '__main__':
    main()
