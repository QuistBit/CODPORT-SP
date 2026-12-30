"""Synthetic ABP1 storage attribution checks. No campaign or graphics needed."""
import csv
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/actor_benchmark'))
from storage_calls import PREFIX, TARGET, spans
from storage_report import summarize


def row(i, calls, units=0, repeated=0):
    return [i, calls] + [0] * 12 + [units, repeated]


def step(kind, tm, calls=6, repeat=4, blocked=1):
    return SimpleNamespace(rows={
        0: row(0, 6 if kind == 'scope' else 1, 6),
        1: row(1, calls, 0, repeat),
        2: row(2, 1, blocked)
    }, time=tm, frame=tm // 50)


def reject(profile, why):
    try:
        summarize(profile, 200, 300)
    except ValueError as ex:
        if why not in str(ex):
            raise
    else:
        raise AssertionError('missing failure for ' + why)


def run():
    code = ('int ' + TARGET + '(const void*,size_t);\n'
            'static int Read(void *v) {\n'
            '  /* ' + TARGET + '(ignored,1) */\n'
            '  return ' + TARGET + '(v,2) || ActorGoalPrivate(v,1);\n}\n')
    calls = [(m[2], owner, line) for kind, m, _, owner, line in spans(
        'game/probe.c', code, True) if kind == 'call']
    assert calls == [(TARGET, 'Read', 4), ('ActorGoalPrivate', 'Read', 4)]
    for kind in ('scope', 'work'):
        tag = PREFIX + 'ActorGoalPrivate__Read__g_test__L42i1'
        mock = SimpleNamespace(sites=[('Actor', TARGET, kind), ('Actor', tag, 'query'),
                                      ('Actor', 'ESP920_blocked', 'work')],
                               steps=[step(kind, 150), step(kind, 200), step(kind, 250)],
                               frames=[step(kind, 100)], tail={})
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / 'probe.csv'
            result = summarize(mock, 200, 250, csv_path=output)
            w = result['window']
            assert (w['ticks'], w['total'], w['repeats'], w['blocked']) == (2, 12, 8, 2)
            assert w['top_calls'][0]['origin'] == 'Read' and w['top_calls'][0]['line'] == 42
            with output.open(encoding='utf-8', newline='') as stream:
                rows = list(csv.DictReader(stream))
            assert len(rows) == 4 and [r['calls'] for r in rows] == ['6'] * 4
            assert rows[0]['site'] == '' and rows[1]['site'] == '1'
        mock.steps.append(step(kind, 250))
        reject(mock, 'multiple simulation')
        mock.steps.pop()
        mock.frames.append(step(kind, 0, 5))
        reject(mock, 'unattributed check')
        mock.frames.pop()
        mock.tail['extra'] = step(kind, 400, repeat=7)
        reject(mock, 'bad repeat count')
        mock.tail.clear()
        mock.steps[0] = step(kind, 100, blocked=7)
        reject(mock, 'bad number of blocked')
        mock.steps[0] = step(kind, 100, 5)
        reject(mock, 'unattributed check')
    print('GAME storage closure, attribution, out-of-window and tail refusals OK')


if __name__ == '__main__':
    run()
