"""Проверка и генерация среза готовности. Входом служит только реестр JSON."""
from argparse import ArgumentParser
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import copy
import json
import re
import subprocess

ROOT = Path('docs/optimization')
BASE = 'ENGINE_SYSTEMS_READINESS'
AXES = 'FAIVP'
VALUE = 'readiness'
BASELINE = 632

def require(test, message):
    if not test:
        raise ValueError(message)

def git(*args):
    return subprocess.check_output(['git', *args]).decode('utf-8').strip()

def checked_json(raw):
    def pairs(fields):
        obj = dict(fields)
        require(len(obj) == len(fields), 'Неуникальный ключ JSON')
        return obj
    return json.loads(raw, object_pairs_hook=pairs)

def rounding(value):
    return float(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def overall(scores, weights):
    if any(scores[k] is None for k in AXES):
        return None
    return rounding(sum(Decimal(str(scores[k])) * weights[k] for k in AXES) / 100)

def pct(v, delta=False):
    if v is None:
        return 'N/A'
    code = format(v, '+.2f' if delta else '.2f').rstrip('0').rstrip('.').replace('.', ',')
    return code + (' п.п.' if delta else '%')

def difference(a, b):
    if a is None or b is None:
        return None
    return rounding(Decimal(str(a))-Decimal(str(b)))

def group(data, members, critical):
    ids = sorted(set(members))
    require(ids and len(ids) == len(members), 'Неверный состав группы')
    require(critical and len(set(critical)) == len(critical), 'Зависимости группы')
    rows = data['systems']
    total = sum(rows[k]['weight'] for k in ids)
    out = {'members':ids, 'weight_total':total, 'coverage':{}, 'scores':{}}
    for a in AXES:
        known = [k for k in ids if rows[k]['scores'][a] is not None]
        total_known = sum(rows[k]['weight'] for k in known)
        out['coverage'][a] = {'known_weight':total_known, 'missing':[k for k in ids if k not in known],
                              'missing_critical':[k for k in critical if rows[k]['scores'][a] is None]}
        score = None
        if total_known == total and not out['coverage'][a]['missing_critical']:
            value = sum(Decimal(rows[k]['weight'])*rows[k]['scores'][a] for k in ids)/total
            score = rounding(min(value, *(Decimal(rows[k]['scores'][a]) for k in critical)))
        out['scores'][a] = score
    out[VALUE] = overall(out['scores'], data['policy']['weights'])
    return out

def review(data, previous, preview):
    rows = data['systems']
    policy = data['policy']
    iteration = data['iteration']
    history = data['history']
    weights = policy['weights']
    require(weights == dict(F=30,A=25,I=20,V=15,P=10), 'Веса осей')
    require(len(data['groups']) == 10 and 'windows' in data['groups'], 'Направления')
    require(set(data['goals']) == {'playable','equivalence'}, 'Цели')
    require([h['iteration'] for h in history] == list(range(BASELINE,iteration+1)), 'Пропуск итерации')
    for h in history:
        require(h['experiment'] == 'E%04d' % (h['iteration']+2) and h['reason'], 'История')
        require(set(h['affected']) <= set(rows), 'Неизвестная система в истории')
        if h['iteration'] == BASELINE or h['iteration'] % 10 == 0:
            require(h.get('review'), 'Нужна сверка зависимостей')
    current = history[-1]
    require(data['experiment'] == current['experiment'], 'Номер эксперимента')
    tree = git('write-tree') if git('diff','--cached','--name-only','--','src') else 'HEAD'
    require(git('rev-parse',tree+':src') == data['src_tree'], 'Сверить активный src')
    require(not git('diff','--name-only','--','src'), 'Сверить незанесённые изменения src')
    if previous:
        require(history[:-1] == previous['history'], 'Изменена предыдущая история')
        require(set(previous['systems']) <= set(rows), 'Исчезла система')
    for k,path in data['evidence'].items():
        p = ROOT/path
        if preview and k == data['experiment'] and not p.is_file():
            continue
        require(p.is_file(), f'Нет материала {k} {p}')
        if re.fullmatch(r'E\d{4}',k):
            require(path == 'native-game-runtime/evidence/iteration-%04d/README.md' % (int(k[1:])-2), k)
    for a in AXES:
        rules = policy['rules'][a]['rules']
        require(sum(w for w,_ in rules) == 100 and all(w > 0 and s for w,s in rules), a)
    changes = {}
    for key,r in rows.items():
        require(re.fullmatch(r'[a-z][a-z0-9-]*',key) and r['name'], key)
        require(r['group'] in data['groups'] and r['group'] != 'windows', key)
        require(r['weight'] in (1,2,3) and r['confidence'] in policy['confidence'], key)
        require(r['status'] in policy['states'] and r['blockers'] and r['implemented'] and r['remaining'], key)
        require(len(set(r['dependencies'])) == len(r['dependencies']) and
                set(r['dependencies']) <= set(rows)-{key}, key)
        require(r['sources'] and all(p.startswith('../../src/') and (ROOT/p).is_file() for p in r['sources']), key)
        require(r['evidence'] and set(r['evidence']) <= set(data['evidence']), key)
        require(set(r['gates']) == set(r['basis']) == set(AXES), key)
        scores = {}
        for a in AXES:
            gates,refs = r['gates'][a],r['basis'][a]
            rules = policy['rules'][a]['rules']
            require(len(gates) == len(rules) and set(gates) <= set('+-?'), (key,a,gates))
            require(set(refs) <= set(data['evidence'])|{'src'},(key,a,refs))
            require(refs or set(gates) == {'?'},(key,a))
            scores[a] = None if '?' in gates else sum(w for (w,_),flag in zip(rules,gates) if flag=='+')
        if r['status'] == 'COMPLETE':
            require(all(scores[a] == 100 for a in AXES), key)
        if r['status'] == 'CANDIDATE':
            require('+' not in r['gates']['I'][1:], key)
        before = previous['systems'].get(key) if previous else None
        r['scores'] = scores
        r[VALUE] = overall(scores, weights)
        r['delta_pp'] = difference(r[VALUE],before[VALUE] if before else None)
        if before:
            changed = [f for f in ('scores','gates','status','confidence','group','weight','dependencies') if r[f]!=before[f]]
            if changed:
                changes[key] = {f:[before[f],r[f]] for f in changed}
            changed_row = changed or any(r[f]!=before[f] for f in ('name','sources','evidence','basis','implemented','remaining','blockers'))
            require(not changed_row or key in current['affected'], 'Не указан охват '+key)
            r['last_assessment'] = iteration if r['gates']!=before['gates'] or scores!=before['scores'] else before['last_assessment']
            r['last_review'] = iteration if key in current['affected'] else before['last_review']
        else:
            if previous:
                require(key in current['affected'], key)
                changes[key] = {'added':r['scores']}
            r['last_assessment'] = r['last_review'] = iteration
    current['changes'] = changes
    for key,r in data['groups'].items():
        ids = [k for k,s in rows.items() if key=='windows' or s['group']==key]
        r.update(group(data,ids,r['critical']))
    for k,r in data['goals'].items():
        ids = [key for key,v in rows.items() if v['group'] in r['groups']]
        r.update(group(data,ids,r['critical']))
        r['met'] = bool(data['inventory_complete'] and r[VALUE] == 100 and not r['missing'])
    data['last_dependency_review'] = max(h['iteration'] for h in history if h.get('review'))
    data['next_dependency_review'] = (iteration//10+1)*10
    return data

def link(ref, data):
    return '['+ref+']('+data['evidence'][ref]+')'

def gates(v):
    return ' '.join(k+' `'+v[k]+'`' for k in AXES)

def summary(data):
    rows,groups,policy = data['systems'],data['groups'],data['policy']
    counter = Counter(r['status'] for r in rows.values())
    text = ['# Готовность систем Call of Duty SP', '',
            f"Windows x86 · {link(data['experiment'],data)} · итерация {data['iteration']:04d} · {len(rows)} подсистем. Инвентаризация " +
            ('завершена.' if data['inventory_complete'] else 'продолжается.'),
            '',f"[Структурированные данные]({BASE}.json) · [История]({BASE}_HISTORY.md) · [Проверка расчёта]({policy['source']})",
            '',data['history'][-1]['reason'],'',
            ' · '.join(f'{k} {counter[k]}' for k in policy['states'] if counter[k]),'',
            '## Цели проекта','',
            '|Цель|Готовность|Результат|Что осталось|','|---|---:|---|---|']
    for g in data['goals'].values():
        text.append('|'+g['name']+'|'+pct(g[VALUE])+'|'+('Принято' if g['met'] else 'Открыто')+'|'+g['missing']+'|')
    text.extend(['','Для играбельной версии учитываются игровые системы без группы вывода RTCW. Для полного соответствия включены все подсистемы. Это отдельные границы приёмки. Один успешный маршрут не закрывает ни одну из них.'])
    for g in data['goals'].values():
        text.append('\n**'+g['name']+'**. '+g['required'])
    text.extend(['','## По направлениям','',
         '|Направление|Систем|F|A|I|V|P|Общая готовность|Нет данных по осям¹|',
         '|---|---:|---:|---:|---:|---:|---:|---:|---|'])
    for k,g in groups.items():
        name = g['name']
        if k!='windows':
            name = '['+name+'](#group-'+k+')'
        unavailable = ' · '.join(a+' '+str(len(g['coverage'][a]['missing'])) for a in AXES if g['coverage'][a]['missing'])
        text.append('|'+name+'|'+str(len(g['members']))+'|'+'|'.join(pct(g['scores'][a]) for a in AXES)+'|'+pct(g[VALUE])+'|'+(unavailable or 'нет')+'|')
    text.extend(['','¹ Указано число подсистем без оценки по каждой оси. Внешние критические зависимости проверяются отдельно. Полные списки находятся в `groups.*.coverage` в JSON.','',
          '## Как читать сводку','',
          'F — функциональная полнота, A — архитектурное соответствие, I — интеграция в штатную сборку, V — проверка в игре, P — производительность. Оценки описывают прохождение явных критериев для указанной области. Они не измеряют процент строк кода или долю успешных тестов.',
          '', 'Общая готовность = 0,30 × F + 0,25 × A + 0,20 × I + 0,15 × V + 0,10 × P. Нужны все пять показателей. '+policy['comparison'],
          '',policy['aggregation'],'',
          'Веса систем и критериев — правила этой первой инвентаризации, а не измерения движка. '+ ' '.join(k+' — '+v for k,v in policy['significance'].items()),
          '', 'В карточках позиции соответствуют порядку критериев ниже. '+' '.join('`'+k+'` '+v for k,v in policy['gates'].items()),
          '', 'Баллы начисляются за выполненные критерии без перенормировки. Частичная реализация в отдельной сборке может влиять на F и A. I относится только к дереву исходников `'+data['src_tree']+'`. V сохраняет область конкретных запусков и не переносится автоматически с прежнего комплекта на новый. Для P требуются сопоставимые измерения по [бюджету тика](ORIGINAL_SP_TICK_BUDGET.md). Шаг симуляции 50 мс не равен времени работы CPU.',
          '', 'Достоверность относится к указанным наблюдениям и границам. '+' '.join(k+' — '+v for k,v in policy['confidence'].items())])
    for a in AXES:
        term = policy['rules'][a]
        text.extend(['','### '+a+' · '+term['name'],''])
        for i,(w,rule) in enumerate(term['rules'],1):
            text.append(str(i)+'. **'+str(w)+' %** '+rule)
    text.extend(['','## Сводная таблица','',
        'Название ведёт к карточке с критериями и материалами. В столбце изменения указаны процентные пункты.'])
    for k,g in groups.items():
        if k=='windows':
            continue
        text.extend(['', '<a id="group-'+k+'"></a>', '', '### '+g['name'],'',
              '|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|',
              '|---|---:|---:|---:|---:|---:|---:|---:|---|'])
        for key,r in rows.items():
            if r['group']!=k:
                continue
            text.append('|['+r['name']+'](#s-'+key+')|'+'|'.join(pct(r['scores'][a]) for a in AXES)+'|'+pct(r[VALUE])+'|'+pct(r['delta_pp'],True)+'|'+r['status']+'|')
        text.extend(['','Критические зависимости — '+', '.join('['+rows[c]['name']+'](#s-'+c+')' for c in g['critical'])+'.'])
    text.extend(['','## Карточки систем','',
              'Ссылки на исходники показывают точки проверки в активном дереве. Детали кандидатов находятся в материалах опытов. Для каждой позиции `gates` используются материалы из `basis` соответствующей оси JSON. Метка `src` относится к указанным в карточке файлам. Первичный срез задаёт дату первой оценки, не дату создания подсистемы.'])
    for key,r in rows.items():
        text.extend(['','<a id="s-'+key+'"></a>','','### '+r['name'],'',
                f"[{groups[r['group']]['name']}](#group-{r['group']}) · {r['status']} · {r['confidence']} · вес {r['weight']} · оценка {r['last_assessment']:04d} · сверка {r['last_review']:04d}",
                '',gates(r['gates']),'','- **Подтверждено.** '+r['implemented'],'- **Остаётся.** '+r['remaining'],
                '- **Ограничение.** '+r['blockers'],
                '- **Зависимости.** '+(', '.join('['+rows[k]['name']+'](#s-'+k+')' for k in r['dependencies']) or 'Внешняя граница платформы или базовой службы.'),
                '- **Исходники.** '+' · '.join('['+p.split('/')[-1]+']('+p+')' for p in r['sources']),
                '- **Материалы.** '+' · '.join(link(k,data) for k in r['evidence'])])
    text.extend(['','## Порядок обновления','',
        'Включать три файла в основной технический коммит. Для затронутых систем сверять механизмы, критерии, связи и материалы. Сохранять прежние баллы при неизменных критериях. Снижение и новую область объяснять в истории. Отдельная итерация для пересчёта не нужна.',
        '',f"Последняя сверка зависимостей {data['last_dependency_review']:04d}. Следующая {data['next_dependency_review']:04d}, далее каждые десять технических итераций.",
        '', 'Из корня репозитория запустить `python -B docs/optimization/'+policy['source']+' --check`. После правки исходных данных в JSON применить `--write`, затем повторить проверку.'])
    return '\n'.join(text).rstrip()+'\n'

def history_md(data):
    text = ['# Изменение готовности систем Call of Duty SP','',
         f"[Сводка]({BASE}.md) · [JSON]({BASE}.json)",'',
         'Записи идут от новых к старым. Изменения в п.п. рассчитываются только для двух доступных общих оценок. Изменения критериев при N/A сохраняются отдельно.']
    for h in reversed(data['history']):
        text.extend(['',f"## {h['iteration']:04d} · "+link(h['experiment'],data),'',h['reason'],'',
            'Затронуты в технической работе — '+', '.join('['+data['systems'][k]['name']+']('+BASE+'.md#s-'+k+')' for k in h['affected'])+'.'])
        if h.get('review'):
            text.extend(['','**Сверка зависимостей.** '+h['review']])
        if h['iteration']==BASELINE:
            text.extend(['','Первая оценка. Все изменения относительно прежней оценки равны N/A.'])
        elif not h['changes']:
            text.extend(['','Критерии и оценки не изменились.'])
        for k,change in h['changes'].items():
            text.extend(['','**'+data['systems'][k]['name']+'**'])
            for field,items in change.items():
                text.append('- `'+field+'` '+ ' → '.join('`'+json.dumps(v,ensure_ascii=False)+'`' for v in (items if field!='added' else [items])))
    return '\n'.join(text).rstrip()+'\n'

def validate_rendered(content, data, preview):
    refs = set(re.findall(r'<a id="([^"]+)"></a>',content[BASE+'.md']))
    require(len(refs)==len(data['systems'])+len(data['groups'])-1, 'Ссылки карточек')
    for name in (BASE+'.md',BASE+'_HISTORY.md'):
        for dest in re.findall(r'\]\(([^)]+)\)',content[name]):
            target,sep,anchor = dest.partition('#')
            if sep:
                require(anchor in refs,dest)
            if target and target not in content:
                if preview and target in (data['policy']['source'],data['evidence'][data['experiment']]):
                    continue
                require((ROOT/target).is_file(),dest)
    require(content[BASE+'.md'].count('|Система|F|A|I|V|P|Общая готовность|Изменение|Статус|')==9, 'Колонки')
    for name,s in content.items():
        require(s.endswith('\n') and not any(l.rstrip()!=l for l in s.splitlines()),name)

def main():
    parser = ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    folder = args.preview or ROOT
    name = BASE+'.json'
    obj = checked_json((folder/name).read_text('utf-8-sig'))
    previous = None
    if obj['iteration'] > BASELINE:
        old = 'HEAD'
        previous = checked_json(git('show',old+':'+(ROOT/name).as_posix()))
        if previous['iteration']==obj['iteration']:
            previous = checked_json(git('show','HEAD^:'+(ROOT/name).as_posix()))
        require(previous['iteration']==obj['iteration']-1,'Предшествующая оценка')
    data = review(copy.deepcopy(obj),previous,args.preview)
    content = {name:json.dumps(data,ensure_ascii=False,indent=2)+'\n',
               BASE+'.md':summary(data), BASE+'_HISTORY.md':history_md(data)}
    validate_rendered(content,data,args.preview)
    if args.check:
        require(obj==data,'Расчёт расходится с JSON')
    for file,s in content.items():
        p = folder/file
        if args.write:
            p.write_bytes(s.encode('utf-8'))
        else:
            require(p.read_text(encoding='utf-8')==s,file)
    print('PASS',data['experiment'],len(data['systems']),len(data['evidence']),len(data['groups']),
          {a:sum(r['scores'][a] is not None for r in data['systems'].values()) for a in AXES},
          'all',sum(r[VALUE]!=None for r in data['systems'].values()))
if __name__ == '__main__':
    main()
