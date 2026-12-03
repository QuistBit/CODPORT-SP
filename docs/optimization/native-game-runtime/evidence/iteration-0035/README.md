# E0037 — actual weapon-bank cost baseline

ACCEPTED_BOUNDED_WEAPON_BANK_BASELINE. NGR-0117B2B2 DONE в рамках двух predicates; общий B2/B2B TESTING и NGR-0117 IN_PROGRESS. Parent `7eea153f6da40a9f8c7814768ab14178475874c7`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` unchanged. Build-v3 plain/ASan, 42 canonical children, 32 formal children, protocol и independent readback PASS. Это existing-configuration baseline, без production candidate или speed-gain acceptance. E0035 full ASan graph/equivalence остаётся INCOMPLETE. [Решение](decision.json) · [Validation](validation-summary.json) · [Протокол до native](acceptance.md) · [ABI/resource boundary](abi-resource-boundary.md) · [Actual PDB types](type-size.json)

Original bank содержит все 48 direct `weapons/sp/` members установленного pak0.pk3, без map/Training filter. Actual loader сортирует complete list, parses definitions и проверяет alt links. Mask binding — explicit fixture setup, не actual entity lifecycle. Успешный полный проход сравнивает 933120 definition bytes; это logical input extent, не memory traffic или CPU attribution. Full Health/ReadEntity/World chain здесь не исполняется.

## Команды build и check

Ниже CLI новой component fixture. Build directories и output directories должны быть новыми; существующие manifests/results не перезаписываются. `--build-only` компилирует один вариант, `--reuse-build` проверяет сохранённые inputs и запускает тот же binary. `--main` принимает именно Steam `Main`, в отличие от E0036 supervisor `--game`, который принимал installation root.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python -B tools/tests/run_weapon_registry_cost_test.py --build-dir build/native-game-runtime/iteration-0035/build-v3/plain --build-only
python -B tools/tests/run_weapon_registry_cost_test.py --build-dir build/native-game-runtime/iteration-0035/build-v3/asan --asan --build-only
foreach ($start in 0,4860,9720,14580) {
    python -B tools/tests/run_weapon_registry_cost_test.py --reuse-build build/native-game-runtime/iteration-0035/build-v3/plain --main "$main" --output "build/native-game-runtime/iteration-0035/reproduce-check/plain-$start" --mode check --byte-start $start --byte-count 4860
}
for ($start = 0; $start -lt 19440; $start += 512) {
    $count = [Math]::Min(512,19440-$start)
    python -B tools/tests/run_weapon_registry_cost_test.py --reuse-build build/native-game-runtime/iteration-0035/build-v3/asan --main "$main" --output "build/native-game-runtime/iteration-0035/reproduce-check/asan-$start" --mode check --byte-start $start --byte-count $count
}
```

После двух retained tooling attempts (missing Q_stricmpn closure и Unicode-character/raw-byte source-offset mismatch) frozen build-v3 использует exact Q_islower/Q_stricmpn source support. Это tooling corrections, без production изменений. Первый ASan chunk 4860 достиг unchanged 60 s cap (58.875 CPU s), был kill/reap и не считается accepted coverage. One-byte ASan probe со всеми guards прошёл, но является diagnostic. [Functional batching v2](functional-batches-v2.json) заранее разбил тот же полный half-open raw-byte domain [0,19440) на 38 chunks до follow-up runs. Plain сохраняет четыре завершённых 4860-byte chunks; sanitizer timeout не продлевается. Parallelism максимум два используется только для функциональных прогонов, formal timing остаётся sequential. Все 38 follow-up children прошли. В каждой конфигурации покрыты 19440 уникальных raw bytes последней definition. Plain имеет 576 selected-row / 72 state cases и 20088 recovery pairs; ASan — 5472 / 684 / 25596 соответственно. Повторные guards различаются из-за batching; их whole-child CPU нельзя сравнивать как одинаковый функциональный workload.

`--check-only` является alias режима check. Изолированный single-route CLI имеет вид ниже. N выбирается pilot, а не этим примером; 128 здесь только исходный pilot workload, без заявления, что CPU floor достигнут.

```powershell
python -B tools/tests/run_weapon_registry_cost_test.py --reuse-build build/native-game-runtime/iteration-0035/build-v3/plain --main "$main" --output build/native-game-runtime/iteration-0035/example-car --mode car --iterations 128
python -B tools/tests/run_weapon_registry_cost_test.py --reuse-build build/native-game-runtime/iteration-0035/build-v3/asan --main "$main" --output build/native-game-runtime/iteration-0035/example-mask --mode mask --iterations 128
```

## Pilot и восемь пар на route

