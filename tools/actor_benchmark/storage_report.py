"""Attribute protected-memory checks to their callers in an ABP1 profile."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import report
from storage_calls import PREFIX, TARGET, check


def table(profile):
    """Use only the labels in the capture, even when the checkout has changed."""
    heads = [(n, kind) for n, (_, label, kind) in enumerate(profile.sites)
             if label == TARGET]
    denied = [n for n, (_, label, kind) in enumerate(profile.sites)
              if label == 'ESP920_blocked' and kind == 'work']
    check(len(heads) == 1 and heads[0][1] in ('scope', 'work'), 'invalid total counter')
    check(len(denied) == 1, 'invalid protected range counter')
    rows = {}
    seen = set()
    for i, (_, label, kind) in enumerate(profile.sites):
        if not label.startswith(PREFIX):
            continue
        check(kind == 'query' and label not in seen, 'invalid or duplicate query site')
        seen.add(label)
        leaf, caller, stem, location = label[len(PREFIX):].split('__')
        line, ordinal = map(int, location.removeprefix('L').split('i'))
        check(leaf and caller and stem and line > 0 and ordinal > 0 and location.startswith('L'),
              'invalid site descriptor')
        rows[i] = dict(origin=caller, guard=leaf, unit=stem, line=line, ordinal=ordinal)
    check(rows, 'no attributed storage calls')
    return heads[0], rows, denied[0]


def segment(sample, t):
    (head, kind), sites, denied = t
    observed = {}
    for i, data in sample.rows.items():
        if i not in sites:
            continue
        check(0 <= data[15] <= data[1], f'bad repeat count for {i}')
        observed[i] = (data[1], data[15])
    total = sum(x for x, _ in observed.values())
    oracle = sample.rows[head][14 if kind == 'work' else 1] if head in sample.rows else 0
    check(oracle == total, f'unattributed check at frame {sample.frame}, time {sample.time}: {total} != {oracle}')
    blocked = sample.rows[denied][14] if denied in sample.rows else 0
    check(0 <= blocked <= total, 'bad number of blocked ranges')
    return total, blocked, observed


def observations(profile, t, lo, hi):
    # A missing site in a different time window still invalidates attribution.
    for sample in profile.frames:
        segment(sample, t)
    for sample in profile.tail.values():
        segment(sample, t)
    bytime = {}
    for sample in profile.steps:
        row = segment(sample, t)
        if (lo is None or sample.time >= lo) and (hi is None or sample.time <= hi):
            check(sample.time not in bytime, 'multiple simulation ticks share a timestamp')
            bytime[sample.time] = row
    check(bytime, 'no matching completed steps')
    return bytime


def aggregate(samples, sites, limit):
    calls, repeated, peak = Counter(), Counter(), Counter()
    guards = Counter()
    blocked = 0
    for volume, denied, computed in samples.values():
        blocked += denied
        for site, (x, y) in computed.items():
            calls[site] += x
            repeated[site] += y
            peak[site] = max(peak[site], x)
            guards[sites[site]['guard']] += x
    total = sum(calls.values())

    def make(site):
        x, y = calls[site], repeated[site]
        return dict(**sites[site], site=site, calls=x, repeats=y,
                    share=round(x / max(1, total), 6),
                    repeat_rate=round(y / max(1, x), 6), max_calls_tick=peak[site])

    return dict(first=min(samples), last=max(samples), ticks=len(samples), total=total,
                repeats=sum(repeated.values()), blocked=blocked,
                guards=dict(guards.most_common()),
                top_calls=[make(i) for i, _ in calls.most_common(limit)],
                top_repeats=[make(i) for i, n in repeated.most_common(limit) if n])


def summarize(profile, lo=None, hi=None, peaks=(), limit=10, csv_path=None):
    check(limit > 0, 'non-positive caller limit')
    t = table(profile)
    bytime = observations(profile, t, lo, hi)
    maxima = sorted(bytime, key=lambda tm: -bytime[tm][0])[:3]
    if csv_path:
        with Path(csv_path).open('x', encoding='utf-8', newline='') as stream:
            out = csv.writer(stream, lineterminator='\n')
            out.writerow(['time_ms', 'calls', 'repeats', 'blocked', 'site', 'origin',
                          'guard', 'unit', 'line', 'ordinal'])
            for tm, (amount, blocked, rows) in sorted(bytime.items()):
                out.writerow([tm, amount, sum(n for _, n in rows.values()), blocked, '', '', '', '', '', ''])
                for site, (calls, repeats) in sorted(rows.items()):
                    if calls:
                        row = t[1][site]
                        out.writerow([tm, calls, repeats, '', site, row['origin'], row['guard'],
                                      row['unit'], row['line'], row['ordinal']])
    return dict(conserved=True, scope_sites=len(t[1]), oracle=t[0][1],
                definition='Repeated address, size, decision and context at the same site, '
                           'operand and simulation tick. Equality does not justify reuse.',
                window=aggregate(bytime, t[1], limit), peak_volume_ticks=maxima,
                details=[aggregate({tm: bytime[tm]}, t[1], limit)
                         for tm in dict.fromkeys((*peaks, *maxima)) if tm in bytime])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace', type=Path)
    parser.add_argument('--lo', type=int, help='First tick in ms (inclusive)')
    parser.add_argument('--hi', type=int, help='Last tick in ms (inclusive)')
    parser.add_argument('--peaks', type=int, nargs='*', default=[])
    parser.add_argument('--limit', type=int, default=10)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--csv', type=Path, help='One total row per tick, then its active sites')
    a = parser.parse_args()
    if a.out and a.out.exists():
        parser.error('choose an unused JSON output path')
    if a.csv and a.out and a.csv.resolve() == a.out.resolve():
        parser.error('use different paths for JSON and CSV')
    data = summarize(report.Profile(a.trace), a.lo, a.hi, a.peaks, a.limit, a.csv)
    if a.out:
        with a.out.open('x', encoding='utf-8') as stream:
            json.dump(data, stream, indent=2)
            stream.write('\n')
    for item in [data['window'], *data['details']]:
        print(item['first'], item['last'], 'calls', item['total'], 'repeats', item['repeats'],
              'blocked', item['blocked'])
        for row in item['top_calls']:
            print(f"{row['calls']:8d} {row['repeats']:8d} {row['share']:7.2%} "
                  f"{row['origin']:<34s} {row['guard']:<28s} {row['unit']}:{row['line']}i{row['ordinal']}")


if __name__ == '__main__':
    main()
