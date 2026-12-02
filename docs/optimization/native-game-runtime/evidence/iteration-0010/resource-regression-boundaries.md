# Интеграция original-resource regression

Аудит интеграции относится к HEAD `ad2b52c11b9af227a3e5efd0517ae11d27f92065`. Цель E0012/NGR-0604 — автоматизировать уже принятые E0010 witness/group проверки в central runner. Production и numeric kernels не меняются; исходная численная эквивалентность заново не исследуется. Это не полный GAME, внешний provider/owner chain либо campaign acceptance.

## Принятые входы и команды

Источник expected metadata — [original-resources.json E0010](../iteration-0008/original-resources.json), архивный [replay.json](../../../evidence/native-actor-runtime/stage-2b/paired/cost/replay.json) и существующие C/runners. Witness имеет 26092 bytes, SHA-256 `c45e57db047ed23cfa0e763431e4284db0ea2f96d2f22a4efedb8f5e3a3d2b9a`; prefix фиксирует tick25000, owner199/228, kind3, models4, TAG_EYE index77, bones104. Из witness нужны восемь проверенных model/parts ресурсов. Group дополнительно использует 84 stock clips из принятого E0010 списка с archive/path/bytes/hash.

[`run_dobj_bone_query_test.py`](../../../../../tools/tests/run_dobj_bone_query_test.py) принимает `--main`, извлекает model/parts и запускает bone C с **`--witness`**. [`run_dobj_group_provider_test.py`](../../../../../tools/tests/run_dobj_group_provider_test.py) исторически принимает Main позиционно, получает 84 имени через отдельный EXE `--names`, затем запускает actual group regression без аргументов. Central `--main` может адаптировать эти существующие interfaces без изменения numeric tests.

Отсутствие `--main` сохраняет прежний asset-free default. Явно запрошенный original-resource suite без Main либо с непригодным Main должен завершиться явным ненулевым отказом, а не silent skip/PASS. Фактический selected suite set и путь Main записываются в report; наличие флага не является доказательством чтения нужных assets.

## Защита от ложного PASS

