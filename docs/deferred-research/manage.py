"""Пакеты независимой документальной проверки. Запуск из корня проекта."""
import argparse
import copy
from collections import Counter
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import tempfile

ROOT = Path('docs/deferred-research')
RD = Path('docs/optimization/ENGINE_SYSTEMS_READINESS.json')
QUEUE = Path('docs/coordination')
BUILD = Path('build/native-game-runtime')
BRANCH = 'optimization/native-game-runtime'
PUBLIC = 'https://github.com/QuistBit/CODPORT-SP/blob/'
STATES = {
    'DEFERRED': 'Исследование отложено.',
    'INTERRUPTED': 'Работа прервана, техническое завершение не подтверждено.',
    'PARTIAL': 'Есть отдельный проверяемый результат. Область вывода ограничена.',
    'AWAITING_USER_REVIEW': 'Материалы подготовлены к решению пользователя.',
    'EXTERNAL_REVIEW': 'Пользователь подтвердил передачу на независимое рассмотрение.',
    'READY_FOR_INTEGRATION': 'Результат поставлен в очередь проверки ведущего.',
    'RESOLVED': 'Ведущий принял результат после проверки совместимости и регрессий.',
}
KIND = {'local': 'локальная запись', 'archive': 'локальный коммит', 'public': 'в репозитории'}
MATCH = {
    'CHECKPOINT': 'Время задания сопоставлено с контрольной точкой исполнителя.',
    'TEMPORAL': 'Сопоставление по времени артефакта, предыдущей и следующей публикациям. Уведомление относится к сессии. Отнесение его к конкретной операции не доказано.',
    'DIRECT': 'Основание указано в документированной записи исполнителя.',
    'UNKNOWN': 'Причинная связь с конкретной операцией не установлена.',
}
SCOPE = 'Техническая работа по уведомлению не запускается. Материалы предназначены для оценки пользователем и назначенным им рецензентом в пределах правил используемой среды.'
ID = re.compile(r'[A-Z][A-Za-z0-9_-]{1,63}')
FILE = re.compile(r'(?:docs|src|tools|build)/[A-Za-z0-9_./+-]+')
HEX = re.compile('[0-9a-f]{64}')
SHA = re.compile('[0-9a-f]{40}')
# Case text is plain text. Links are constructed only by the renderer.
SENSITIVE = re.compile(r'(?i)(?:[A-Z]:[\\/]|/users/|/home/|\\\\|https?://|[\w.-]+@[\w.-]+\.[a-z]{2,}|(?:github_pat_|gh[pousr]_|sk-[A-Za-z0-9]{12}|bearer\s+\S|-----BEGIN |(?:token|secret|password)\s*[=:]))')
FIELDS = ('id title subsystem goal problem reason stage verified unverified constraints '
          'cause owner branch base_sha commit status summary iteration impact').split()
LISTS = 'questions acceptance dependencies systems'.split()


def need(condition, why):
    if not condition:
        raise ValueError(why)


def git(*args):
    return subprocess.check_output(['git', *args]).decode('utf-8').strip()


def load(path):
    def unique(items):
        d = {}
        for k, v in items:
            need(k not in d, 'Повтор поля ' + k)
            d[k] = v
        return d
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, text):
    if path.is_file() and path.read_text(encoding='utf-8') == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(text.encode('utf-8'))
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def plain(s):
    need(isinstance(s, str) and s.strip() and s == s.strip() and s.isprintable()
         and not SENSITIVE.search(s) and not re.search(r'[\x60<>]|\]\(', s), 'Требуется открытый однострочный текст без адресов и разметки')


def path_ok(p):
    need(FILE.fullmatch(p) and '..' not in p and str(PurePosixPath(p)) == p and '/.' not in p, 'Недопустимый путь')


def ref_ok(q):
    path_ok(q['path'])
    need(q['kind'] in KIND and HEX.fullmatch(q['sha256']) and type(q['bytes']) is int and q['bytes'] >= 0, 'Квитанция')
    if q['kind'] != 'local':
        need(SHA.fullmatch(q['commit']) and SHA.fullmatch(q['blob']), 'Версия источника')
    if q['kind'] == 'public':
        need(not q['path'].startswith('build/'), 'Локальные данные не получают внешней ссылки')


def check_public(refs):
    # A link must resolve to an exact blob in the published ancestry.
    ancestors = set(git('rev-list', 'HEAD').splitlines())
    with subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as cat:
        try:
            cache = {}
            for q in refs:
                if q['kind'] != 'public':
                    continue
                key = q['commit'] + ':' + q['path']
                need(q['commit'] in ancestors, 'Нет опубликованной истории ' + key)
                if key not in cache:
                    cat.stdin.write((key + '\n').encode())
                    cat.stdin.flush()
                    header = cat.stdout.readline().decode().strip().split()
                    need(len(header) == 3 and header[1] == 'blob', key)
                    data = cat.stdout.read(int(header[2]))
                    need(cat.stdout.read(1) == b'\n', key)
                    cache[key] = (header[0], data, digest(data))
                oid, data, checksum = cache[key]
                need(oid == q['blob'] and len(data) == q['bytes'] and checksum == q['sha256'], key)
                if 'symbol' in q:
                    lines = data.split(b'\n')
                    need(0 < q['line'] <= len(lines) and q['symbol'].encode() in lines[q['line'] - 1], key + ' ' + q['symbol'])
        finally:
            cat.stdin.close()
    need(cat.returncode == 0, 'git cat-file')


