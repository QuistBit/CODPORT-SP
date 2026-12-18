"""Proposed entry accounting only. Input events do not exist on E0660."""
from collections import defaultdict


def account(a43, events):
    """Call only after an A43 gate, epoch/interval binding and verified footer."""
    if not __debug__:
        raise RuntimeError('assertions required')
    assert len(events) <= 16384
    per = defaultdict(lambda: [0, 0, 0])
    tasks = defaultdict(set)
    k = 0
    for i, g in enumerate(a43['rows'], 1):
        early = g['early']
        subtotal = 0
        for ordinal in range(1, early['source_calls']+1):
            assert k < len(events)
            row = events[k]
            assert all(type(x) is int and 0 <= x < (1 << 32) for x in row)
            generation_index, call, mode, fn, pc, lo, hi, budget, delta = row
            assert (generation_index, call) == (i, ordinal)
            assert mode in (0, 1, 2) and (lo or hi)
            key = mode, fn, pc
            serial = lo + (hi << 32)
            tasks[key].add(serial)
            acc = per[key]
            acc[0] += 1
            acc[1] += budget
            acc[2] += delta
            subtotal += delta
            k += 1
        assert subtotal == early['source_ticks']
    assert k == len(events) == a43['total']['early']['source_calls']
    assert sum(x[2] for x in per.values()) == a43['total']['early']['source_ticks']
    return sorted([dict(mode=m, fn=f, pc=p, calls=v[0], budget=v[1], ticks=v[2],
                        task_serials=len(tasks[m, f, p]))
                   for (m, f, p), v in per.items()], key=lambda x: -x['ticks'])


if __name__ == '__main__':
    a = dict(rows=[dict(early=dict(source_calls=c, source_ticks=t))
                   for c, t in [(2, 15), (0, 0), (1, 10)]],
             total=dict(early=dict(source_calls=3, source_ticks=25)))
    x = [1, 1, 1, 14, 501, 6, 0, 7, 11]
    y = [1, 2, 1, 21, 605, 7, 0, 2, 4]
    z = [3, 1, 1, 14, 501, 6, 0, 8, 10]
    assert account(a, [x, y, z])[0] == dict(mode=1, fn=14, pc=501, calls=2, budget=15,
                                            ticks=21, task_serials=1)
    for bad in ([x, y], [x, x, z], [x, y, z, z], [y, x, z], [x, y, z[:-1]+[9]],
                [x, y, [2]+z[1:]], [x, y, z[:5]+[0, 0]+z[7:]]):
        try:
            account(a, bad)
        except AssertionError:
            continue
        raise AssertionError('unsafe match')
    print('Synthetic accounting passed. Seven corruptions rejected.')
