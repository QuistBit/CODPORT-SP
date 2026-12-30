# E0045 — bounded acceptance

ACCEPTED_EXPLICIT_GAME_DECLARATION_INTAKE_BOUNDED. Итог root: 64 parser / 8 header mains / 104 namespace / 96 query / 58 owner / 5 ENGINE observations / 5 broader runs.

Parent `36b87b1aae11124c17909a903f05f91da68b670b`, control src-tree `e370a91fbdd0a1867ff5d4a0568aaa389c631a68`; candidate `abbb8e29e5068750709237c68cd8a3c802407233`. Пять GAME-private файлов вводят отдельный канонический `g_cod1GscDeclarationTrees`: по умолчанию пусто, от 1 до 8 имён, максимум 511 байт, read/capture capacity 514. Это отдельный metadata selector; существующий `g_cod1GscMoveDelta` остаётся независимым.

Реальный ENGINE прошёл обычный `GameInit → BSP cursor/prepass → early mode43` без подстановки MapReady, epoch, Actor или cohort. Все пять процессов завершились с exit0, без timeout, с reaping и post-input verification; 16 оригинальных PK3 до/после совпали. `EXECUTED` означает выполнение ограниченного наблюдения.

| ENGINE case | Наблюдение по фактическим отчётам |
| --- | --- |
| baseline: пусто / R129=0 | Нет новых intake/provider markers; прежний GetMoveDelta preflight refusal, строка 752 |
| namespace: generic_human / R129=0 | Один реальный ATR: 82787 байт, FNV `89d4545e`, epoch1/receipt1/early1; GetMoveDelta по-прежнему refused на строке 752 |
| provider: generic_human / R129=1 | Тот же intake и реальный bank/provider selected; следующий фактический preflight refusal — `isAI`, строка 96; runtime не сообщает module |
| invalid: generic_human, / R129=0 | Нет resource/namespace/provider success markers; отказ некорректной CSV source-квалифицирован |
| missing: отсутствующий ATR / R129=0 | Нет success markers; отсутствие member проверено во всех 16 PK3, VFS-отказ source-квалифицирован |

Проверен настоящий intake только `generic_human`. Это не выполнение delta, Actor construct/start, connected player, startup/campaign/full tick или прохождение кампании. Использован известный E0029 ENGINE с новым GAME; свежий packaged ENGINE этим наблюдением не квалифицирован. Исходные GSC/ATR/BSP не менялись и не подменялись.

| Остальные проверки | Объём | Итоговая приёмка |
| --- | --- | --- |
| Parser header | 32 cases × plain/ASan = 64 | PASS |
| Config/lane/owner/default headers | 4 mains × 2 configurations | PASS |
| Existing namespace/query/owner | 104 / 96 / 58 cases | PASS |
| Parser protocol | 20 output rejects, 6 exact restores, 2 CLI, 2 comparisons | PASS |
| ENGINE/GAME/CGAME/UI | fresh 60 GAME objects, actual Source/Include readsets | PASS |

В config-тесте исправлен ранее пропущенный float32 key и добавлен новый key; [точный inverse proof](config-test-maintenance.json) отделяет это обслуживание устаревшего теста от production-регрессии.

Root выполняет в MSVC x86 environment:

```powershell
$B = "build/native-game-runtime/iteration-0043"
python -B tools/tests/run_gsc_declaration_trees_test.py --build-dir "$B/declaration-trees-plain"
python -B tools/tests/run_gsc_declaration_trees_test.py --build-dir "$B/declaration-trees-asan" --asan
```

Требуются свежие каталоги. Root helper `run_declaration_engine_e45.py --go --case CASE --build-manifest B/build-manifest.json --output FRESH` использует пять значений CASE из [плана](engine-case-plan.json). Полные собственные CFG находятся в каждом `engine-*/profile/main/ngr_declaration_probe.cfg`. Остальные источники команд и pinned reports задаёт [finalizer plan](finalizer-plan.json).

Raw ENGINE console logs остаются только на VPS. В Git нельзя помещать их содержимое, включая compressed/encoded pack: для всего `engine-*` разрешены безопасные report.json и собственные CFG, а raw logs/runtime binaries — только opaque hashes. Печатные markers выше содержат только диагностическую metadata.

Шаг 50 мс / 20 Гц сохранён. CPU/wall/memory учитываются для функциональных children отдельно; ускорение и 2 мс tick не измерены. Parser ASan охватывает standalone mains/inline headers, query/namespace ASan — main и 3 GSC TU, owner ASan — только новый main с plain GAME objects. После публикации предусмотрен новый тестовый ZIP E0045 из свежих четырёх модулей; ссылка и SHA будут указаны во внешней receipt. Сам packaged ENGINE не проходил runtime-проверку этим наблюдением. E0043 архив относится к прежним исходникам.