def review_gate(event, prior):
    status = event['status']
    need(status in STATES, 'Статус')
    if event['action'] == 'INVENTORY':
        need(prior is None and status in {'INTERRUPTED', 'PARTIAL', 'DEFERRED', 'AWAITING_USER_REVIEW'}, 'Первичная регистрация')
        return
    need(event['action'] == 'STATUS' and prior and prior == event['previous'] and prior != status, 'Предыдущий статус')
    plain(event['summary'])
    need(event['decision'] in ('user', 'lead', 'researcher'), 'Ответственный за решение')
    if status == 'EXTERNAL_REVIEW':
        need(event['decision'] == 'user', 'Нужна зафиксированная передача пользователем')
    if status == 'READY_FOR_INTEGRATION':
        need(event['decision'] == 'lead' and event['queue'] == 'docs/coordination/INTEGRATION_QUEUE.md', 'Сначала очередь ведущего')
    if status == 'RESOLVED':
        need(prior == 'READY_FOR_INTEGRATION' and event['decision'] == 'lead', 'Не подтверждена проверка ведущего')
        need(event['queue'] == 'docs/coordination/INTEGRATION_HISTORY.md', 'Нет записи о приёмке')
        for name in ('compatibility', 'dependencies', 'regression'):
            plain(event['checks'][name])
            need(event['checks'][name] != 'UNKNOWN', name)
    receipt = event['receipt']
    ref_ok(receipt)
    need(receipt['kind'] == 'public' and receipt['path'].startswith('docs/'), 'Нужен проверенный открытый документ')
    if status in ('RESOLVED', 'READY_FOR_INTEGRATION'):
        queue = Path(event['queue'])
        need(queue.is_file() and re.search(r'(?<![\w-])' + re.escape(event['id']) + r'(?![\w-])',
             strip_block(queue.read_text(encoding='utf-8'))), 'Нет отдельного решения в ' + str(queue))


def checked_copy(artifact):
    path_ok(artifact['path'])
    need(artifact['path'].startswith('docs/'), 'Ожидается опубликованный документ')
    path = Path(artifact['path'])
    need(path.is_file() and not path.is_symlink(), 'Материал проверки ' + str(path))
    content = path.read_bytes().replace(b'\r\n', b'\n')
    need(digest(content) == artifact['sha256'] and len(content) == artifact['bytes'], 'Изменён материал ' + str(path))
    return content


def check_returns(data, refs):
    seen = set()
    for review in data.get('reviews', []):
        key = review['commit']
        need(SHA.fullmatch(key) and key not in seen, 'Повторный возврат')
        seen.add(key)
        need(review['scope'] == 'static' and review['changes_status'] is False, 'Отдельное решение по статусу')
        need(dt.date.fromisoformat(review['date']).isoformat() == review['date'], 'Дата возврата')
        plain(review['summary'])
        need(review['queue'] == 'docs/coordination/INTEGRATION_QUEUE.md' and
             key in Path(review['queue']).read_text('utf-8'), 'Нет ссылки на возврат в очереди')
        proof = json.loads(checked_copy(review['verification']))
        port = json.loads(checked_copy(review['port_sources']))
        need(port['external'] == key and port['revision'] == review['base'], 'Основание рецензии')
        need(set(port['sources']) == set(review['cases']), 'Охват ссылок порта')
        need(proof['review'] == key and proof['revision'] == review['base'], 'Ревизия возврата')
        need(proof['dynamic_test'] is False and proof['status_change'] is False, 'Область решения')
        for field in ('report', 'evidence'):
            artifact = review[field]
            ref_ok(artifact)
            need(artifact['kind'] == 'public' and artifact['commit'] == key, field)
            need(artifact['sha256'] == proof['sha256'][artifact['path']], field)
            checked_copy(artifact)
            refs.append(artifact)
        need(review['cases'] and set(review['cases']) == set(proof['cases']) <= set(data['cases']), 'Охват заключения')
        for k, item in review['cases'].items():
            need(item['references'] and item['references'] == port['sources'][k], 'Ссылки на порт')
            for q in item['references']:
                ref_ok(q)
                need(q['kind'] == 'public' and q['commit'] == review['base'] and 0 < q['line'] <= q['end'], 'Опора рецензии')
                refs.append(q)
            plain(item['assessment'])
            plain(item['remaining'])
            line = item['line']
            need(type(line) is int and line > 0 and line == proof['cases'][k]['line'], 'Строка заключения')
            need(item['remaining'] == proof['cases'][k]['remaining'], 'Условия заключения')
            refs.append(dict(review['report'], symbol='/cases/' + k + '/HANDOFF.md)', line=line))