Root orchestration выполняет две separate phases через `work/native-automation/iteration-0035/run_series.py`. Его exact frozen source сохранён рядом как [run_series.py](run_series.py). Он содержит explicit local ROOT/BASE/MAIN constants. Для нового воспроизведения нужны новые build/series paths и repinned constants до pilot; старые retained results не удаляются. Pilot и formal должны запускаться из одного и того же frozen driver path: путь самого driver входит в pins.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
python -B C:/Users/Administrator/Documents/Codex/2026-12-02/new-chat/work/native-automation/iteration-0035/run_series.py pilot
python -B C:/Users/Administrator/Documents/Codex/2026-12-02/new-chat/work/native-automation/iteration-0035/run_series.py formal
```

Pilot выбирает одинаковый N для plain/ASan на каждом route: faster scoped CPU не менее 0.25 s, predicted slower не более 30 s, cap 60 s на child. До formal записываются pilot hash, frozen binaries/tools/params и N. Formal — восемь alternating AB/BA pairs на route, два routes, всего 32 свежих children; во время них нет managed compile/native jobs. Если calibration или formal gate не выполнен, timing остаётся incomplete, без изменения порогов задним числом.

Scoped thread/process CPU и QPC wall публикуются раздельно. Setup/parsing/snapshot/printing исключены из query interval, но входят в whole-child CPU/wall/WS/pagefile. Plain/ASan — coupled configurations, включая различия LTO и instrumented accesses; это не чистое измерение sanitizer overhead и не production optimization. Доли 15 E0036 contexts не используются как CPU percentages или call frequency.

Полные original resources и PDB не публикуются. Exact ABI generator доступен в [resolve_type_sizes.py](resolve_type_sizes.py); его два frozen E0036 offline helper sources восстанавливаются из [retained records](../iteration-0034/protocol-and-offline-01.json). Они читают local symbol files без GAME execution/target access. Actual DLL/PDB/MAP descriptors, matched GUID/age и source SHA сохранены в type-size.json; старые multi-megabyte MAP/SDK payloads не дублируются.

## Принятые результаты и границы

Formal — 32 fresh children, восемь alternating AB/BA pairs на predicate. Общий N: CAR 5248, Mask 5760 для обеих configurations, всего 176128 query iterations. Minimum scoped thread CPU — 0.359375 s при gate 0.25 s. Медианы CPU, мкс/check: CAR plain 74.433117 / ASan 3528.129764; Mask 70.529514 / 3774.685330. [Полные ranges, wall и память](benchmark-summary.json) · [Окружение](environment.json)

Thread/process CPU и QPC имеют отдельные границы. CPU bracket включает timer-call overhead и немного шире QPC, поэтому отдельный CPU sample может быть чуть выше wall. Python extraction/verification находится вне native child; outer runner wall сохранён отдельно. Ratio разных cell medians не подменяет median paired ratio. Числа описывают coupled plain GL/LTCG и ASan без LTO, не isolated sanitizer factor и не production acceleration. Broad-chain call frequency, full-tick saving и graph completion не измерены.

Protocol PASS: 51 typed refusals, 8 input tamper/restored, 1 wrong-resource refusal и 4 actual native CLI exit 2. Collector/independent readback связали 514 raw files, 11494185 restored bytes в пяти containers, 10 opaque artifacts по hash, 92 reports и 88 cleaned resource contexts. Сохранены три failed reports: две подготовки и исходный ASan timeout; one-byte diagnostic не включён в canonical coverage. Source binding — 19 files/33 body spans, 24 tool/data/Python pins и обе compiler dependency captures. [Raw index](packed/raw-index.json) · [Collection verdict](packed/collection-verdict.json) · [Independent readback](independent-final-readback.json) · [Final audit](final-audit.md)

Нового four-module build/archive нет; E0029 gameplay/build reference остаётся актуальным. Следующий NGR-0117B3 — actual VFS/compiled actor-module identity и общий server case fix при подтверждении, без original GSC/client/shared/Pathfinder edits. B4 randomfloat и full E0035 ASan graph/equivalence остаются открыты.

## Lossless raw restoration

Пример ниже восстанавливает только retained functional metadata в новый выбранный файл. Он не пишет original absolute paths и не восстанавливает commercial assets или opaque binary payloads. SHA/length проверяются у container, каждого chunk и полного файла до записи.

```powershell
@'
from pathlib import Path
import base64, hashlib, json, zlib
folder = Path('docs/optimization/native-game-runtime/evidence/iteration-0035/packed')
index = json.loads((folder/'raw-index.json').read_text(encoding='utf-8'))
row = next(x for x in index['raw_files'] if Path(x['path']).name == 'functional.json' and 'functional-v2' in Path(x['path']).parts)
raw = bytearray()
for ref in sorted(row['chunks'], key=lambda x: x['ordinal']):
    descriptor = index['containers'][ref['container_ordinal']]
    content = (folder/descriptor['file']).read_bytes()
    assert len(content) == descriptor['bytes'] and hashlib.sha256(content).hexdigest() == descriptor['sha256']
    chunk = json.loads(content)['records'][ref['record_ordinal']]
    part = zlib.decompress(base64.b64decode(chunk['content'], validate=True))
    assert ref['offset'] == len(raw) and chunk['offset'] == ref['offset']
    assert len(part) == ref['bytes'] == chunk['bytes']
    assert hashlib.sha256(part).hexdigest() == ref['sha256'] == chunk['sha256']
    raw.extend(part)
assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
out = Path('build/e0037-restored-functional.json')
assert not out.exists()
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(raw)
print(out, len(raw), hashlib.sha256(raw).hexdigest())
'@ | python -B -
```
