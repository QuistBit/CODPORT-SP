# E0026 — production Look64 experiment

E0026 **ACCEPTED**, NGR-0203 DONE. Parent `5b08f2e37e083799553437326b48bf6c88087058`, control src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`, принят candidate `f0c1edaf5900c40a11e7094f2b9f03e78fa92554`. Semantic/source/ASan/performance/full-build/graph/collector gates PASS. [Критерии до patch/timing](acceptance.md) · [Решение](decision.json) · [Итог](validation-summary.json)

Принят actual-source private64 staging без dense Clone на narrow native-on same-tick unmounted/non-detached frame=0 YAW_LIMITS. Изменены только два private Generic/Look .inc. Сохранены dense validation, MG/resource/frame guards, оба callbacks/final fence, captured triple/proposal ranges, borrowed cleanup и stale sparse importedRevision. E0025 overlay не подменяет production candidate, generator компилирует точный source-patched Core. Bounded API/writer и pointer-observability ограничения сохранены, raw private writes без revision не объявляются эквивалентными. [Source proof](production-source-body-proof.json) · [Границы](production-look-boundaries.md) · [Прежний proof](../iteration-0023/README.md)

До timing прошли 16 actual-source builds и 26 semantic children — proof12, tiny benchmark8, прежний SETANIM6. Proof каждой стороны прошёл canonical×4, quiet×1 и ASan×1, каждый с 24 inherited и 32 новыми cases. Все 31 permitted-API return/order/digest совпали, один raw-private-write counterexample сохранил ожидаемое различие. Полные owned state/GAME records, privacy после callback reset и borrowed cleanup проверены. Generation/serial injection не считается full recreate/slot reuse, resource_guard отказывает в Build с нулём callbacks и не подтверждает late active-assets path. Outer LookInvoke/VM/Session, E15 controller/resource authorities, campaign и полный тик за scope. [Control](components-control.json) · [Candidate](components-candidate.json) · [Before timing](before-timing.json)

## CPU, wall и память

Fixed N100000 выбран отдельным pilot до formal. Formal — 32 children/3200000 операций, 8 AB/BA пар каждой 1/32-owner cell, minimum child CPU2,5 с. Главный gate каждой cell — paired median CPU≤−3% и ≥6/8 wins, peakWS/pagefile candidate≤control maximum+1 MiB. Все gates PASS, альтернативный ARCHITECTURAL_ONLY не использован.

| Owners | CPU control→candidate, мкс/op | Median paired CPU delta | Wins | Wall control→candidate, мкс/op |
|---|---:|---:|---:|---:|
| 1 | 39,843750→27,890625 | −31,291349% | 8/8 | 40,886315→28,367770 |
| 32 | 56,953125→35,468750 | −36,062599% | 8/8 | 58,337786→36,550112 |

| Owners | Paired CPU delta range | Max peakWS control→candidate, B | Max pagefile control→candidate, B |
|---|---:|---:|---:|
| 1 | −34,843206…−25,431034% | 10731520→10534912 | 16101376→15839232 |
| 32 | −40,935673…−33,006536% | 24530944→24358912 | 24514560→24252416 |

GetProcessTimes user+kernel CPU и отдельные wall/peak memory относятся ко всему child. Входят parsing/setup/prime/request formation/loop/checksum/full final oracle/follow-up Acquire/import/cleanup, PK3 extraction вне child. Paired delta median не равен отношению независимых CPU medians. Memory columns — максимумы process peaks. Это component gain в указанном workload, не isolated handler/Clone CPU, full tick/FPS или original equivalence. Разброс VPS сохранён без удаления samples. [Paired/raw data](paired.json) · [Pilot](pilot.json)

Final counted4 подтвердил Clone0 против1 и 23 explicit copy requests/17808 B против25/142584 B. Три snapshot allocations/17088 B, 2078 requested validation rows и два callbacks сохранены. В loop нет imports, отдельный follow-up reconciliation сохранён и входит в whole child CPU. Explicit copies не включают весь compiler traffic, requested rows не являются physical reads. [Counts](counts.json)

Central15 suites/16 runs, 574 typed checks, 4 actual CLI refusals и 2 real driver failures до assets PASS. Collector сохранил 35 binary records, 26 dependency manifests, 71 generators и 119 raw log records, подтвердил cleanup21 final private contexts. Два superseded reports и contexts учтены отдельно, один counted report отражает исправленную Path/hash postcheck ошибку driver, не production отказ. [Protocol](protocol.json) · [Central](central.json) · [Manifest](input-manifest.json) · [Superseded](superseded-dev.json)

В [component logs](component-logs.json) все 238 stdout/stderr payloads имеют encoding=utf-8. Raw bytes восстанавливаются UTF-8 encoding поля content, затем проверяются bytes/SHA256 без newline normalization. Input manifest связывает вынесенные compiler-dependency/generator metadata files через SHA references, эти файлы сохраняются вместе с индексом. Коммерческие resource bytes не публикуются.

## Полная сборка и graph recipe

Полная четырёхмодульная MSVC x86 сборка PASS, обе copied production .inc и emitted GAME dependencies соответствуют candidate. Fresh reproduction output directories обязательны. Фактический source/build manifest сохраняет commands/config/hashes.

```powershell
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1 -Output build/native-game-runtime/iteration-0024/windows-x86
python tools/tests/run_native_game_probe.py --runtime build/native-game-runtime/iteration-0024/windows-x86/bin --game 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty' --output build/native-game-runtime/iteration-0024/graph-smoke --timeout 120
```

Source manifest связывает обе changed/copied production inputs с candidate f0c1edaf, а не только HEAD:src до commit. Graph report отдельно фиксирует runtime_build_source. Graph exit0 принят как GRAPH_PUBLISHED_CONTINUATION_REFUSED, receipt1/nodes199/links2234/BeginRefs20/target2 и прежний maps/_load:51 refusal/noSession. Это bounded publication, не кампания или полный активный тик. [Build](build-manifest.json) · [Graph](graph-smoke.json)

| Модуль | Bytes | SHA256 |
|---|---:|---|
| WolfSP.exe | 1985536 | `38441aadf3f7091525462b5c806eb208b32939d15343fdef926754ad8bf43677` |
| qagamex86.dll | 3973120 | `85796330505060b88d7b7bf700f98a15ebe9b76fe0cdf5aec832cdc252a75bfb` |
| cgamex86.dll | 1221632 | `a4b57ef4bfb7b82c238efbe42cf32ea0f49f88377c5eeb31944033179a221a22` |
| uix86.dll | 318976 | `6be15fb99810fa01f699ff45ec8258d9a8b1536f43f0147f3d9ea606c529f2d1` |

Текущие проверенные recipe pins — `tools/build_windows.ps1` SHA256 `098a803f26b7bc754215b657bd53daf95084f73c08247b50d079b040a9605561`, `tools/windows-x86.json` `cce70aeea6461902d9b1cfc9212a0f95a68071ea6f298015497bcb89142269f4`, `tools/windows-headers.json` `3ed705f951179fd23eb590a11e7795a909a83accce653accd7ef11fb3eb22b95`, `tools/tests/run_native_game_probe.py` `11044ac78ba09143b689514f84f7afa3c72c3e9c88a4df95a1129987b6779075`. Перед фактическим запуском они связываются с новым build manifest.

После принятия и source publication упаковка `CODPORT-SP-native-game-runtime-E0026-windows-x86.zip` должна проверять actual full SOURCE_SHA, HEAD/origin/src identity, module/config hashes и ZIP CRC. E0023 scratch packager является шаблоном с другими evidence/criteria, его нельзя запускать неизменённым. Коммерческие ресурсы и OpenAL не включаются, actual archive SHA неизвестен до создания. Campaign/player lifecycle и r236 pose blocker сохраняются отдельно.

Gameplay parameters: `+set sv_fps 20 +set g_cod1GscStackVm 1 +set sv_framerate_smoothing 1 +set g_cod1FrameProfile 1 +set sv_gscTickProfile 1 +set logfile 2 +set com_asyncLog 1`. Проверить Look limits ready0/ready1/no-op, события, callback refusals/reentry, deletion/reuse/reset, AnimTree/notify/names, transitions/save-load и полный активный SV тик отдельно. Шаг 50 мс / 20 Гц сохранён.

## Воспроизведение компоненты

Из корня candidate repo в MSVC x86 environment. Default runner компилирует proof и запускает один functional child с 24+32 cases. `--benchmark` выбирает другой fixture и по умолчанию запускает tiny128 только для одного owner, не оба. `--timing` у proof остаётся semantic quiet, для performance нужен режим benchmark. Все directories должны быть новыми или пустыми.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$main = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main'
python tools/tests/run_actor_look_candidate_test.py --candidate --main "$main" --build-dir build/look64-repeat/proof-canonical
python tools/tests/run_actor_look_candidate_test.py --candidate --timing --main "$main" --build-dir build/look64-repeat/proof-quiet
python tools/tests/run_actor_look_candidate_test.py --candidate --asan --main "$main" --build-dir build/look64-repeat/proof-asan
python tools/tests/run_actor_look_candidate_test.py --candidate --benchmark --main "$main" --build-dir build/look64-repeat/benchmark-counted
python tools/tests/run_actor_look_candidate_test.py --candidate --benchmark --timing --main "$main" --build-dir build/look64-repeat/benchmark-cpu-quiet
python tools/tests/run_actor_look_candidate_test.py --candidate --setanim --main "$main" --build-dir build/look64-repeat/setanim-canonical
```

