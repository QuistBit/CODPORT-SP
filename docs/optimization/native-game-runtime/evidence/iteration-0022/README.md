# E0024 — state-only Look YAW_LIMITS baseline

E0024 принят как **ACCEPTED_COMPONENT_BASELINE**. Итерация 0022/NGR-0201, parent `01b285ac34c17784d1d95193b9196d63ff87a5ad`, production src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975` не изменён. Исполняются actual GenericTransaction/Core, ActorLookApply и whole MSVC-x86 Look kernel на полных GAME layouts и original ATR2078/5 clips. Native-on, unmounted, warm same-tick YAW_LIMITS с ready0 действительно достигает dense branch, без forced native-off. Это baseline одной revision, не production candidate и не speed claim. [Решение](decision.json), [predeclared acceptance](acceptance.md), [strict итог](validation-summary.json), [source/lifetime boundaries](look-limits-boundaries.md).

## Проверенный результат

24 cases прошли canonical4/CPU-quiet1/MSVC x86 ASan1 с пустым stderr. Tiny benchmark N128 проверен для 1/32 owners в каждой из 3configurations. Direct C1AL14_Limits проверен при четырёх caller rounding modes с masked exceptions, literal Look64, count0, точным x87 control word и MXCSR, включая sticky flag. Это **только direct kernel FP proof**. Outer Look admission, весь transaction под всеми FP modes и x87 status/register-stack equivalence не приняты.

Happy-state oracle проверяет все 2078 numeric nodes побитово, полный notify object, все 2078 логических name cells через ActorGenericName, initialized owned prefix и остальное record/Actor/Sentient/Entity состояние. Unowned name capacity tail не сравнивается и не обнуляется как output. Имеются non-empty name/notify sentinels. Восемь fault types на callback1/2 сохраняют source-faithful order: callback1 revision bump может быть принят, lease/map mutations выявляются на final fence. Reset законно уничтожает live tree, выдуманный rollback внешнего reset не требуется. Cleanup stages/command pointers/owned triples проверены. [Components](components.json).

Первый pilot N20000 дал CPU0,796875/1,046875 с для 1/32 owners. Он сохранён как CALIBRATION_TOO_SHORT и не входит в formal verdict. Новый fixed N50000 прошёл отдельную calibration: CPU1,828125/3,125 с. Formal12 последовательных children,6samples каждой cell, всего 600000 operations. Порядок 1/32 owners чередуется, собственные тяжёлые jobs завершены до timing.

GetProcessTimes user+kernel CPU, отдельные wall/peakWS/pagefile относятся ко всему child. Входят parsing/construction/setup/prime, request formation, loop/checksum, полный final2078-state oracle, отдельный follow-up Acquire/reconciliation и cleanup. PK3 extraction выполняется до child. Это не isolated handler или clone CPU. Memory columns — максимумы process peaks, не medians и не размеры clone payload. Разные 1/32-owner workloads не являются A/B кандидата и не доказывают ускорение.

| Owners | CPU median, мкс/op | Wall median, мкс/op | CPU child range, с | Max peakWS, B | Max peak pagefile, B |
|---|---:|---:|---:|---:|---:|
|1|40,000000|41,057941|1,9375…2,1875|10731520|16101376|
|32|60,937500|62,533498|2,9531…3,2031|24530944|24514560|

Formal12 children×N50000 =600000 operations. Все CPU intervals≥1,9375 с, minimum1s gate пройден каждой cell. Raw CPU/wall/memory/receipts сохранены в [baseline](baseline.json). [Pilot-too-short](pilot-too-short.json) сохранён отдельно от[калиброванного pilot](pilot.json). Speed/full-tick/original-equivalence claim отсутствуют.

## Cost ledger и sparse reconciliation

Counted companion N128 на 1/32 owners подтвердил steady native-on dense route. На accepted operation наблюдались следующие requests/calls. Allocation/copy counters учитывают только явные interposed вызовы, не compiler assignments, memset, assembly stores или весь физический memory traffic. Requested validation rows2078 — аргумент проверки, не счётчик физических чтений.

| Наблюдение на accepted hot-loop operation | Значение |
|---|---:|
| Successful malloc / non-null free |3 /3|
| Requested allocation bytes |17088|
| Clone copy / pool hit / pool miss |124840 B /1 /0|
| Explicit copy calls / requested bytes |25 /142584|
| Dense validation calls / requested rows |1 /2078|
| Current callbacks |2|
| Loop imports / import rows |0 /0|
| Journal stages / ordinary commits / specialized commits |0 /0 /0|

Explicit copy breakdown: Core snapshots3/17088B, cached MG map1/200B, clone nodes/notify/initialized2-name prefix3/124840B, LookApply4/152B, whole x86 Look kernel14/304B. Сумма 25calls/142584B. Warmed pool hit не означает отсутствие Clone work и не является новым heap allocation. Три free относятся к snapshot allocations, возврат owned triple в pool не является heap free.

Loop imports и journals равны 0. Core revision меняется, prewarmed sparse importedRevision остаётся старой. После loop выполняется один actual Acquire на owner:1 либо 32imports и 2078×owners rows считаются отдельно, но их CPU входит в whole child. Нельзя скрывать это follow-up как бесплатный hit или вычитать unrelated timings ради «чистой стоимости clone». [Counted report](counts.json), [cost ledger](cost-ledger.json).

## Регрессии и provenance

Central15 suites/16 runs и existing SETANIM193+5+3cases в 3 configs PASS. Strict collector проверил 21 binary records,15 compiler dependencies,34 generators,73 raw log records и cleanup14 final private directories.1 superseded dev context учтён отдельно.102 negative protocol checks PASS, ранний 23-case dev result исключён до timing и заменён финальным 24-case source. Generator reverse proof относится к final compiled scaffold, raw-source hashes и actual compiler dependencies, а parent E0015 manifest явно имеет intermediate role. [Manifest](input-manifest.json), [protocol](protocol.json), [driver failure gates](protocol-driver-failures.json), [superseded](superseded-dev.json), [central](existing-components.json), [resource verifier](existing-resource-dependencies.json).

В текущем[component-logs](component-logs.json) все 146 присутствующих stdout/stderr payloads имеют `encoding=utf-8` и поля `path/sha256/bytes/encoding/content`. Для raw bytes следует UTF-8-encode `content`, затем проверить length=`bytes` и SHA-256=`sha256` без newline normalization. В этой итерации zlib+base64 не заявляется. Logs содержат metadata/results, коммерческие resource bytes не публикуются.

Окружение: WindowsServer26100/CommonKVM,4 logical CPU, MSVC14.52.37025 x86, WindowsSDK10.0.26100.0, Python3.15.2. Generated/actual sources, final fragments, compiler commands/dependencies, config/build IDs и binaries связаны [manifest](input-manifest.json). Whole kernel использует MSVC x86 arithmetic header без portable-math fallback. Это не проверка outer FP admission или всех Look методов.

## Предыдущая сборка

E0023 archive receipt проверен: `CODPORT-SP-native-game-runtime-E0023-windows-x86.zip`, SOURCE_SHA `01b285ac34c17784d1d95193b9196d63ff87a5ad`,3578404bytes,10files, SHA-256 `25e8d7e4ad09c1bc62956fc3a334dddab9d3f12ea1892dee6051c4c62b58b1c5`. CRC и module hashes подтверждены, packaging recovery не требуется. Это предыдущая accepted сборка с тем же src-tree eae7fc69, нового module build/archive E0024 нет. [Receipt](prior-build-receipt.json), [source/binary/config reference](production-build-reference.json). Full campaign/player lifecycle, GPU gameplay и полный активный SV тик сохраняют отдельные ограничения.

## Воспроизведение

Из корня репозитория в PowerShell/Python3. Build/output directories должны быть новыми или пустыми. Original resources извлекаются приватно, cleanup проверяется. `--timing` выбирает CPU-quiet, counted companion использует canonical binary.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_look_state_test.py --main "$main" --build-dir build/look-state-repeat/canonical
python tools/tests/run_actor_look_state_test.py --main "$main" --timing --build-dir build/look-state-repeat/cpu-quiet
python tools/tests/run_actor_look_state_test.py --main "$main" --asan --build-dir build/look-state-repeat/asan
python tools/tests/benchmark_actor_look_state.py --binary build/look-state-repeat/canonical/actor-look-state.exe --main "$main" --output-dir build/look-state-repeat/counts --queries 128 --rounds 1 --counted
python tools/tests/benchmark_actor_look_state.py --binary build/look-state-repeat/cpu-quiet/actor-look-state.exe --main "$main" --output-dir build/look-state-repeat/pilot --queries 50000 --pilot-only
python tools/tests/benchmark_actor_look_state.py --binary build/look-state-repeat/cpu-quiet/actor-look-state.exe --main "$main" --output-dir build/look-state-repeat/baseline --queries 50000 --rounds 6
```