def review_text(review, case=None):
    if case is None:
        count = len(review['cases'])
        return md('### ' + review['date'] + ' · ' + str(count) + ' карточек', review['summary'],
                  '[Технический отчёт](' + PUBLIC + review['commit'] + '/' + review['report']['path'] + ') · ' +
                  '[Свидетельства](' + PUBLIC + review['commit'] + '/' + review['evidence']['path'] + ') · ' +
                  '[Проверка ведущего](../' + review['verification']['path'][5:] + ') · ' +
                  '[Очередь интеграции](../coordination/INTEGRATION_QUEUE.md)').rstrip()
    item = review['cases'][case]
    ref = PUBLIC + review['commit'] + '/' + review['report']['path'] + '#L' + str(item['line'])
    return md('### ' + review['date'] + ' · [Независимая сверка](' + ref + ')',
              item['assessment'],
              'Сверенные участки порта',
              bullets(blob_ref(q) + ' · строки ' + str(q['line']) + '–' + str(q['end']) for q in item['references']),
              '**Критерий из заключения.** ' + item['remaining'],
              'Сверка относится к исходникам и сохранённым данным. Нового игрового испытания по этой карточке не проводилось. '
              'Решение о статусе принимается отдельно. [Свидетельства](' + PUBLIC + review['commit'] + '/' +
              review['evidence']['path'] + ') · [Проверка ведущего](../../../' + review['verification']['path'][5:] + ')').rstrip()


def validate(data, cov, ready, verify_git=True):
    need(data['schema'] == 1 and SHA.fullmatch(data['baseline']), 'Схема')
    cases = data['cases']
    need(cases and len(set(k.casefold() for k in cases)) == len(cases), 'Идентификаторы')
    states, dates, refs, notices = {}, {}, [], set()
    for e in data['events']:
        k = e['id']
        need(k in cases and dt.date.fromisoformat(e['date']).isoformat() == e['date'] and dates.get(k, '') <= e['date'], 'История')
        review_gate(e, states.get(k))
        if e['action'] == 'STATUS':
            refs.append(e['receipt'])
        else:
            need(e['evidence'] == 'cases/' + k + '/evidence/FINDINGS.json', 'Путь доказательств')
        dates[k], states[k] = e['date'], e['status']
    need(set(states) == set(cases), 'Неполная история')
    for k, z in cases.items():
        need(type(z['commit_public']) is bool, k)
        if z['commit_public'] and verify_git:
            need(z['commit'] in git('rev-list', 'HEAD').splitlines(), k + ' неизвестный коммит')
        plain(z['worktree'])
        for q in z['changed_files']:
            path_ok(q)
        need(z['branch'] == BRANCH or z['branch'] in ('optimization/sp-xanim-events', 'optimization/sp-audio-loop', 'optimization/sp-actor-goals'), k)
        need(ID.fullmatch(k) and z['id'] == k and states[k] == z['status'], k)
        need(z['owner'] in ('lead', 'motion', 'animation', 'audio'), k)
        for key in FIELDS:
            plain(z[key])
        for key in LISTS + ['related', 'critical']:
            a = z[key]
            need(isinstance(a, list) and (a or key not in LISTS) and len(a) == len(set(a)), k + ' ' + key)
            for s in a:
                plain(s)
        need(all(ID.fullmatch(s) for s in z['related']) and k not in z['related'], 'Связи ' + k)
        need(set(z['systems']) <= set(ready['systems']) and set(z['critical']) <= {'architecture', 'campaign'}, k)
        need(SHA.fullmatch(z['base_sha']) and SHA.fullmatch(z['commit']), k)
        need(z['sources'] and z['checkpoints'] and z['evidence'], k)
        for q in z['sources'] + z['checkpoints'] + z['evidence']:
            ref_ok(q)
            refs.append(q)
            if 'finding' in q:
                plain(q['finding'])
        for q in z['sources']:
            need(q['kind'] == 'public' and type(q['line']) is int and q['line'] > 0, k)
            plain(q['symbol'])
        for q in z['checkpoints']:
            plain(q["operation"])
            plain(q["state"])
            need(q['exit_code'] is None or type(q['exit_code']) is int, k)
            if q['state'] == 'completed':
                need(q['exit_code'] == 0, k + ' код')
        ev = z['event']
        need(ev['owner'] == z['owner'] and ev['id'] == k and ev['attribution'] in MATCH, k)
        if z['cause'] == 'UNKNOWN':
            need(z['reason'] == 'UNKNOWN', 'Неизвестная причина')
        elif z['cause'] == 'AUTOMATIC_ENVIRONMENT_REVIEW':
            need(z['reason'] != 'UNKNOWN' and ev['end'] and ev['end'] not in notices, k)
            start, end = [dt.datetime.fromisoformat(ev[s].replace('Z', '+00:00')) for s in ('start', 'end')]
            need(start <= end and ev['attribution'] != 'UNKNOWN', k)
            notices.add(ev['end'])
        else:
            need(z['cause'] == 'DOCUMENTED' and z.get('reason_evidence') in [s['sha256'] for s in z['evidence']], k)
        need(not SENSITIVE.search(json.dumps(z, ensure_ascii=False)), 'Требуется обезличивание ' + k)
    need(set(cov['initial_notices']) <= notices, 'Пропущено историческое уведомление')
    need(cov['notice_count'] == len(set(cov['initial_notices'])) + len(cov['unassigned']), 'Счётчик уведомлений')
    check_returns(data, refs)
    if verify_git:
        check_public(refs)


def ids(cases):
    priority = {'X59': 0, 'M69': 1, 'M50': 2}
    return sorted(cases, key=lambda k: (cases[k]['status'] != 'INTERRUPTED', priority.get(k, 3), k))


def blob_ref(q):
    text = '`' + q['path'] + '`'
    if q['kind'] != 'public':
        return text
    link = PUBLIC + q['commit'] + '/' + q['path']
    if 'symbol' in q:
        link += '#L' + str(q['line'])
    return '[' + text + '](' + link + ')'


