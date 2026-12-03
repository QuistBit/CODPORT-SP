# E0027 — metadata/import map, cost и bounded proof

E0027 **ACCEPTED_BOUNDED_IMPORT_EXPERIMENT**, NGR-0204 DONE. Parent `2bd1c3f3ede2678336942ecbb159e3c69820be59`, production src-tree `f0c1edaf5900c40a11e7094f2b9f03e78fa92554` неизменён. Production_ready/production_speed_claim=false, experimental wrapper не входит в DLL. Автоматизация PAUSED по запросу пользователя. [Приёмка до runtime](acceptance.md) · [Решение](decision.json) · [Итог](validation-summary.json)

## Область и гипотеза

Приняты actual consumer map, defined Look→Acquire cost и bounded applicability существующего ActorXAnimAcceptMetadata. Обе стороны исполняют одну production revision. Experimental capture/postvalidation wrapper находится вне Core, это не production реализация. Primary18 cases и supplementary4 cases прошли по12 functional children,12 actual-source builds, canonical/quiet/ASan, tiny12/CLI12 и counted4 PASS. Сравнены dense/sparse logical rows, server/client clocks, flags, edges, physical generations/tree revisions и доступные NamedActive/NamedPending/NotifyDrain consumers с настоящим stock bank. Controller/pose/VM/campaign без actual runtime proof не объявляются проверенными. [Components](components.json) · [Edges](edges.json) · [Consumer map](import-consumer-map.md) · [Certificate boundary](metadata-certificate-boundaries.md)

Сохранены identity/full lease/generic/native tree revision/importChecked/closure/command/generation guards, прежний fallback/refusal и private lifetime. Native tree.revision==UINT64_MAX edge проверен: stale Acquire отказывает в C1XAnimApply даже без changed rows, blind retag меняет ответ, guarded wrapper оставляет fallback. False certificate flags не повышаются до true. Реальные ordinal/revision/generation differences не нормализуются. Future production descriptor/private accessibility и callback-free commit callsite остаются отдельным proof, из этого эксперимента patch не следует.

## Метод измерения

Одна операция содержит actual Look command и actual Acquire, одинаковый owner schedule1/32 и resources. Control не оплачивает experimental capture/checks, experimental включает их стоимость. Counted companion наблюдает реальные Acquire entries, import-loop iterations и completed imports, CPU-quiet не пишет hot counters.

Pilot N50000 дал CPU4,40625/1,421875/4,984375/1,984375 с и закрепил N. Formal PASS/EXPERIMENT_MEASURED:32 children/1600000 операций,8 AB/BA пар каждой cell, minimum CPU1,34375 с. Whole-child user+kernel CPU и отдельные wall/peak memory включают bank parsing/setup/prime/request formation/loop/checksum/full sparse+dense oracle/cleanup, PK3 extraction вне child. Control не оплачивает experimental capture/checks, experiment включает их стоимость. Измеренное различие относится к обёртке и defined workload, не production speedup, целому consumer или full SV tick.

| Owners | CPU control→experiment, мкс/op | Median paired CPU delta | Lower experimental CPU | Wall control→experiment, мкс/op |
|---|---:|---:|---:|---:|
| 1 | 92,968750→30,781250 | −67,633229% | 8/8 | 94,086953→31,446634 |
| 32 | 109,843750→38,593750 | −66,328089% | 8/8 | 110,768951→39,127563 |

| Owners | Paired CPU delta range | Max peakWS control→experiment, B | Max pagefile control→experiment, B |
|---|---:|---:|---:|
| 1 | −70,945946…−65,084746% | 16371712→16375808 | 28618752→28622848 |
| 32 | −68,975904…−61,414791% | 30699520→30699520 | 37072896→37072896 |

Paired delta median не равен отношению независимых medians, память — максимумы process peaks. Все samples сохранены, другой E0026 workload не вычитается для «чистой цены Acquire». [Paired/raw data](paired.json) · [Pilot](pilot.json)

В hot workload обе стороны делают один Acquire на операцию. Control выполняет один import/2078 actual iterations, experiment guarded retag —0. Copy ledger control12491 requests/67680 B против experiment23/17808 B. Дополнительные12468 requests —шесть четырёхбайтовых finite checks каждого из2078 nodes. Это source requests, не весь compiler/physical traffic. Full Look validation2078, snapshot allocations3/17088 B и callbacks2 сохраняются. [Counts](counts.json)

Collector PASS:31 binary records,22 dependency manifests,91 generator manifests,133 raw log records и cleanup17 final private contexts,15 из них с48 original resources. Четыре superseded reports/contexts отдельно, включая ранний control copy-ledger expectation. [Manifest](input-manifest.json) · [Superseded](superseded-dev.json) · [Independent audit](final-audit.md) · [Central15/16](central.json)

Compiler/generator metadata, actual commands и hashes связываются с index через SHA references. Raw logs восстанавливаются по объявленному encoding/content и проверяются по raw bytes/SHA без newline normalization. Коммерческие resource payloads не публикуются.

## Частота и следующий gate

Статический archive-only census нашёл один native-token site setlookatyawlimits в SetLookAnims/look.gsc:521. Caller lookAtTarget:210 находится внутри while/wait, поэтому init-only не доказан. Но число actors, branch firing и calls/SV tick не установлены. Loop census не обосновывает automatic metadata accept или отдельный production speed claim.

