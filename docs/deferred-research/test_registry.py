"""Локальные проверки без изменения рабочих документов и без сети."""
import copy
import importlib.util
from pathlib import Path
import tempfile

base = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('deferred_research', base/'manage.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

data = m.load(base/'REGISTRY.json')
cov = m.load(base/'COVERAGE.json')
rd = m.load(m.RD)
m.validate(data, cov, rd)
negative = []


def reject(label, fn):
    try:
        fn()
    except (ValueError, KeyError, TypeError):
        negative.append(label)
        return
    raise RuntimeError('Не отклонено ' + label)


def changed(key, field, value):
    d = copy.deepcopy(data)
    d['cases'][key][field] = value
    m.validate(d, cov, rd, verify_git=False)


def review_controls():
    def invalid(label, update):
        modified = copy.deepcopy(data)
        update(modified['reviews'])
        reject(label, lambda: m.check_returns(modified, []))
    invalid('repeat review', lambda r: r.append(r[0]))
    invalid('review scope', lambda r: r[0].update(scope='campaign'))
    invalid('review status', lambda r: r[0].update(changes_status=True))
    invalid('review case', lambda r: r[0]['cases'].pop('M69'))
    invalid('review revision', lambda r: r[0].update(base='0'*40))
    invalid('review proof', lambda r: r[0]['evidence'].update(sha256='f'*64))
    invalid('review local', lambda r: r[0]['report'].update(kind='local'))
    invalid('review record', lambda r: r[0]['verification'].update(sha256='f'*64))
    invalid('review row', lambda r: r[0]['cases']['X59'].update(line=1))
    invalid('review condition', lambda r: r[0]['cases']['M50'].update(remaining='OK'))
    invalid('review queue', lambda r: r[0].update(queue='docs/coordination/AGENTS.md'))


def test():
    review_controls()
    reference = data['cases']['X59']
    reject('unknown system', lambda: changed('X59', 'systems', ['xyz']))
    reject('orphan status', lambda: changed('X59', 'status', 'EXTERNAL_REVIEW'))
    reject('unsupported reason', lambda: changed('X59', 'cause', 'UNKNOWN'))
    reject('private path', lambda: changed('X59', 'title', 'D:/private/name'))
    reject('unexpected link', lambda: changed('X59', 'goal', '[x](file)'))
    reject('missing proof', lambda: changed('M50', 'evidence', []))
    reject('directory traversal', lambda: m.path_ok('docs/../outside.txt'))
    reject('failed code', lambda: changed('M50', 'checkpoints', [dict(reference['checkpoints'][0], exit_code=17)]))
    reject('broken link', lambda: m.verify_links({'T.md': '[x](../absent-abc-def-123.md)'}, rd))
    reject('duplicate notification', lambda: changed('M69', 'event', dict(reference['event'], id='M69', owner='motion')))
    bad = dict(reference['sources'][0], line=999999)
    reject('wrong line', lambda: m.check_public([bad]))
    reject('hash', lambda: m.check_public([dict(bad, line=1, sha256='f'*64)]))
    reject('unpublished commit', lambda: m.check_public([dict(bad, commit='a'*40)]))
    r = copy.deepcopy(rd)
    r['systems']['vm']['status'] = 'COMPLETE'
    opened = copy.deepcopy(data)
    opened['cases']['X59']['status'] = 'INTERRUPTED'
    reject('open dependency', lambda: m.sync_ready(opened, r))
    q = dict(id='TEST99', action='INVENTORY', date='2026-12-19', status='DEFERRED',
             case=dict(copy.deepcopy(reference), id='TEST99', status='DEFERRED', cause='UNKNOWN',
                       reason='UNKNOWN', event=dict(reference['event'], id='TEST99', attribution='UNKNOWN')))
    d = copy.deepcopy(data)
    m.absorb(d, q)
    m.absorb(d, q)
    m.need(len(d['cases']) == len(data['cases']) + 1 and len(d['events']) == len(data['events']) + 1, 'Повтор')
    reject('conflicting id', lambda: m.absorb(d, dict(q, case=dict(q['case'], title='Другое'))))
    source = next(p for p in reference['evidence'] if p['kind'] == 'public')
    e = dict(id='TEST99', action='STATUS', previous='DEFERRED', status='EXTERNAL_REVIEW',
             date='2026-12-19', summary='Синтетическое решение, только тест', decision='lead', receipt=source)
    reject('user control', lambda: m.absorb(d, e))
    m.absorb(d, dict(e, decision='user'))
    reject('no integration', lambda: m.absorb(d, dict(e, previous='EXTERNAL_REVIEW', status='RESOLVED')))
    reject('no queue', lambda: m.absorb(d, dict(e, previous='EXTERNAL_REVIEW', status='READY_FOR_INTEGRATION')))
    m.validate(d, cov, rd, verify_git=False)
    before = copy.deepcopy(rd)
    new = m.sync_ready(d, rd)
    m.need(rd == before and m.sync_ready(d, new) == new, 'Синхронизация')
    for key in new['systems']:
        for field in ('scores', 'gates', 'basis', 'status', 'readiness', 'confidence'):
            m.need(before['systems'][key][field] == new['systems'][key][field], field)
    with tempfile.TemporaryDirectory() as work:
        prior = m.BUILD
        try:
            m.BUILD = Path(work)
            inbox = m.BUILD/'deferred-intake'
            inbox.mkdir()
            m.write(inbox/'test.json', m.dump(q))
            m.write(m.BUILD/'CHECKPOINT.json', m.dump({'recovery': {'deferred_research': [q]}}))
            state = copy.deepcopy(data)
            m.consume(state)
            m.need('TEST99' in state['cases'] and len(state['cases']) == len(data['cases']) + 1, 'Автоматический приём и повтор')
            m.write(inbox/'broken.json', '{"id":"X","id":"Y"}')
            reject('duplicate JSON key', lambda: m.consume(state))
        finally:
            m.BUILD = prior
    print('PASS deferred-research', len(negative), 'negative controls, intake, replay, transitions, scores and idempotence')


if __name__ == '__main__':
    test()
