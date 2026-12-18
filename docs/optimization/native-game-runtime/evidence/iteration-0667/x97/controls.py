"""Exercise X94 parsing and X97 deltas using in-memory examples only."""
from contextlib import redirect_stdout
import io
import json
from delta import compare, emit, x94, require

window = (950, 2000)


def sample(slot=3, gen=7, t=1000, dt=50, wakes=(2, 0), replace=True, extra=False, look=False):
    lines = []
    def add(clip, now):
        lines.extend([f'[Foley private] original scripted init returned slot={slot} gen={gen} ordinal={clip} admitted=1 argc=4',
                      f'[Foley start] entered GAME at tick={now}'])
        if look:
            lines.append('[Foley start] owned Look bindings 4 2040 2059')
        lines.append(f'[Foley start] committed normal body actor={slot} clip={clip} tick={now} goal=1 token={clip+1}')
    add(5, t)
    for w in wakes:
        lines.append(f'[Foley note] owner={slot}/{gen} tick={t+dt} ordinal=5 event=single anim payload=end accepted=1 woken={w} error=')
    markers = []
    if replace:
        markers.append((slot, gen, t+100, 5, 6))
        lines.append(f'[Training gesture replacement] owner={slot}/{gen} now={t+100} old=5 next=6 op=1 state=9')
    add(6, t+100)
    if extra:
        add(7, 2050)
    return x94['join'](lines), markers


def combine(*samples):
    return tuple([v for s in samples for v in s[0][i]] for i in range(2)), [m for s in samples for m in s[1]]


def check(left, right, rc=1, wb=window):
    report = compare(left[0], right[0], window, wb, left[1], right[1])
    out = io.StringIO()
    with redirect_stdout(out):
        require(emit(report) == rc, 'exit')
    require(json.loads(out.getvalue())['exact'] == (rc == 0), 'JSON verdict')
    return report


a = sample()
check(a, a, 0)
for variant in (sample(gen=8), sample(slot=8), sample(t=1100)):
    require(check(a, variant)['x94_signature_equal'], 'same signatures')
for variant in (sample(wakes=(0, 2)), sample(dt=75), sample(wakes=()), sample(wakes=(2,)),
                sample(wakes=(3, 0)), sample(replace=False), sample(look=True)):
    require(not check(a, variant)['x94_signature_equal'], 'different signatures')
# Same commits and same X94 replacement multiset but different initiating owner.
x = combine(sample(), sample(slot=4, replace=False))
y = combine(sample(replace=False), sample(slot=4))
r = check(x, y)
require(r['x94_rows_and_changes_equal'] and r['by_owner_replacements']['before'], 'replacement attribution')
require(check(a, sample(dt=100))['old_end_at_replacement'] == [[False], [True]], 'end on same tick')
require(check(a, a, wb=(950, 2200))['duration_ms'] == [1050, 1250], 'duration')
require(check(a, sample(extra=True), wb=(950, 2200))['starts_from_earliest_stop'] == [0, 1], 'tail')
for other, span in [(sample(extra=True), window), ((a[0], []), window),
                    ((a[0], [(4, 7, 1100, 5, 6)]), window), (a, (950, 950))]:
    try:
        check(a, other, wb=span)
    except ValueError:
        continue
    raise ValueError('incomplete attribution accepted')
print('exact 1, mismatch 14, malformed 4')