Для control нужны isolated parent production sources `5b08f2e37e083799553437326b48bf6c88087058` и те же adapter tools/hashes, сборка без `--candidate`. Нельзя пересобрать control из candidate checkout. Runner сверяет requested side с actual source и не накладывает production overlay. Повторить canonical/quiet/ASan и SETANIM configs каждой стороны, accepted proof canonical×4/quiet×1/ASan×1 —12 fresh processes. Actual commands и binary/manifest hashes сохранены в component reports.

Ниже используются retained binaries принятой серии. Для новой серии заменить пути на соответствующие свежие pinned builds. Counted companion выполняет обе owner cells, pilot и formal используют отдельные output directories.

```powershell
$controlCounted = 'build/native-game-runtime/iteration-0024/control/benchmark/canonical/actor-look-candidate.exe'
$candidateCounted = 'build/native-game-runtime/iteration-0024/candidate/benchmark/canonical/actor-look-candidate.exe'
python tools/tests/benchmark_actor_look_candidate.py --control "$controlCounted" --candidate "$candidateCounted" --main "$main" --output-dir build/look64-repeat/counts --queries 128 --counted
$control = 'build/native-game-runtime/iteration-0024/control/benchmark/cpu-quiet/actor-look-candidate.exe'
$candidate = 'build/native-game-runtime/iteration-0024/candidate/benchmark/cpu-quiet/actor-look-candidate.exe'
python tools/tests/benchmark_actor_look_candidate.py --control "$control" --candidate "$candidate" --main "$main" --output-dir build/look64-repeat/pilot --queries 100000 --pairs 8 --pilot-only
python tools/tests/benchmark_actor_look_candidate.py --control "$control" --candidate "$candidate" --main "$main" --output-dir build/look64-repeat/paired --queries 100000 --pairs 8
```

До timing завершить semantic/ASan/counts/central/resource checks, не запускать собственные тяжёлые jobs параллельно measurements. Original ATR/clip data извлекаются приватно, cleanup проверяется. Protocol fault injections проверяют validation gate, не являются production failures, их actual commands/failed reports закреплены в [protocol.json](protocol.json).

Следующий NGR-0204 начинается после проверки source/archive receipt E0026 и отдельно картирует consumers и измеряет follow-up Acquire/import. Identity/lease/revision/closure/generation/lifetime proof applicability существующего ActorXAnimAcceptMetadata требуется до нового patch. Frequency/cost не выводятся из одного end-of-benchmark follow-up, sparse staleness в E0026 намеренно сохранена. Automatic certificate accept не внедрён.
