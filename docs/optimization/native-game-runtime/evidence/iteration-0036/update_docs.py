"""E0038 status-doc draft. Run only on root GO after final collector/audit facts.

Writes only five status documents and the architecture overview; E0038 README
is separately finalized from the same real facts. No native/build/package jobs.
"""
import argparse,json,re
from pathlib import Path
R=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
D=R/'docs/optimization/native-game-runtime';E=D/'evidence/iteration-0036'
PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'

def write(path,text):
 raw=path.read_bytes();newline='\r\n'if b'\r\n'in raw else'\n'
 path.write_bytes((text.replace('\r\n','\n').rstrip()+'\n').replace('\n',newline).encode('utf-8'));print(path.relative_to(R).as_posix())
def row(text,key,value):
 text,n=re.subn(r'^\| '+re.escape(key)+r' \|.*$',f'| {key} | {value} |',text,count=1,flags=re.M);assert n==1,key;return text
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--go',action='store_true');ap.add_argument('--facts',required=True,type=Path);a=ap.parse_args()
 if not a.go:raise SystemExit('Root GO and final facts required; status documents unchanged')
 s=json.loads((E/'validation-summary.json').read_text(encoding='utf-8'));f=json.loads(a.facts.read_text(encoding='utf-8'))
 assert s['status']=='passed'and s['source_parent']==PARENT and s['production_src_tree']==SRC and s['production_changed']is True
 assert f['root_final_facts_confirmed']is True and f['iteration']==36 and f['experiment']=='E0038'
 assert f['source_parent']==PARENT and f['production_src_tree']==SRC and f['decision']==s['decision']
 assert f['decision']=='ACCEPTED'or f['decision'].startswith('ACCEPTED_')
 assert f['production_speed_claim']is False and f['full_E0035_acceptance']is False
 keys=('status_label','current_subtask','done_short','unfinished_short','functional_prose','provenance_prose','build_probe_prose','next_exact_step','task_result','benchmark_rows','overview_prose')
 for key in keys:
  assert isinstance(f[key],str)and f[key]and 'TODO_FACT'not in f[key]and 'PENDING_FACT'not in f[key],key
  if key!='benchmark_rows':
   v=re.sub(r'([,;:])(?=[0-9A-Za-zА-Яа-я])',r'\1 ',f[key])
   v=re.sub(r'\b(plain|ASan|CPU|source|Source|source-tree|CAR|Mask|Все|все|в|из|не|Пройдены|по|full|history|phase)(?=\d)',r'\1 ',v)
   v=re.sub(r'(?<=\d)(?=(?:s|B|KiB|BSP|keys|configs|module|metadata|lines)\b)',' ',v)
   v=v.replace('общий B2/B TESTING/IN_PROGRESS','общий B2 TESTING и NGR-0117/B IN_PROGRESS')
   f[key]=v
 links='[Решение](evidence/iteration-0036/decision.json) · [Validation](evidence/iteration-0036/validation-summary.json) · [Протокол](evidence/iteration-0036/acceptance.md)'
 current=f'''**Итог E0038 — {f['status_label']}**

{f['decision']}, NGR-0117B3 DONE в bounded scope. Исправлена общая server-private цепочка classname→canonical aitype module, пять production files, без изменения original classnames/GSC/assets, shared/client/Pathfinder interfaces или actor cadence. Metadata census всех 16 PK3 даёт 49 BSP, 901 GSC members, 90 actor module keys и максимум 17 per map при capacity 32; две stock BAR variants затрагивают пять карт. Это static metadata, не runtime frequency. {links}

{f['functional_prose']}

Политики имён функций не менялись: actual R95/function_refs profile сохраняет strict function identity, существующий R107/names profile сохраняет выбранное callable folding. Module canonicalization не выдаётся за универсальную retail symbol equivalence. Raw classname fences усилены привязкой к исходному text/serial: private history увеличена на 128 KiB, local phase context — на 256 B. Runtime comparator proof отделён от source-only полного Current/Phase certificate lifecycle; callbacks/reset/reuse не объявляются проверенными только по равенству текста. [Политика функций](evidence/iteration-0036/function-policy-addendum.md) · [Ownership scope](evidence/iteration-0036/ownership-validation-scope.md)

{f['build_probe_prose']}

{f['provenance_prose']}

Production src-tree `{SRC}` принят с новой four-module сборкой. Архив `CODPORT-SP-native-game-runtime-E0038-windows-x86.zip` создаётся root после публикации с actual SOURCE_SHA; hash/CRC/source receipt хранится в outputs, здесь неизвестный SHA не придумывается. Speed/full-tick/full-campaign/gameplay acceptance не заявлены; E0035 full ASan graph/equivalence INCOMPLETE. Automation ACTIVE, 30 минут. [Передача и команды](evidence/iteration-0036/README.md)
'''
 next_text=f['next_exact_step']
 p=D/'STATE.md';t=p.read_text(encoding='utf-8');t=t.replace('Состояние на 3 декабря 2026 года','Состояние на 4 декабря 2026 года',1)
 values={'Последний принятый коммит до итерации':f'`{PARENT}`','Итерация':f"`0036`, E0038 {f['status_label']}",'Этап':'P0/P1/P3/P6, general server actor-module case correction','Текущая подзадача':f['current_subtask'],'Сделано':f['done_short'],'Незавершённое':f['unfinished_short'],'Производственное состояние':'Src-tree 5bb7b8df, пять private GAME files; four-module build-v2 PASS, post-publication archive receipt в outputs'}
 for k,v in values.items():t=row(t,k,v)
 marker='**Итог E0037 — принят bounded weapon-bank baseline**';assert marker in t;t=t.replace(marker,current+'\n'+marker,1)
 old=r'^NGR-0117B3:.*$';t,n=re.subn(old,next_text,t,count=1,flags=re.M);assert n==1,'Current STATE next step';write(p,t)
 p=D/'TASKS.md';t=p.read_text(encoding='utf-8');lines=t.splitlines()
 replacements={
 '| NGR-0117. ': '| NGR-0117. Actual GETEYE/FACE admission/provider closure и cost | P1/P3/P6 | IN_PROGRESS | E0031 baseline, E0032 rejection, actual closure census | E0038 bounded B3 case correction DONE после B2B2 baseline. Full E0035 ASan graph/equivalence, B4 и warm provider остаются открыты. [Итог](evidence/iteration-0036/validation-summary.json) |',
 '| NGR-0117B. ': '| NGR-0117B. Public lifecycle/initialization/import map и warm cost | P0/P1/P3/P6 | IN_PROGRESS | Actual cold/pre-ready/observer и source-backed component proofs | B3 bounded actor-module correction DONE. B2/full ASan graph, B4 native preflight и warm authority остаются открыты. [Итог](evidence/iteration-0036/decision.json) |',
 '| NGR-0117B3. ': '| NGR-0117B3. General stock actor-module case/identity correction | P0/P1/P3/P6 | DONE | All-campaign metadata, actual VFS/VM identity, predeclared semantic scope | '+f['task_result']+' [Итог](evidence/iteration-0036/validation-summary.json) |',
 '| NGR-0117B4. ': '| NGR-0117B4. General preflight native capability localization | P0/P1/P6 | TODO | Training randomfloat350 и E0038 Burnville magicbullet563 boundary | Установить actual selected module/capability/call context и существующие host/VM routes. Burnville root attribution пока static/source inference, без runtime ModuleID. Не отключать preflight, не менять GSC и не повторять flags вслепую. [Новая граница](evidence/iteration-0036/engine-boundary.json) |'
 }
 for prefix,line in replacements.items():
  ids=[i for i,x in enumerate(lines)if x.startswith(prefix)];assert len(ids)==1,prefix;lines[ids[0]]=line
 write(p,'\n'.join(lines))
 p=D/'HANDOFF.md';t=p.read_text(encoding='utf-8');i=t.index('Рабочая ветка ');j=t.index('\n\n',i)
 t=t[:i]+f'Рабочая ветка `optimization/native-game-runtime`, base `be32540c857f6b099eade25f843065263eb19c6b`. Последний принятый коммит до итерации 0036 — `{PARENT}`; published вершину определяет Git. {f["current_subtask"]}. Current source 5bb7b8df, новый four-module build-v2 PASS. Archive E0038 доставляется после source publication; фактический outputs receipt проверяется отдельно. E0035 full ASan graph INCOMPLETE, E0032 REJECTED сохранён. Automation ACTIVE, 30 минут. [State](STATE.md) · [Регламент](AUTOMATION.md)'+t[j:]
 assert marker in t;t=t.replace(marker,current+'\n'+next_text+'\n\n'+marker,1);t,n=re.subn(old,next_text,t,count=1,flags=re.M);assert n==1,'Current HANDOFF next step';write(p,t)
 p=D/'EXPERIMENTS.md';write(p,p.read_text(encoding='utf-8')+'\n\n'+current+'\n'+next_text)
 p=D/'BENCHMARKS.md';t=p.read_text(encoding='utf-8');addition=f'''\n\n## Итерация 0036 — correctness correction, без performance experiment

{f['benchmark_rows']}

Component/central и actual ENGINE CPU/wall/memory — bookkeeping разных функциональных workloads, не A/B speed test. Four-module build CPU относится только к PowerShell supervisor и исключает compiler/linker/vcvars child CPU; wall охватывает сборку. ENGINE 11.140625 CPU s / 11.7367895 wall s включает startup/resources/preflight/refusal/shutdown, не активный тик.

{f['build_probe_prose']}

Private history ABI growth 131072 B и local Phase context growth 256 B — source/typed-layout extent, не измеренная peak-memory экономия или full-tick cost. Guards сохранены/усилены, raw callback class identity отделена от canonical module identity. Full lifecycle certificate paths имеют source proof; pure comparator tests не равны runtime deletion/recreation/Current/Phase execution.

{f['functional_prose']}

{f['provenance_prose']}

Нового speed/FPS/2ms/full-game claim нет. {links} · [Методика](evidence/iteration-0036/README.md)
''';write(p,t+addition)
 p=R/'docs/optimization/NATIVE_GAME_RUNTIME.md';addition=f'''\n\n**E0038 — {f['status_label']}**

{f['overview_prose']}

Current production source `{SRC}`, пять server-private files, новая four-module сборка. Private hook history выросла на 128 KiB, local context на 256 B для raw class/serial guards. Strict R95 и существующий R107 callable-folding profiles не менялись; full Current/Phase lifecycle не выводится из pure comparator tests. Никаких original GSC/assets, client/shared/Pathfinder edits или уменьшения actor cadence нет. Archive E0038 создаётся после actual published SOURCE_SHA; receipt/hash в outputs. Full E0035 ASan graph/equivalence, campaign/player/gameplay и полный активный тик остаются открыты. {next_text}
''';addition=addition.replace('(evidence/','(native-game-runtime/evidence/');write(p,p.read_text(encoding='utf-8')+addition)
if __name__=='__main__':main()