def bullets(items):
    return '\n'.join('- ' + x for x in items)


def md(*paragraphs):
    return '\n\n'.join(x.rstrip() for x in paragraphs if x).rstrip() + '\n'


def cross(items, cases, prefix=''):
    return ' · '.join('[' + k + '](' + prefix + 'cases/' + k + '/HANDOFF.md)' if k in cases else '`' + k + '`' for k in items)


def system_links(systems, ready, prefix):
    return ' · '.join('[' + ready['systems'][k]['name'] + '](' + prefix + 'optimization/ENGINE_SYSTEMS_READINESS.md#s-' + k + ')' for k in systems)


def verified_commit(z):
    sha = z['commit']
    if z['commit_public']:
        return '[`' + sha + '`](https://github.com/QuistBit/CODPORT-SP/commit/' + sha + ')'
    return '`' + sha + '` в локальной ветке `' + z['branch'] + '`'


def utc(s):
    return s[:19].replace('T', ' ') + ' UTC' if s else 'UNKNOWN'


def packet(data, z, ready):
    k, state, ev = z['id'], z['status'], z['event']
    title = k + ' · ' + z['title']
    status = '**' + state + '**. ' + STATES[state]
    related = cross(z['related'], data['cases'], '../../')
    src = bullets(blob_ref(q) + ' · `' + q['symbol'] + '`, строка ' + str(q['line']) for q in z['sources'])
    systems = system_links(z['systems'], ready, '../../../')
    checkpoints = z['checkpoints']
    operations = ['|Момент UTC|Операция или артефакт|Состояние|Код|', '|---|---|---|---|']
    for q in checkpoints:
        operations.append('|' + '|'.join([utc(q['observed_utc'])[:-4], q['operation'], q['state'],
                         str(q['exit_code']) if q['exit_code'] is not None else 'UNKNOWN']) + '|')
    time_text = 'Задание начато ' + utc(ev['start']) + '. Запись о завершении сессии — ' + utc(ev['end']) + '.'
    if ev.get('published'):
        time_text += ' Более поздний результат зарегистрирован ' + utc(ev['published']) + '.'
    if z['cause'] == 'AUTOMATIC_ENVIRONMENT_REVIEW':
        time_text += ' Состояние задания Codex — `failed`. Это не код завершения компилятора, игры или теста.'
    chronology = md(time_text, MATCH[ev['attribution']], '\n'.join(operations)).strip()
    source_notes = [
        'Проверенная база исходников и документации — `' + data['baseline'] + '`. Ссылки фиксируют конкретные ревизии. Локальные пути отсчитываются от рабочего дерева указанного исполнителя. Путь `build/native-game-runtime` относится к ведущему.',
        'В таблицах SHA-256 относится к байтам исходного материала. Если файл доступен только на рабочем месте, опубликованы проверенные итоги и контрольная сумма. Наличие хеша само по себе не даёт возможности повторно проверить содержимое.',
    ]
    linked = bullets(blob_ref(q) + ' — ' + q['finding'] for q in z['evidence'] if q['kind'] == 'public')
    refs = []
    for q in z['sources'] + checkpoints + z['evidence']:
        note = '`' + q['symbol'] + '`' if 'symbol' in q else q['finding']
        refs.append('- ' + blob_ref(q) + ' · ' + KIND[q['kind']] + '. ' + note
                    + '\n  - ' + str(q['bytes']) + ' байт, SHA-256 `' + q['sha256'] + '`'
                    + ('\n  - Git `' + q['commit'] + '`, объект `' + q['blob'] + '`' if 'commit' in q else ''))
    findings = dict(id=k, event=ev, reason=z['reason'], confirmed=z['verified'], unconfirmed=z['unverified'],
                    sources=z['sources'], observations=checkpoints, receipts=z['evidence'])
    changes = [e for e in data['events'] if e['id'] == k and e['action'] == 'STATUS']
    updates = bullets(e['date'] + ' · ' + e['status'] + ' · ' + e['summary'] + ' · ' + blob_ref(e['receipt']) for e in changes)
    next_step = {
        'READY_FOR_INTEGRATION': 'Ведущему проверить совместимость, зависимости и регрессии по записи очереди.',
        'RESOLVED': 'Сохранить вердикт и границы принятого результата в истории.',
        'EXTERNAL_REVIEW': 'Получить заключение под контролем пользователя и зафиксировать его в очереди.',
    }.get(state, 'Провести документальную сверку границ доказательства под контролем пользователя. ' + z['questions'][0])
    cp = dict(id=k, status=state, task=z['goal'], technical_iteration=z['iteration'], owner=z['owner'],
              branch=z['branch'], base_sha=z['base_sha'], last_verified_commit=z['commit'],
              worktree_at_interruption=z['worktree'], changed_files=z['changed_files'], last_completed=z['stage'],
              last_operation=checkpoints[-1], interrupted_session=ev, technical_exit_at_interruption=None,
              artifacts=[a['path'] for a in z['evidence']], logs=[a['path'] for a in checkpoints + z['evidence'] if a['kind'] == 'local'],
              checks=[z['verified']], evidence='evidence/FINDINGS.json', evidence_sha256=digest(dump(findings).encode()),
              next_step=next_step, dependencies=z['dependencies'], blockers=[z['unverified']] if state != 'RESOLVED' else [],
              review_history=changes, origin='Documentary snapshot. Does not replace the operator checkpoint.')
    reviews = [row for row in data.get('reviews', []) if k in row['cases']]
    if reviews:
        cp['static_reviews'] = [dict(date=r['date'], commit=r['commit'], report=r['report']['path'],
                                     evidence=r['evidence']['path'], verification=r['verification'],
                                     **r['cases'][k]) for r in reviews]
    overview = md('# ' + title, status, z['goal'], z['summary'], z['impact'],
                  '[Пакет передачи](HANDOFF.md) · [Контрольная точка](CHECKPOINT.json) · [Источники](REFERENCES.md) · [Свидетельства](evidence/FINDINGS.json)',
                  '[Реестр](../../README.md) · [Зависимости](../../DEPENDENCIES.md) · [Хронология](../../HISTORY.md)')
    handoff = md('# ' + title, status, z['subsystem'] + ' · ' + z['iteration'] + ' · `' + z['owner'] + '`',
                 '## Цель и технический вопрос', z['goal'], z['problem'], '## Что прервано', z['reason'], chronology,
                 '## Граница подтверждённого', z['stage'], 'Последний проверенный коммит — ' + verified_commit(z) + '.',
                 'База на момент прерывания — `' + z['base_sha'] + '`. ' + z['worktree'],
                 '**Подтверждено.** ' + z['verified'], '**Остаётся открытым.** ' + z['unverified'],
                 '## Полученные заключения' if reviews else '', *(review_text(row, k) for row in reviews),
                 '## Архитектурные зависимости', bullets(z['dependencies']), z['impact'], systems,
                 '## Исходники и сохранённые результаты', src, linked,
                 'Связанные работы — ' + related + '.' if related else '',
                 '[Все материалы, их доступность и хеши](REFERENCES.md) · [Структурированные результаты](evidence/FINDINGS.json) · [Снимок состояния](CHECKPOINT.json)',
                 '## Вопросы независимой оценки', bullets(z['questions']), '## Условия принятия', bullets(z['acceptance']),
                 '## Пределы и возврат результата', z['constraints'], next_step,
                 'Заключение по [шаблону](../../HANDOFF_TEMPLATE.md) поступает в [очередь интеграции](../../../coordination/INTEGRATION_QUEUE.md). Ведущий отдельно проверяет совместимость, зависимости и регрессии. Сам факт передачи не меняет готовность.',
                 '## Последующие решения' if updates else '', updates, '[К реестру](../../README.md)')
    references = md('# ' + title + ' · источники', *source_notes, '## Документы, артефакты и контрольные суммы',
                    '\n'.join(refs), '[Назад к передаче](HANDOFF.md) · [Структурированные результаты](evidence/FINDINGS.json)')
    return {'README.md': overview, 'HANDOFF.md': handoff, 'CHECKPOINT.json': dump(cp),
            'REFERENCES.md': references, 'evidence/FINDINGS.json': dump(findings)}


