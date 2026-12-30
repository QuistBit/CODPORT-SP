# E0038 — general server actor-module canonicalization

Decision `ACCEPTED_SERVER_ACTOR_MODULE_CANONICALIZATION`. NGR-0117B3 DONE в bounded scope; общий NGR-0117/B остаётся IN_PROGRESS, B2 и full E0035 ASan graph/equivalence не завершены. Parent `6b1260f143ccb06b11f480124fbde7e5b94a4ed9`; принятый src-tree `5bb7b8dfe6028421ce9cb716b87eb7c968baf131`. Пять server-private source paths исправляют classname→module key и связанные joins/BSP producers. Original classnames/GSC/assets, client/shared/Pathfinder и cadence 50 ms / 20 Hz не менялись. [Протокол до изменений](acceptance.md) · [Решение](decision.json) · [Validation](validation-summary.json)

## Проверенный результат

Все 16 PK3 дают 49 BSP и 901 GSC members. В BSP находятся 90 actor module keys и 2117 declarations; per-map максимум 17 при capacity 32. Две uppercase BAR variants затрагивают пять карт; resource casefold collisions не найдены. Это static metadata, не число live Actors или runtime frequency. [Campaign census](campaign-module-metadata.json) · [Boundary](campaign-boundary.md)

Четыре actual-source builds/runs — control/candidate × plain/ASan — PASS, 16 compiler TUs и четыре links. Actual registration body допускает control 88/90 unique keys и 2106/2117 declarations, candidate 90/90 и 2117/2117. На конфигурацию проверены 20 edge cases, 256 suffix bytes, 36 capacity calls; candidate также проходит 256 helper-byte atomic cases, девять direct-helper и девять pure raw-class comparator cases. Эти metadata sequences не являются 2117 игровыми allocations. Actual compiler компилирует неизменённый BAR stock source в двух profiles; dependency/link refusal диагностический, без stock script execution. [Component summary](component-summary.json)

Module identity отделена от callable-name policy. R95/function_refs сохраняет strict function lookup, существующий R107/names profile сохраняет выбранное callable folding. Четыре authored wire-link profiles проверяют эти прежние правила; universal retail symbol equivalence не заявлена. [Function policy](function-policy-addendum.md)

Private hook history выросла на 131072 B, local phase context — на 256 B. Exact raw classname/serial остаются отдельными от canonical key. Pure comparator выполнен, но весь `ActorSpawnerHookCurrent` / `ActorEntityPhaseCurrent` callback/reset/reuse certificate lifecycle runtime не исполнялся. Сохранение старых guards, serial-before-callback и captured-serial use доказаны отдельно по actual source. [Ownership scope](ownership-validation-scope.md) · [Source proof](hooks-source-proof.json)

Central compare/value/storage/frame — четыре suites / пять native runs PASS. Protocol — 168 typed refusals, 16 exact local-input tamper/restores и четыре CLI refusals, всего 188. Private stock resource contexts очищены. Collector-v2 и независимая сверка связали 539 raw files / 8974543 restored bytes в трёх containers и 2208 opaque hash-only artifacts в шести inventory parts. Collector-v1 Windows 8.3/long-name mismatch сохранён как tooling-only failure. [Raw index](packed-v2/raw-index.json) · [Independent readback](independent-final-readback.json) · [Final audit](final-audit.md)

## Fresh build и actual ENGINE boundary

Full Windows x86 WolfSP/GAME/CGAME/UI build-v2 PASS. Actual GAME compiler dependency records — 60; все пять changed private inputs связаны с copied bytes и emitted Includes. Build-v1 остановился до любого compiler invocation: Windows PowerShell не autoload Utility из inherited module path. Exact helper/wrapper/logs сохранены; v2 preload использует matching `$PSHOME` Utility и прошёл отдельный metadata-only host check. Production source при исправлении build infrastructure не менялся. [V2 build](build-manifest-v2.json) · [Сохранённый V1](build-manifest.json)

Новый general Burnville probe использовал pinned E0029 ENGINE и свежий GAME: raw status EXECUTED, exit 0, CPU 11.140625 s / wall 11.7367895 s, peak WS 297779200 B / pagefile 462520320 B. Source qualification `ADVANCED_PAST_ACTOR_DECLARATION_PREPASS` основана на положительных later diagnostics и actual control-flow prerequisites, не только отсутствии прежней ошибки. Следующий observed refusal — `magicbullet`, line 563, до полного startup. [ENGINE boundary](engine-boundary.json) · [Source qualification](engine-boundary.md)

Selected `pak4.pk3/maps/burnville.gsc` имеет 54680 B, SHA `91bdabbbf0a5f539c8406ef37582596a447db00afa106200bb647f2d735e948c`. Static source concordance даёт unique inferred root; runtime diagnostic не содержит VM module ID. Не подтверждены completed BSP Actor construction, stock GSC execution, warm Actor/DObj/Generic, graph, player/campaign или полный активный тик. Process CPU/wall/memory — bookkeeping функционального запуска. Build CPU относится лишь к PowerShell supervisor и исключает compiler children. Performance experiment или speed claim здесь нет.

## Исторические команды и повторение

Exact receipts относятся к frozen parent плюс пятифайловому candidate overlay. На published HEAD build supervisor с parent gate намеренно откажет; для нового воспроизведения нужен отдельный checkout/worktree и новые source-pinned paths/receipts. Рабочую ветку автоматизации не откатывать, guards не обходить. Все output directories должны быть новыми.

