# E0044 — bounded acceptance

ACCEPTED_SELECTED_NAMESPACE_CATALOG_LOOKUP_BOUNDED. Приняты 192 query groups / 104 namespace / 58 owner cases / 5 broader runs. SHA публикации указан в итоговом отчёте.

Parent: `55ebfe5ed75df0c6fe2cd614bfd23b8906633708`, control src-tree `9a8cbd364c1596a9f3c52b3db6bc90b5027a4b25`. Candidate src-tree: `e370a91fbdd0a1867ff5d4a0568aaa389c631a68`. Единственная production-правка — `move-delta-session.inc`: поиск каталога по выбранным именам; старый R211 fallback сохранён.

| Проверка | План | Итог root |
| --- | --- | --- |
| Новый query-компонент | 4 сборки × 48 групп = 192 | PASS |
| Namespace-регрессия | 2 новых candidate-сборки × 52 = 104 | PASS |
| RNG-owner | 2 новых main × 29 = 58, fresh 60 GAME objects | PASS |
| Existing GSC | 4 набора, 1 round, 4 compile / 5 native run steps | PASS |
| Полная Windows x86 сборка | ENGINE / GAME / CGAME / UI | PASS |

Первая query V1 попытка завершила native 48 групп, но runner отказал из-за неверного предположения о ненулевом первом Task serial. V1 сохранён; V2 требует ровно Task0. Итоговая матрица использует только свежие `*-v2` каталоги, [план](move-delta-catalog-case-plan.json).

Команды выполняются из репозитория в MSVC x86 environment; каждый новый прогон требует свежих каталогов. Ниже `$B` означает `build/native-game-runtime/iteration-0042`.

```powershell
$B = "build/native-game-runtime/iteration-0042"
python -B tools/tests/run_gsc_move_delta_catalog_test.py --build-dir "$B/control-plain-v2" --control
python -B tools/tests/run_gsc_move_delta_catalog_test.py --build-dir "$B/candidate-plain-v2"
python -B tools/tests/run_gsc_move_delta_catalog_test.py --build-dir "$B/candidate-asan-v2" --asan
python -B tools/tests/run_gsc_move_delta_catalog_test.py --build-dir "$B/control-asan-v2" --control --asan
python -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir "$B/namespace-regression-plain"
python -B tools/tests/run_gsc_declaration_namespace_test.py --build-dir "$B/namespace-regression-asan" --asan
python -B tools/tests/run_gsc_game_rng_owner_test.py --build-dir "$B/owner-plain" --game-build "$B/build-manifest.json"
python -B tools/tests/run_gsc_game_rng_owner_test.py --build-dir "$B/owner-asan" --asan --game-build "$B/build-manifest.json"
python -B tools/tests/run_native_game_runtime.py --build-dir "$B/regression" --suite gsc-compare --suite gsc-value --suite gsc-storage --suite gsc-frame --rounds 1
```

Последняя команда — внешний эквивалент. Root использует отдельный `run_existing_gsc_e44.py --go`: тот же driver/argv с bounded accounting, без изменения исходников, flags или проверок. Его собственный код, production inputs и raw отчёт пинятся в `regression-wrapper/report.json`; точная команда сохраняется там же.

Query-компонент компилирует новый main и три полных production GSC TU, исполняет настоящий VM→Session→R243 transport. Provider проверяет metadata и всегда возвращает0, не записывает delta; ожидаются terminal Session failure и нулевой output. Нет GameInit, MapReady, Actor/cohort или подставных private-state записей. ASan query/namespace охватывает main+3 GSC TU; owner ASan — только новый main, reused GAME objects не инструментированы. Полный GAME ASan, startup/campaign/full tick и ускорение не приняты. Шаг 50 мс / 20 Гц сохранён.

Новый ZIP/download для этого малого этапа не планируется. Предыдущий E0043 архив соответствует прежнему опубликованному SOURCE_SHA/src-tree и не является сборкой E0044.