def affected(cases, ready):
    order = ids(cases)
    return {k: [key for key in order if k in cases[key]['systems'] and cases[key]['status'] != 'RESOLVED']
            for k in ready['systems']}


def render(data, cov, ready):
    cases = data['cases']
    order = ids(cases)
    count = Counter(o['status'] for o in cases.values())
    notices = sum(o['cause'] == 'AUTOMATIC_ENVIRONMENT_REVIEW' for o in cases.values()) + len(cov['unassigned'])
    areas = Counter(o['subsystem'] for o in cases.values())
    by_system = affected(cases, ready)
    table = ['|Пакет передачи|Направление|Статус|Остановка UTC|', '|---|---|---|---|']
    files = {}
    for k in order:
        z = cases[k]
        table.append(f"|[{k} · {z['title']}](cases/{k}/HANDOFF.md)|{z['subsystem']}|{z['status']}|{utc(z['event']['end'])[:-4]}|")
        for path, content in packet(data, z, ready).items():
            files['cases/' + k + '/' + path] = content
    critical = {what: [k for k in order if what in cases[k]['critical'] and cases[k]['status'] != 'RESOLVED']
                for what in ('campaign', 'architecture')}
    status_table = ['|Статус|Случаев|Значение|', '|---|---:|---|']
    status_table += [f'|{k}|{count[k]}|{description}|' for k, description in STATES.items()]
    priority = cross([k for k in order if cases[k]['status'] == 'INTERRUPTED'], cases)
    first = md('# CODPORT-SP · реестр прерванных исследований',
        'Сначала рассмотрите ' + priority + '. Здесь нет подтверждённого технического завершения.' if priority else '',
        f"**{len(cases)} карточек, {notices} уведомлений автоматической проверки.** Уведомления относятся к сессиям Codex. Предупреждение о возможном киберриске не устанавливает фактическую опасность и не доказывает технический сбой ChatGPT.",
        'В первый выпуск по уточнению пользователя вошли остановки автоматической проверкой среды. Решения разработчиков перенести исследование на будущее в эту выборку не включены. Время указано в UTC.',
        '[Хронология](HISTORY.md) · [Зависимости и готовность](DEPENDENCIES.md) · [Реестр JSON](REGISTRY.json) · [Охват](COVERAGE.json) · [Шаблон заключения](HANDOFF_TEMPLATE.md) · [Порядок обновления](MAINTENANCE.md)',
        '## Возвращённые результаты' if data.get('reviews') else '',
        *(review_text(r) for r in reversed(data.get('reviews', []))),
        '## Прямые ссылки на пакеты', '\n'.join(table),
        'Остановки на X38 и X40 сопоставлены по контрольным точкам. Позже найдены отдельные локальные результаты. У пяти исторических работ ведущего связь с завершением сессии установлена только по времени. Их более поздние публикации не объясняют срабатывание проверки.',
        '**Без установленного исследования.** 17 декабря 2026 года в 22:46:38 UTC задание motion завершилось тем же уведомлением. Доступных действий и отдельной контрольной точки этого интервала нет. Идентификатор `UNKNOWN`. Это событие учтено один раз и не приписано M50.',
        '## Статусы', '\n'.join(status_table),
        '## Распределение по подсистемам', bullets(k + ' — ' + str(v) for k, v in sorted(areas.items())),
        'Одна основная подсистема на карточку. Пересечения по всем затронутым системам приведены в [карте зависимостей](DEPENDENCIES.md).',
        '## Критичность', '**Прохождение кампании.** ' + (cross(critical['campaign'], cases) or 'Нет открытых случаев.') ,
        '**Архитектурное соответствие оригинальной Call of Duty.** ' + (cross(critical['architecture'], cases) or 'Нет открытых случаев.'),
        'Критичность показывает, какой вывод зависит от исследования. Она не устанавливает причину остановки игры. Для каждого случая в пакете описан конкретный риск.',
        '## Доступность материалов',
        bullets(['В M50 известны восемь подготовленных текстов. Опубликованы имена и хеши. Не обнаружено подтверждения сборки и запуска этой проверки.',
                 'Для X59 и M69 есть отметки о восстановлении. Технического результата остановленных заданий не найдено.',
                 'Для X38 и X40 включены количество входов и хеши результатов отдельных случаев. Полные рабочие каталоги, локальные журналы и тексты чатов не распространяются.',
                 'В E0639 не зарегистрированы точный слот и поколение удаляемого предмета. Материалы E0640 не восстанавливают эти поля.',
                 'Точная операция, вызвавшая предупреждение, из сообщения среды не следует. Неполные сведения не объявлены безвозвратно утраченными.']),
        '## Независимая оценка', SCOPE,
        'Откройте HANDOFF нужного случая и сверьте область вывода с его REFERENCES и evidence/FINDINGS.json. Доступ к чату для этого не требуется. Возврат идёт через [очередь интеграции](../coordination/INTEGRATION_QUEUE.md). Включение в реестр не передаёт задание внешнему исполнителю и не увеличивает показатели готовности.')
    hist = ['# Хронология проверок', '## Срез 18 декабря 2026 года',
            'Сверены метаданные ' + str(sum(cov['turns'].values())) + ' заданий в текущем чате, двух предшествующих чатах и у двух составов специалистов. Учтены только уведомления об автоматической остановке из-за возможного киберриска. Ошибки доступа, перезагрузка сервера, отказы компилятора и отдельные неудачные опыты в счётчик не входят.',
            ' · '.join(k + ' — ' + str(n) for k, n in sorted(cov['turns'].items())),
            f"Проверены {cov['experiments']} каталогов итераций, {cov['documents']} файлов Git и {cov['lead_checkpoints']} архивные контрольные точки ведущего. Таблица отражает момент инвентаризации, а не постоянно меняющиеся вершины веток.",
            bullets('`' + ref + '` · `' + r['tip'] + '` · ' + str(r['count']) for ref, r in cov['branches'].items()),
            'Для интеграционной ветки указано число коммитов истории. У остальных учитываются только коммиты вне её истории. Конфиденциальные данные в [сводку](COVERAGE.json) не включены.',
            '## Зафиксированные остановки']
    events = [o['event'] for o in cases.values() if o['cause'] == 'AUTOMATIC_ENVIRONMENT_REVIEW'] + cov['unassigned']
    for ev in sorted(events, key=lambda a: a['end']):
        k = ev['id']
        msg = cross([k], cases) if k else '`UNKNOWN`'
        detail = (cases[k]['stage'] if k else 'В доступной записи нет действий и идентификатора исследования.')
        hist.append('**' + utc(ev['end']) + '** · ' + ev['owner'] + ' · ' + msg + '. ' + MATCH[ev['attribution']] + ' ' + detail)
    hist.extend(['## Изменения статусов', 'Первичная инвентаризация фиксирует состояние имеющихся материалов. Более раннее уведомление не заменяет решение о приёмке.'])
    for e in data['events']:
        s = e['date'] + ' · ' + cross([e['id']], cases) + ' · '
        hist.append(s + (e['previous'] + ' → ' + e['status'] + '. ' + e['summary'] + ' · ' + blob_ref(e['receipt']) if e['action'] == 'STATUS' else 'первичная запись · ' + e['status']))
    dep = ['# Зависимости и готовность',
           'Связи по [карте движка](../optimization/ENGINE_SYSTEMS_READINESS.md) и [исходным данным](../optimization/ENGINE_SYSTEMS_READINESS.json) учитывают все незакрытые случаи. Передача на проверку не закрывает критерий. Итоговый статус COMPLETE для затронутой системы требует разрешения открытых связей.',
           '[Блокеры](../coordination/BLOCKERS.md) · [Задачи](../coordination/TASK_QUEUE.md) · [Координация](../coordination/DEPENDENCIES.md) · [Возврат](../coordination/INTEGRATION_QUEUE.md)',
           '## По подсистемам', bullets(system_links([k], ready, '../') + ' — ' + cross(items, cases) for k, items in by_system.items() if items),
           '## По исследованиям']
    for k in order:
        z = cases[k]
        dep.append('### ' + cross([k], cases))
        dep.append(z['impact'])
        dep.append(bullets(z['dependencies']))
        dep.append(system_links(z['systems'], ready, '../'))
    if data.get('reviews'):
        hist += ['## Заключения без изменения статуса'] + [review_text(r) for r in data['reviews']]
    files.update({'README.md': first, 'HISTORY.md': md(*hist), 'DEPENDENCIES.md': md(*dep)})
    return files