[`dobj_bone_query_test.c:199–203`](../../../../../tools/tests/dobj_bone_query_test.c#L199) всегда выполняет synthetic checks, но включает original witness только при exact `argc==2 && argv[1]=="--witness"`. Неправильный аргумент может дать exit0 без witness. Поэтому приёмка требует и exit0, и ровно одного ожидаемого Training результата:

`Training tick=25000 owner=199/228 TAG_EYE index=77: 9 cold rows, 0 on repeat, 104/104 model rows and recorded world matrix bit-exact`

Для group [`main:104–143`](../../../../../tools/tests/dobj_group_provider_test.c#L104) нужен actual regression outcome, а не успешный names-only exit:

`3 GAME providers, 8 poses x 104 physical bones, 84 stock clips: bit-exact model q/matrices and world tags; fire-only phase changed 103 matrices with identical generic weights`

Групповые значения/два owner slots являются прежними controlled inputs C fixture; этот marker не подтверждает, что captured Training actor действительно монтировал MG. Результаты означают ту же принятую component boundary, теперь исполняемую central driver.

## Integrity и временные файлы

До C run нужно обязательно проверить witness SHA/header, model/parts hashes и полный accepted 84-clip set. Старый `extract` использовал Python `assert` для части проверок; при `python -O`/`PYTHONOPTIMIZE` они исчезают. Интеграционный trust boundary требует явных исключений либо обязательной независимой hash/metadata validation, не assert-only integrity. Сравнение нового bytes только с подменённым вместе с ним receipt не подтверждает принятый witness.

Names phase должна дать 84 непустых ожидаемых имени в прежнем порядке, без пропущенных, повторных или посторонних записей. PK3 selection должен сохранять определённый case-insensitive lookup/override порядок либо использовать явно принятый archive receipt; actual archive/member и hash записываются. Неподходящий, отсутствующий либо несовпавший asset нельзя заменять похожим model/clip. Успешный decoder не заменяет accepted byte identity.

Witness.bin, `.model`, `.parts`, `.clip` располагаются в отдельном временном directory и удаляются при успешном run, extraction/hash failure и runtime refusal. Retained directory сохраняет EXE, compiler dependency JSON, команды, stdout/stderr и **metadata**, не извлечённые коммерческие bytes. Нужен отдельный runtime cwd при сохранении логов в retained directory; absolute EXE path не зависит от того, где лежат inputs. Cleanup затрагивает только созданную данной операцией temp directory; существующие пользовательские файлы и PK3 остаются read-only.

Измерение сохраняет прежнюю Win32 direct-child CPU/wall/peak-memory область. Extraction выполняется отдельно, setup внутри C входит в child. Такие короткие функциональные runs не являются доказательством ускорения или времени полного server tick.

## Воспроизводимость и отрицательные проверки

Обязательны source HEAD/diff/driver hashes, compiler arguments/configuration, PE x86 и binary SHA, `/sourceDependencies` для обоих actual C builds с проверкой существования корректного dependency JSON, resource/receipt/witness metadata и raw logs каждого раунда. Group nested include `dobj_bone_query_test.c` и production headers должны присутствовать в полной зависимости; короткий вручную перечисленный source tuple её не заменяет.

Значимые negative cases для integration:

- Явно выбран resource suite без `--main`, отсутствующий Main, Main без PK3.
- Valid ZIP без нужного resource; неверный archive/member либо valid-format content с неправильным SHA.
- Несовпавший witness/receipt или испорченный/truncated witness; отказ сохраняется при Python optimization.
- Неполные/повторные/неожиданные group names и пропущенный либо изменённый один из 84 clips.
- Exit0 synthetic-only bone invocation с неправильным аргументом, names-only group invocation, отсутствующий/неверный marker: central report должен быть failed.
- Ошибка после частичной extraction либо child failure: nonzero result, сохранённый failed report/logs, temp inputs удалены; existing retained files не перезаписываются.

Успешная приёмка — обе resource suites с exact markers/hashes и полным report плюс сохранённый прежний набор без assets. ASan относится к тому же C scope. Коммерческие ресурсы не попадают в публикуемые evidence/архивы; новое доказательство полного startup, save/load, owner/reentry и кампании этим этапом не создаётся. Аудитор не запускал компиляции или CPU-heavy jobs и владеет только этим новым evidence-файлом.

## Read-only review интеграции

В новой реализации `native_game_resource_suites.py` независимые explicit hash/header checks дополняют прежний assert-based extractor; output gates требуют exact markers. `ExitStack` и context manager сохраняют resource-inputs metadata при preparation/runtime/marker failure и затем удаляют temp inputs. `measure(..., cwd=...)` отделяет исходные bytes от retained logs; default 13 suites и 15 при Main сохранены. Выходные пути в original installation запрещены.

Central включает `/sourceDependencies` обоим original builds, но сам не проверяет emitted JSON и связь с binary receipt. Root выбрал обязательный внешний strict manifest check до приёмки/публикации: существование и JSON parse, `Data.Source` соответствует actual C source, Includes имеет list type, все in-repo dependencies существуют; вычисленные SHA dependency JSON связываются с binary SHA и фактическими compile commands в `input-manifest.json`. **Один central `passed` без проверенного manifest недостаточен для публикации.** Сам факт compile exit0 не заменяет эти данные. Фактические runtime/negative результаты и результат collector принадлежат отдельным root evidence.

## Следующий конкретный P1/NGR-0104 scope

Точный следующий scope и критерии сохранены отдельно в [next-face-resource-replay.md](next-face-resource-replay.md). Это actual acquisition/cache этап outer Current→provider chain с уже принятыми original model/parts, а не новое исследование numeric kernels либо отдельная микрооптимизация AnimationPrivate. Новый production кандидат до baseline/reentry proof не предлагается.
