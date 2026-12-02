"""Separate actor self-time by measured scope and recover the actual Training ladder interval.

Accept a standard frame-profile console log or one from prepare_actor_audit.py.
Each GSC_TICK closes one logical tick. ACTOR_AUDIT slices with the same time
are accumulated once. Times are wall-clock milliseconds spent doing server work.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
import math
from pathlib import Path
import re
import statistics

from prepare_actor_audit import SCOPES


def time_fields(line):
    return {key: int(value) for key, value in re.findall(r'(\w+)=(-?\d+)', line)}


def read_log(path):
    bounds = {}
    ladder = defaultdict(dict)
    pending = []
    windows = []
    samples = {}
    calibration = None
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if re.fullmatch(r'z:\s+here\.\s*', line):
                pending.append(('marker', 'start'))
            elif re.fullmatch(r'z:\s+got2carbine\s*', line):
                pending.append(('marker', 'end'))
            elif match := re.match(r'\[(\w+) ladder\] (?:grounded )?owner=\d+/\d+ (?:frame=(428) |assignment=(21|23) )', line):
                pending.append((match[1], match[2] or match[3]))
            elif line.startswith('[GSC_TICK] map=training active=1 '):
                tick = time_fields(line)['time']
                for owner, event in pending:
                    if owner == 'marker':
                        bounds[event] = tick
                    else:
                        ladder[owner][event] = tick
                pending.clear()
            elif line.startswith('[OPT_FRAME] stage=actors '):
                windows.append(time_fields(line))
            elif line.startswith('[ACTOR_AUDIT_CAL]'):
                cal = time_fields(line)
                calibration = 1000 * cal['ticks'] / cal['hz'] / cal['transitions']
            elif line.startswith('[ACTOR_AUDIT]'):
                header, sep, values = line.partition(' buckets ')
                fields = time_fields(header)
                elapsed = [int(value) for value in values.split()]
                root_difference = abs(sum(elapsed) - fields['total'])
                if (not sep or fields['closed'] or len(elapsed) != len(SCOPES)
                        or min(elapsed) < 0 or root_difference or fields['hz'] <= 0):
                    raise ValueError(f'incomplete or overlapping actor intervals: {line.strip()}')
                item = samples.setdefault(fields['tick'], [0, 0, [0.] * len(SCOPES), 0., 0])
                item[0] += 1
                item[1] += fields['changes']
                item[3] += 1000 * fields['total'] / fields['hz']
                item[4] = max(item[4], root_difference)
                for i, raw in enumerate(elapsed):
                    item[2][i] += 1000 * raw / fields['hz']
    if bounds.keys() != {'start', 'end'} or bounds['start'] >= bounds['end']:
        raise ValueError('missing or invalid briefing or second M1 marker')
    if ladder:
        shapes = {tuple(sorted(row)) for row in ladder.values()}
        if len(ladder) != 7 or shapes not in ({('21','23','428')}, {('21','23')}):
            raise ValueError('incomplete course ladder landmarks')
    return bounds, ladder, windows, samples, calibration


def extract_log(path, dest):
    """Save the original counter rows and ticks closing the two script/ladder markers."""
    bounds, _, _, _, _ = read_log(path)
    wait_for_tick = False
    with path.open('rb') as source, dest.open('xb') as target:
        with gzip.GzipFile(fileobj=target, filename='', mode='wb', mtime=0) as output:
            for line in source:
                if (re.fullmatch(rb'z:\s+(?:here\.|got2carbine)\s*', line)
                    or re.match(rb'\[\w+ ladder\] (?:grounded )?owner=\d+/\d+ (?:frame=428 |assignment=(?:21|23) )', line)):
                    output.write(line)
                    wait_for_tick = True
                elif wait_for_tick and line.startswith(b'[GSC_TICK] map=training active=1 '):
                    output.write(line)
                    wait_for_tick = False
                elif line.startswith(b'[ACTOR_AUDIT_CAL]'):
                    output.write(line)
                elif line.startswith((b'[OPT_FRAME] stage=actors ', b'[ACTOR_AUDIT]')):
                    field = re.search(rb'(?:first|tick)=(\d+)', line)
                    if field and bounds['start'] <= int(field[1]) <= bounds['end']:
                        output.write(line)


def summarize(windows, samples, begin, end, show_partition=False):
    rows = [w for w in windows if begin <= w['first'] and w['last'] < end]
    if not rows or any(w['failed'] or w['ticks'] <= 0 for w in rows):
        raise ValueError(f'missing or failed complete actor windows in [{begin},{end})')
    count = sum(w['ticks'] for w in rows)
    max_row = max(rows, key=lambda w: w['max_tick_ticks'] / w['hz'])
    result = {
        'bounds_half_open': [begin,end],
        'profile_ticks': count,
        'inclusive_mean_ms': sum(1000*w['sum_ticks']/w['hz'] for w in rows)/count,
        'inclusive_max_ms': 1000*max_row['max_tick_ticks']/max_row['hz'],
        'max_window': [max_row['first'], max_row['last']],
    }
    if samples:
        ticks = sorted(t for t in samples if begin <= t < end)
        if not ticks:
            raise ValueError('missing sampled actor ticks')
        total = {t: sum(samples[t][2]) for t in ticks}
        peak_tick = max(ticks, key=total.get)
        by_cost = sorted(ticks, key=total.get, reverse=True)
        peak_set = by_cost[:math.ceil(len(ticks)*0.05)]
        in_windows = {t for w in rows for t in range(w['first'],w['last']+1,50)}
        selected = in_windows.intersection(ticks)
        if len(in_windows) != count or not selected or len(selected) >= count:
            raise ValueError('overlapping or incomplete profiler windows')
        def means(group):
            return {
                name: statistics.fmean(samples[t][2][i] for t in group)
                for i,name in enumerate(SCOPES)
            }
        result.update({
            'sample_ticks': len(ticks),
            'sample_slices': sum(samples[t][0] for t in ticks),
            'mean_transitions': statistics.fmean(samples[t][1] for t in ticks),
            'unsampled_approx_mean_ms': (
                result['inclusive_mean_ms']*count-sum(total[t] for t in selected)
            )/(count-len(selected)),
            'sample_mean_ms': statistics.fmean(total.values()),
            'sample_p95_ms': sorted(total.values())[math.ceil(.95*len(ticks))-1],
            'sample_max_tick': peak_tick,
            'sample_max_ms': total[peak_tick],
            'mean_self_ms': means(ticks),
            'slowest_five_percent_count': len(peak_set),
            'slowest_five_percent_mean_self_ms': means(peak_set),
            'peak_tick_self_ms': means([peak_tick]),
        })
        if show_partition:
            # read_log checked sum(bucket_ticks) == the independently timed root
            # interval for every raw QPC slice, before converting to milliseconds.
            root_mean = statistics.fmean(samples[t][3] for t in ticks)
            self_times = result['mean_self_ms']
            result['partition'] = {
                'validated_slices': result['sample_slices'],
                'max_abs_root_minus_sum_qpc_ticks': max(samples[t][4] for t in ticks),
                'mean_timed_root_ms': root_mean,
                'mean_sum_self_ms': math.fsum(self_times.values()),
                'unclassified_ms': self_times['other'],
                'unclassified_share': self_times['other'] / root_mean if root_mean else None,
            }
    return result


def analyze(path, show_partition=False):
    bounds, ladder, windows, samples, calibration = read_log(path)
    result = {'route': summarize(windows,samples,bounds['start'],bounds['end'],show_partition)}
    if ladder and all('428' in row for row in ladder.values()):
        first = min(row['428'] for row in ladder.values())
        last = max(row['23'] for row in ladder.values())
        occupancy = Counter(sum(row['428'] <= t <= row['23'] for row in ladder.values())
                            for t in range(first,last+1,50))
        result.update({'owners': ladder, 'ladder': summarize(windows,samples,first,last+1,show_partition),
                       'ladder_occupancy_ticks': occupancy})
    elif ladder:
        result['owners'] = ladder
    if samples:
        if calibration is None: raise ValueError('missing empty scope calibration')
        result['calibration_ms_per_transition'] = calibration
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('--extract', type=Path, help='also write a new compact .gz evidence file')
    parser.add_argument('--partition', action='store_true', help='report validated self-time closure and unclassified share')
    options = parser.parse_args()
    if options.extract is not None:
        extract_log(options.log, options.extract)
    print(json.dumps(analyze(options.log, options.partition), indent=2, ensure_ascii=False))