START = '<!-- deferred-research:begin -->'
END = '<!-- deferred-research:end -->'
COORD = {
    'BLOCKERS.md': 'Приостановленные проверки остаются открытыми. Считать их технически завершёнными нельзя.',
    'TASK_QUEUE.md': 'Рассмотрение под контролем пользователя. Исполнитель не получает автоматического поручения повторить прерванные действия.',
    'DEPENDENCIES.md': 'Перед изменениями проверять [связи с готовностью](../deferred-research/DEPENDENCIES.md) и открытые вопросы владельцев.',
    'INTEGRATION_QUEUE.md': 'Заключение передаётся по [шаблону](../deferred-research/HANDOFF_TEMPLATE.md). Ведущий отдельно фиксирует совместимость, зависимости, регрессии и принятое решение.',
    'AGENTS.md': 'Исполнитель сохраняет новое событие и проверенные материалы в своей контрольной точке согласно [регламенту](../deferred-research/MAINTENANCE.md). Ведущий учитывает их при ближайшей штатной сверке.',
}


def strip_block(text):
    need(text.count(START) == text.count(END) <= 1, 'Нарушена граница записи')
    if START in text:
        before, rest = text.split(START)
        need(END in rest, 'Порядок секций')
        return before.rstrip() + '\n\n' + rest.split(END)[1].lstrip()
    return text