Один runner по умолчанию исполняет только один fresh functional process с24cases. Принятые canonical4/quiet1/ASan1 — дополнительные свежие functional процессы соответствующих pinned binaries. Tiny1/32×N128 выполнялись root отдельно как benchmark subprocesses в каждой configuration, а не default runner. До timing отдельно закончить canonical/ASan/counts/SETANIM/central/resource checks, не запускать собственные тяжёлые jobs параллельно measurements. Pilot с любым CPU<1с сохраняется отдельно как CALIBRATION_TOO_SHORT; новый fixed N выбирается отдельной calibration, formal workload не меняется внутри серии.

Отдельное воспроизведение tiny checks повторяет actual native CLI из[components.json](components.json): `actor-look-state.exe benchmark 128 1` и `actor-look-state.exe benchmark 128 32`. Private asset context нужен и для ASan binary. Этот шаг выполняется до измерительной серии.

```powershell
@'
import json
from pathlib import Path
import sys
sys.path.insert(0, 'tools/tests')
import run_actor_look_state_test as suite
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure, windows_api
main = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main')
api = windows_api()
for config in ('canonical', 'cpu-quiet', 'asan'):
    build = (Path('build/look-state-repeat') / config).resolve()
    binary = build / 'actor-look-state.exe'
    manifest = json.loads((build / 'actor-look-state-source-manifest.json').read_text())
    output = (Path('build/look-state-repeat') / ('tiny-' + config)).resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = {'steps': [], 'resource_inputs': []}
    try:
        with prepare_setanim_assets(main, output, report) as cwd:
            for owners in (1, 32):
                step = measure([str(binary), 'benchmark', '128', str(owners)],
                               output, 'tiny-' + str(owners), api, cwd=cwd)
                report['steps'].append(step)
                if step['exit_code'] or Path(step['stderr']).read_bytes():
                    raise RuntimeError('Tiny Look child failed; logs retained')
                suite.validate_benchmark_output(Path(step['stdout']).read_text(),
                                                128, owners, manifest['timing'],
                                                manifest['build_id'])
        report['status'] = 'passed'
    finally:
        (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
'@ | python -
```

