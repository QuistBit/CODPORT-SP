# E0038 — original campaign module metadata boundary

Read-only census для parent `6b1260f143ccb06b11f480124fbde7e5b94a4ed9`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Original GSC/BSP bytes читались в памяти, только metadata/hashes сохранены. GAME/native jobs, Ghidra, asset/GSC edits и production changes этим census не выполнялись. [Полный metadata JSON](campaign-module-metadata.json) · [Исходная E0035 localization](../iteration-0033/bootstrap-blockers.md)

## Результат и capacity

Все 16 installed Main PK3 содержат 49 BSP members / 49 casefold keys и 901 GSC members / 809 keys. Все 49 BSP имеют retail IBSP59 и проверенную entity lump 29. Для inventory выделены 33 пути без `/mp/` и 16 `/mp/` путей; это классификация resource paths, не утверждение, что все 33 являются обычными campaign missions. Во всех BSP вместе находятся 2117 `actor_*` classname declarations; MP пути actor declarations не содержат. Их suffixes дают 90 distinct raw и 90 distinct ASCII-lower module keys. В aitype directory имеется 113 GSC members / 113 keys, то есть 23 scripts не представлены прямым BSP classname; их dynamic usage не устанавливался.

Per-map максимум — 17 distinct raw/canonical modules в `maps/factory.bsp`, ниже [actual module capacity 32](../../../../../src/game/cod1_gsc/gsc_session.h#L644). Casefold не уменьшает per-map counts: actor suffix alias/collision groups не найдены. Глобальные 90 roots относятся ко всей установленной коллекции, а capacity действует на map host; объединять все 90 в одну таблицу или поднимать capacity этим census не обосновано. Число declarations, prepared modules, live Actors, spawners и одновременных allocations — разные величины.

Все 90 BSP module keys имеют original GSC member при case-insensitive lookup. Все suffixes соответствуют `[A-Za-z0-9_]`, длиной 1…44; uppercase `Actor_` prefix variants, punctuation/path separators и non-ASCII actor names не найдены. Baseline exact-lowercase domain нарушают только два stock classnames ниже. Source length bound 120, separators/empty/traversal/capacity guards по-прежнему нужны; stock census не разрешает расширять их произвольно.

| Stock classname | Occurrences | BSP paths | Original module |
|---|---:|---|---|
| `actor_ally_airborne_BAR` | 5 | carride, credits, powcamp | `aitype/ally_airborne_BAR.gsc` |
| `actor_ally_airborne_BAR_82nd` | 6 | burnville, dawnville | `aitype/ally_airborne_BAR_82nd.gsc` |

Первый resource — pak5.pk3, 2048 B, SHA `35bae24325ff70f60d35a0f0f560c1fa80bc467075bd31453ed02e04d1133deb`; второй — pak5.pk3, 2101 B, SHA `014f371bd117b38feef229604aa14ec6a6826e19683c4c85de111b976a2bb9d7`. Отдельных lowercase ZIP aliases нет. Полный aitype inventory также содержит `aitype/ally_airborne_snow_BAR.gsc`, не встретившийся прямым BSP classname. Это ещё один reason сохранять общий case rule, а не исправление двух имён whitelist.

## Все доступные non-mp map paths

| BSP member | actor declarations | Distinct raw suffixes | Distinct ASCII-lower suffixes |
|---|---:|---:|---:|
| `maps/airfield.bsp` | 27 | 3 | 3 |
| `maps/allied_start.bsp` | 0 | 0 | 0 |
| `maps/berlin.bsp` | 91 | 11 | 11 |
| `maps/brecourt.bsp` | 101 | 13 | 13 |
| `maps/burnville.bsp` | 122 | 12 | 12 |
| `maps/carride.bsp` | 83 | 13 | 13 |
| `maps/chateau.bsp` | 103 | 6 | 6 |
| `maps/credits.bsp` | 36 | 7 | 7 |
| `maps/dam.bsp` | 119 | 10 | 10 |
| `maps/dawnville.bsp` | 110 | 9 | 9 |
| `maps/factory.bsp` | 149 | 17 | 17 |
| `maps/hurtgen.bsp` | 68 | 8 | 8 |
| `maps/pathfinder.bsp` | 93 | 7 | 7 |
| `maps/pavlov.bsp` | 79 | 13 | 13 |
| `maps/pegasusday.bsp` | 81 | 14 | 14 |
| `maps/pegasusnight.bsp` | 58 | 14 | 14 |
| `maps/powcamp.bsp` | 98 | 15 | 15 |
| `maps/railyard.bsp` | 55 | 15 | 15 |
| `maps/redsquare.bsp` | 106 | 12 | 12 |
| `maps/rocket.bsp` | 89 | 9 | 9 |
| `maps/ru_stalingrad.bsp` | 0 | 0 | 0 |
| `maps/sewer.bsp` | 73 | 13 | 13 |
| `maps/ship.bsp` | 54 | 6 | 6 |
| `maps/stalingrad.bsp` | 131 | 5 | 5 |
| `maps/tankdrivecountry.bsp` | 13 | 2 | 2 |
| `maps/tankdrivetown.bsp` | 30 | 7 | 7 |
| `maps/training.bsp` | 11 | 3 | 3 |
| `maps/trainstation.bsp` | 68 | 15 | 15 |
| `maps/truckride.bsp` | 69 | 4 | 4 |
| `maps/uk_6ab.bsp` | 0 | 0 | 0 |
| `maps/uk_sas.bsp` | 0 | 0 | 0 |
| `maps/us_intro.bsp` | 0 | 0 | 0 |
| `maps/us_mid.bsp` | 0 | 0 | 0 |

Все 49 BSP records, entity-lump offsets/lengths/SHA, actor class counts/entity ordinals, raw/canonical roots и candidate script descriptors содержатся в JSON. В MP paths actor count 0. Присутствие `maps/pathfinder.bsp` здесь означает только metadata asset census, а не изменение Pathfinder subsystem.

## Filesystem identity и duplicate scripts

[FS_LoadZipFile](../../../../../src/qcommon/files.c#L1942) lowercases packed filenames; [FS_FilenameCompare](../../../../../src/qcommon/files.c#L1006) сравнивает ASCII case-insensitively и нормализует `\`/`:` separators. [FS_AddGameDirectory](../../../../../src/qcommon/files.c#L2687) сортирует PK3 и prepends search paths так, что поздний alphabetical archive перекрывает ранний. У этих 16 filenames нет special `sp_`/`mp_` pack-order branches. Metadata effective-member marker ограничен этим Main-only archive set, без fs_homepath/mod/loose overrides или снимка текущего live VFS.

У 113 aitype keys нет duplicate members, distinct-case aliases или конфликтующих payloads. Среди всех GSC обнаружены 77 duplicate FS-key groups; во всех raw member spelling одинаковый, а content hashes различаются из-за archive overrides. Case-only collisions ни среди GSC, ни среди actor module paths не найдены. Within-one-archive duplicate key не найден. Полные groups и archive-precedence candidate descriptors сохранены; нельзя вместо настоящего VFS выбирать первый произвольный ZIP member или игнорировать patch precedence.

Для наблюдённого ASCII aitype inventory lowercase module resource path обозначает тот же FS key и единственный original payload. Это filesystem-level обоснование для общего case-aligned admission. Оно **не доказывает** compiled VM module identity, function keys, import normalization, duplicate registration или ownership equivalence. Их проверяет отдельный actual-source/VM proof. Никакого runtime trace конкретного classname/branch, динамической частоты или campaign bootstrap acceptance данный static census не даёт.

## Parsing и сверка прежних witnesses

Retained generator в scratch `work/native-automation/iteration-0036/campaign_census.py` имеет SHA `ad9b34348887734fa4cf9475b93e2ca362f1d24cd431e146e26dad6a6270a06c`, совпадающий с JSON. Input bytes не сохраняются. ZIP CRC/content SHA проверены чтением каждого BSP/GSC member. Полный PK3 file SHA этим generator заново не вычисляется; archive names/sizes/entry counts и fresh per-member hashes не выдаются за новую full-archive byte attestation.

[Actual BSP parser](../../../../../src/qcommon/cod1_bsp.c#L260) читает header pairs в порядке length, offset. Generator проверяет retail lump29 bounds и использует [COM_ParseExt](../../../../../src/game/q_shared.c#L487) token model: whitespace/comments/quoted tokens без backslash-escape преобразования. Для classname берётся первое exact key, как [G_SpawnString](../../../../../src/game/g_spawn.c#L56). Duplicate classname key во всей коллекции не найден; max pairs на entity — 18. Это metadata parser в данном original input domain, не новая реализация ENGINE parser или утверждение прохождения всех GAME admission paths.

Training повторил 11 actor declarations / 3 modules, BSP SHA `578de844172916ab49949bb3ccadd67eeaf2589e7ce800d320116d22d0aca665`, entity lump SHA `a677830c51a97a29528adc9af30391bad895f57b900c1608df9c7b48ad6a8623`. Burnville повторил 122 / 12, BSP SHA `a137d5e9c0ba09b592aa45dc4ed87e278aba3388e28b56b2ef1f1e0a82c51c84`, lump SHA `9e98000c855cd0a8fde54b07aedd3f66fdb34c6462751a457bf9099915a4cf22`; первый baseline grammar refusal остаётся classname `actor_ally_airborne_BAR_82nd`, entity ordinal 2000. Это независимая metadata/source localization прежнего отказа, не новый native receipt.

Первый metadata-only запуск generator перепутал length/offset и остановился на token-domain check до записи JSON. Source order исправлен по actual parser; прежний script сохранён в scratch как `campaign_census-v1.py`. Ни resource payload, ни GAME/native state этот отказ не изменял. Финальный census завершился; production implementation и runtime results оцениваются отдельно.