Component runner требует MSVC x86 environment; `--main` принимает Steam Main. Каждая команда без `--build-only` компилирует и выполняет один native functional child.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python -B tools/tests/run_actor_module_identity_test.py --build-dir build/native-game-runtime/iteration-0036/reproduce/control-plain --main "$main"
python -B tools/tests/run_actor_module_identity_test.py --build-dir build/native-game-runtime/iteration-0036/reproduce/control-asan --asan --main "$main"
python -B tools/tests/run_actor_module_identity_test.py --build-dir build/native-game-runtime/iteration-0036/reproduce/candidate-plain --candidate --main "$main"
python -B tools/tests/run_actor_module_identity_test.py --build-dir build/native-game-runtime/iteration-0036/reproduce/candidate-asan --candidate --asan --main "$main"
```

Reuse CLI: `--reuse-build DIR --output NEW --main MAIN`; build flags при reuse не передаются. Source/resource verification выполняется до и после child. Для full build использовался plain Python; helper сам инициализирует matching Windows PowerShell/MSVC environment. Не запускать одновременно с performance timing другого эксперимента.

```powershell
python -B C:/Users/Administrator/Documents/Codex/2026-12-02/new-chat/work/native-automation/iteration-0036/build_full.py 5bb7b8dfe6028421ce9cb716b87eb7c968baf131
```

Accepted full-build output — `build/native-game-runtime/iteration-0036/windows-x86-v2`; report — build-manifest-v2.json. Новый launcher принимает installation root, не Main, и fresh GAME path из этого manifest.

```powershell
$gameInstall = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty'
python -B tools/tests/run_actor_module_engine_probe.py --original-game "$gameInstall" --game-dll build/native-game-runtime/iteration-0036/windows-x86-v2/bin/qagamex86.dll --build-manifest docs/optimization/native-game-runtime/evidence/iteration-0036/build-manifest-v2.json --output build/native-game-runtime/iteration-0036/reproduce-burnville --timeout 60
```

Launcher фиксирует только single Burnville/general profile, BEFORE/AFTER/COMPLETE echoes, spmap и quit; observer/graph commands отсутствуют. Все 16 PK3 сверяются с published stock hashes до и после; private runtime/profile, exact owned Popen handle/image/birth и 60 s kill/reap deadline сохраняются. Console/stdout/stderr требуют review перед публикацией. Root review привязан к трём actual log hashes и разрешил retention этих 119 console lines как port diagnostics/metadata без original payload. [Source scope](source-boundary.md)

## Archive и crash recovery

Архив `outputs/CODPORT-SP-native-game-runtime-E0038-windows-x86.zip` **запланирован после source publication**, здесь он ещё не объявляется созданным. Package helper проверяет actual published SOURCE_SHA, clean own branch, source tree, accepted receipts и все четыре binary hashes. В ZIP только own modules и text build/source/config receipts; original Main/PK3/BSP/GSC/animations, OpenAL и system DLL не включаются. Неизвестный commit/archive SHA не придумывается.

Перед B4 проверить `outputs/CODPORT-SP-native-game-runtime-E0038-windows-x86.json`. Если receipt отсутствует, закончить упаковку уже принятого опубликованного commit; не делать новую source iteration или повторную сборку без необходимости. Фактический output receipt хранит SOURCE_SHA, ZIP SHA/CRC/inventory и module hashes. Package/HTTP delivery выполняет root отдельно; новое исследование не должно обгонять незавершённую доставку.

## Lossless metadata restoration

`packed-v2/raw-index.json` связывает каждый raw file с независимыми zlib/base64 chunks. Проверить SHA/length у container, каждого chunk и собранного file перед записью в новый путь; original absolute paths не восстанавливать автоматически. Opaque binaries/objects имеют hash inventory, не commercial payload.

```python
from pathlib import Path
import base64, hashlib, json, zlib
folder = Path('docs/optimization/native-game-runtime/evidence/iteration-0036/packed-v2')
index = json.loads((folder/'raw-index.json').read_text(encoding='utf-8'))
row = next(x for x in index['raw_files'] if Path(x['path']).name == 'report.json' and Path(x['path']).parent.name == 'central')
raw = bytearray()
for ref in sorted(row['chunks'], key=lambda x: x['ordinal']):
    descriptor = index['containers'][ref['container_ordinal']]
    packed = (folder/descriptor['file']).read_bytes()
    assert len(packed) == descriptor['bytes'] and hashlib.sha256(packed).hexdigest() == descriptor['sha256']
    record = json.loads(packed)['records'][ref['record_ordinal']]
    part = zlib.decompress(base64.b64decode(record['content'], validate=True))
    assert ref['offset'] == record['offset'] == len(raw)
    assert len(part) == ref['bytes'] == record['bytes']
    assert hashlib.sha256(part).hexdigest() == ref['sha256'] == record['sha256']
    raw.extend(part)
assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
print(row['path'], len(raw), hashlib.sha256(raw).hexdigest())
```

Следующий NGR-0117B4 — exact native-preflight module/expression/capability localization для Training `randomfloat` line 350 и нового Burnville `magicbullet` line 563. Original GSC не менять, preflight не отключать и flags вслепую не перебирать. Full E0035 ASan graph/equivalence и broader warm/full GAME work остаются открыты.