Новый production этап не принят. Автоматизация PAUSED, никаких новых итераций до явного возобновления. Первым resume действием проверить актуальную published/source вершину и E0027 source/archive/download receipt, включая срок ссылки: доставка уже может быть завершена. Затем учитывать новое указание пользователя, а не начинать обязательный research или automatic metadata integration. Campaign/player lifecycle, r236 pose и полный активный тик сохраняют blockers. [Pause evidence](automation-pause.json)

## Прежняя сборка

E0026 receipt/ZIP проверен read-only: SourceSHA `2bd1c3f3ede2678336942ecbb159e3c69820be59`, SHA256 `410691d55f81f7b83d1603f946c546b805aef1dde59bb5ba1a82407b3676105b`, размер 3575914 B, 10 unique entries. CRC/source manifest/четыре module hashes PASS, commercial resources/OpenAL отсутствуют, binary не запускался. [Archive verification](prior-build-receipt.json) · [Build reference](production-build-reference.json)

## Свежая сборка и post-commit доставка

По позднейшему запросу пользователя fresh four-module MSVC x86 compile неизменённого production выполнен, PASS. Это явное дополнение к первоначальному плану без изменения runtime/measurement gates. Actual copied inputs/emitted GAME dependencies проверены. Experimental wrapper не входит в DLL, production_ready/production_speed_claim=false. Прежняя runtime проверка E0026 того же source не заявляется как новый gameplay run свежих binaries. [Fresh build manifest](build-manifest.json)

| Модуль | Bytes | SHA256 |
|---|---:|---|
| WolfSP.exe | 1985536 | `92b2e9a158ff0f9c49cfba7f09a9c2790ff572b5d2a2335555de2349945b04f8` |
| qagamex86.dll | 3973120 | `6f6faeed8dc07e5a1ff2e8ba48fc79ffdb7f5f1ebc16ba89ca49ad2558e02f22` |
| cgamex86.dll | 1221632 | `2ae0720bab503c287121fb781fd9189b83c54473421a220a0da58ef80225ab67` |
| uix86.dll | 318976 | `22325a2eb2c3735fa4cd01a7cb17628c398da31654a81fc40d9f7bd3ecedb5c3` |

Fresh build воспроизводится из repo командой `powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/native-game-runtime/iteration-0025/windows-x86`, в новом output directory. Gameplay parameters: `+set sv_fps 20 +set g_cod1GscStackVm 1 +set sv_framerate_smoothing 1 +set g_cod1FrameProfile 1 +set sv_gscTickProfile 1 +set logfile 2 +set com_asyncLog 1`. Проверки campaign/Look events/ownership/reset/reuse/save-load/full tick отдельно, шаг50мс/20Гц сохранён.

Root выполняет post-commit source publication и упаковку `CODPORT-SP-native-game-runtime-E0027-windows-x86.zip` с actual SOURCE_SHA, module hashes/config и без commercial resources/OpenAL. Authoritative local outputs —ZIP, JSON sidecar и download receipt с actual URL/сроком/hash. Неизвестный commit/archive hash или URL здесь не задаётся, новый run не нужен для завершения доставки. API/TOML уже PAUSED, 30-minute schedule сохранён.

## Воспроизведение компоненты

Из repo в MSVC x86 environment, directories новые/пустые. Primary runner по умолчанию запускает один functional18 child, не accepted четыре canonical repeats или обе tiny owner cells. Те же binaries поддерживают benchmark argv, CPU-quiet выбирается `--timing`. Edge runner сам собирает обе стороны/три configs и запускает12 fresh children с4cases.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_look_metadata_test.py --main "$main" --build-dir build/metadata-repeat/control
python tools/tests/run_actor_look_metadata_test.py --experimental --main "$main" --build-dir build/metadata-repeat/experiment
python tools/tests/run_actor_look_metadata_test.py --timing --main "$main" --build-dir build/metadata-repeat/control-quiet
python tools/tests/run_actor_look_metadata_test.py --experimental --timing --main "$main" --build-dir build/metadata-repeat/experiment-quiet
python tools/tests/run_actor_look_metadata_test.py --asan --main "$main" --build-dir build/metadata-repeat/control-asan
python tools/tests/run_actor_look_metadata_test.py --experimental --asan --main "$main" --build-dir build/metadata-repeat/experiment-asan
python tools/tests/run_actor_look_metadata_edges_test.py --main "$main" --build-root build/metadata-repeat/edges --output build/metadata-repeat/edges-report.json
```

Formal повтор использует retained binaries ниже либо новые соответствующие pinned builds. Counted companion запускается отдельно на counted binaries, timing —после всех compilation/semantic/ASan jobs. Собственных тяжёлых jobs параллельно measurements нет.

```powershell
$control = 'build/native-game-runtime/iteration-0025/final-v2/cpu-quiet/control/actor-look-metadata.exe'
$experiment = 'build/native-game-runtime/iteration-0025/final-v2/cpu-quiet/experiment/actor-look-metadata.exe'
python tools/tests/benchmark_actor_look_metadata.py --control "$control" --experiment "$experiment" --main "$main" --output-dir build/metadata-repeat/pilot --queries 50000 --pairs 8 --pilot-only
python tools/tests/benchmark_actor_look_metadata.py --control "$control" --experiment "$experiment" --main "$main" --output-dir build/metadata-repeat/paired --queries 50000 --pairs 8
```

Counted вариант использует canonical control/experiment builds и тот же driver с `--counted --queries 128`. Actual CLI refusals и raw commands закреплены в components/edges reports, injections проверяют validation gate, не production failures. Original resources извлекаются приватно, cleanup подтверждён.