def coordination(file, original, cases):
    heading, rest = strip_block(original).split('\n', 1)
    pending = [k for k in ids(cases) if cases[k]['status'] == 'INTERRUPTED']
    review = [k for k in ids(cases) if cases[k]['status'] == 'READY_FOR_INTEGRATION']
    return md(heading, START, '## [Реестр исследований](../deferred-research/README.md)', COORD[file],
              'Прерваны — ' + cross(pending, cases, '../deferred-research/') + '.' if pending else '',
              'К проверке ведущим — ' + cross(review, cases, '../deferred-research/') + '.' if review else '',
              END, rest.strip())


def sync_ready(data, readiness):
    current = copy.deepcopy(readiness)
    cases = data['cases']
    current['policy']['source'] = '../deferred-research/readiness.py'
    current['deferred_research'] = {
        'registry': '../deferred-research/REGISTRY.json',
        'cases': {k: dict(status=z['status'], systems=z['systems'], critical=z['critical'],
                         handoff='../deferred-research/cases/' + k + '/HANDOFF.md')
                  for k, z in sorted(cases.items())},
    }
    for k, items in affected(cases, current).items():
        row = current['systems'][k]
        need(not items or row['status'] != 'COMPLETE', 'Остаётся открытая связь ' + k)
        before = row.get('deferred_cases', [])
        changed = before != items or any(
            readiness.get('deferred_research', {}).get('cases', {}).get(i, {}).get('status') != cases[i]['status']
            for i in items)
        if changed and k not in current['history'][-1]['affected']:
            current['history'][-1]['affected'].append(k)
        row['deferred_cases'] = items
        # Keep the original material order stable as new E references arrive.
        target = ['DR.' + i for i in items]
        if [x for x in row['evidence'] if x.startswith('DR.')] != target:
            row['evidence'] = [x for x in row['evidence'] if not x.startswith('DR.')] + target
        for i in items:
            current['evidence']['DR.' + i] = current['deferred_research']['cases'][i]['handoff']
        need(not any(ref.startswith('DR.') for refs in row['basis'].values() for ref in refs), 'Передача не служит доказательством баллов')
        for field in ('scores', 'gates', 'basis', 'status', 'readiness', 'confidence'):
            need(readiness['systems'][k][field] == row[field], 'Изменена оценка ' + k)
    return current


def absorb(data, packet):
    # Replaying an identical record is safe after an interrupted write.
    item = copy.deepcopy(packet)
    k = item['id']
    need(ID.fullmatch(k), 'Идентификатор записи')
    case = item.pop('case', None)
    if item['action'] == 'INVENTORY':
        need(case and k == case['id'] and item['status'] == case['status'], 'Пакет регистрации')
        item['evidence'] = 'cases/' + k + '/evidence/FINDINGS.json'
        if k in data['cases']:
            old = dict(data['cases'][k], status=case['status'])
            need(case == old and item in data['events'], 'Конфликт дубликатов ' + k)
            return
        review_gate(item, None)
        data['cases'][k] = case
    else:
        need(case is None and k in data['cases'], 'Сначала инвентаризация ' + k)
        if item in data['events']:
            return
        review_gate(item, data['cases'][k]['status'])
        data['cases'][k]['status'] = item['status']
    data['events'].append(item)