После timing отдельно воспроизвести adversarial protocol:

```powershell
python -B tools/tests/verify_actor_look_state_protocol.py --repo . --build-root build/native-game-runtime/iteration-0022/final --main "$main" --output build/look-protocol-repeat.json --scratch work/look-protocol-repeat --allow-native
```

`--build-root` относится к retained final canonical/cpu-quiet/asan builds этой итерации. Для новой сборки укажите её фактический root. Script сохраняет failed reports, отвергает wrong actual exit0 child, unexpected CLI, injected stderr и private manifest mismatch, проверяет asset cleanup. Эти инъекции — acceptance tests, не production failures. Source/code/retained binaries не меняются protocol verifier.

## Следующий отдельный proof

Следующий NGR-0202 — отдельный private64 proposal proof только для m.frame0/YAW_LIMITS, существующего native-on same-tick unmounted record. Нужна карта reads/writes/external calls и differential против exact dense baseline при ready0/1 с valid nodes, numeric/refusal/callback1/2/reset/reuse/revision-overflow/owner cases. До final fence live Look64, nodes/notify/names и revision должны оставаться прежними. Proposal защищается range/lifetime guard, после callback нельзя использовать освобождённый tree/notify или старый lease/epoch certificate. Успех публикует только 64bytes и один revision increment после всех проверок.

Первый будущий candidate должен сохранить full-tree validation, MG/resource/frame guards и fallback остальных путей, а также прежний stale importedRevision и отдельный follow-up Acquire. ActorXAnimAcceptMetadata не добавляется автоматически. Наивный direct whitelist ActorLookApply остаётся отвергнутым подходом: current Apply пишет live Look64 до callback2/final fence и может нарушить rollback. Public ABI/shared kernels/client/original GSC и simulation50 мс/20 Гц не меняются. Full Look VM/Session/source broker, active Step/pose/Face/MG/notetrack находятся вне этого baseline. Production patch в E0024 не выполнялся. [Конкретный план](look-limits-boundaries.md).