def consume(data):
    inputs = []
    for path in sorted((BUILD/'deferred-intake').glob('*.json')):
        need(not path.is_symlink() and path.resolve().parent == (BUILD/'deferred-intake').resolve(), 'Внешняя очередь')
        inputs.append(load(path))
    # Only the specified JSON property is eligible. No chat, console or command is copied.
    workers = {'optimization/sp-audio-loop', 'optimization/sp-actor-goals', 'optimization/sp-xanim-events'}
    points = [BUILD/'CHECKPOINT.json']
    for block in git('worktree', 'list', '--porcelain').split('\n\n'):
        lines = block.splitlines()
        if any(s == 'branch refs/heads/' + b for b in workers for s in lines):
            points.append(Path(lines[0].removeprefix('worktree '))/'build/worker/CHECKPOINT.json')
    for path in points:
        if path.is_file():
            cp = load(path)
            recovery = cp.get('recovery')
            listed = cp.get('deferred_research', [])
            inputs.extend(listed)
            if isinstance(recovery, dict):
                inputs.extend(recovery.get('deferred_research', []))
            if cp.get('last_operation', {}).get('status') in ('stopped', 'interrupted', 'deferred'):
                need(listed or (isinstance(recovery, dict) and recovery.get('deferred_research')),
                     'Исполнитель должен дополнить остановленную операцию карточкой исследования')
    for p in sorted(inputs, key=lambda a: (a['date'], a['action'] != 'INVENTORY')):
        absorb(data, p)


def verify_links(files, ready):
    all_paths = {str(PurePosixPath('docs/deferred-research') / k): value for k, value in files.items()}
    for name, text in all_paths.items():
        if not name.endswith('.md'):
            continue
        need(not any(x != x.rstrip() for x in text.splitlines()), 'Пробелы ' + name)
        for link in re.findall(r'\]\(([^)]+)\)', text):
            if link.startswith(PUBLIC):
                # Exact blobs and line numbers are checked separately in check_public.
                need(re.fullmatch(r'[0-9a-f]{40}/(?:docs|src|tools)/[A-Za-z0-9_./+-]+(?:#L[0-9]+)?', link[len(PUBLIC):]), link)
                continue
            if link.startswith('https://github.com/QuistBit/CODPORT-SP/commit/'):
                need(link.split('/')[-1] in set(git('rev-list', 'HEAD').splitlines()), link)
                continue
            target, sep, anchor = link.partition('#')
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
            need(path.startswith('docs/') and (path in all_paths or Path(path).is_file()), 'Отсутствует ' + path)
            if sep:
                need(path == 'docs/optimization/ENGINE_SYSTEMS_READINESS.md' and anchor.startswith('s-') and anchor[2:] in ready['systems'], anchor)
                need('<a id="' + anchor + '"></a>' in Path(path).read_text(encoding='utf-8'), anchor)



def check_history(data, cov):
    # Compare against the last committed packet, not only the generated copies.
    name = ROOT/'REGISTRY.json'
    if not git('ls-tree', '--name-only', 'HEAD', '--', name.as_posix()):
        return
    old = json.loads(git('show', 'HEAD:' + name.as_posix()))
    reviews = old.get('reviews', [])
    need(data.get('reviews', [])[:len(reviews)] == reviews, 'Изменена предыдущая независимая сверка')
    need(data['events'][:len(old['events'])] == old['events'], 'Изменена история решений')
    for key, row in old['cases'].items():
        need(key in data['cases'] and dict(data['cases'][key], status=row['status']) == row, 'Изменена первичная карточка ' + key)
    need(cov == json.loads(git('show', 'HEAD:' + (ROOT/'COVERAGE.json').as_posix())), 'Изменён исходный срез')


def apply(write_mode=False):
    if write_mode:
        need(git('branch', '--show-current') == BRANCH, 'Запись только в интеграционной ветке')
    data = load(ROOT/'REGISTRY.json')
    cov = load(ROOT/'COVERAGE.json')
    original = copy.deepcopy(data)
    consume(data)
    if not write_mode:
        need(data == original, 'Есть необработанные сигналы исполнителей')
    ready = load(RD)
    check_history(data, cov)
    validate(data, cov, ready)
    output = render(data, cov, ready)
    output['REGISTRY.json'] = dump(data)
    for name in ('MAINTENANCE.md', 'HANDOFF_TEMPLATE.md', 'COVERAGE.json'):
        output[name] = (ROOT/name).read_text(encoding='utf-8')
    verify_links(output, ready)
    expected = sync_ready(data, ready)
    extra = {QUEUE/name: coordination(name, (QUEUE/name).read_text(encoding='utf-8'), data['cases']) for name in COORD}
    for path in (ROOT/'cases').rglob('*'):
        need(not path.is_symlink(), 'Ссылка в пакете ' + str(path))
        if path.is_file():
            need(path.relative_to(ROOT).as_posix() in output, 'Неучтённый файл ' + str(path))
    for path, content in [(ROOT/name, s) for name, s in output.items()] + list(extra.items()):
        if write_mode:
            write(path, content)
        else:
            need(path.read_text(encoding='utf-8') == content, 'Расхождение ' + str(path))
    if write_mode:
        write(RD, dump(expected))
    else:
        need(expected == ready, 'Сверить карту готовности с реестром')
    print('PASS deferred-research', len(data['cases']), 'records', len(data['events']), 'decisions',
          sum(bool(row['deferred_cases']) for row in expected['systems'].values()), 'systems')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', required=True)
    parser.parse_args()
    apply()
