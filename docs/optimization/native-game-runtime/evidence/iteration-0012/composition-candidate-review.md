# E0014: review private FACE composition

Проверен actual frozen candidate относительно clean parent `a772b2a9b52cb12f7312ecbed4e232227e6d510a`. Это статический read-only review; reviewer не менял production/tests и не запускал сборки либо timing jobs. Результаты canonical/quiet/ASan, central, полной сборки и A/B публикуются root отдельно. Предыдущий [source/lifetime proof](../iteration-0011/next-candidate.md) сохраняет силу.

## Фактический diff

Изменены ровно три оговорённых файла: production [`g_cod1_actor_face_tags.inc`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc), [`actor_face_owner_test.c`](../../../../../tools/tests/actor_face_owner_test.c), [`actor_face_resource_test.c`](../../../../../tools/tests/actor_face_resource_test.c). Production diff — 8 added/9 removed lines; fixtures — удаление по одному заполнению устранённого member. Ни public/shared headers, ни client/renderer/provider interfaces не изменены.

Независимая read-only проверка подтвердила:

- SHA-256 всех трёх control backups совпадают с ignored `build/native-game-runtime/iteration0012/control-source/manifest.json`.
- Их текст после нормализации CRLF совпадает с `git show` указанного parent.
- Candidate в каждом файле **точно** совпадает с bounded transformation: убрать call member/его capture assignment, заменить все его reads на `actorBefore.modelComposition`, убрать два fixture assignments. Других изменений этих файлов нет.

## Эквивалентность private данных

В candidate [`C1FActorTagCall:25–45`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L25) удалён отдельный value, но сохранён полный `actorBefore`. Его capture [:222](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L222) предшествует всем новым reads. Production не изменяет этот snapshot до free; source-pose/prone consumers остаются read-only. Новый источник — member собственного immutable call snapshot, а не live actor и не pointer на cache либо внешний provider.

[`Current:113–115`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L113) читает тот же descriptorCount; полные actor/entity equality и generic owner check не изменены. [`Resource:134–156`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L134) сохраняет полный `memcmp` состава, sizeof того же типа, descriptorCount bounds 1–8, bounded strings, constructor count и порядок publication. Тип содержит uint32 count и 8×(char[128]+char[128]), всего 2052 байта при используемом MSVC x86, без внутреннего padding. Все unused descriptors/string tails также сохраняются: key не сужен до только активных элементов.

Owned `C1FActorTagResource.composition` [:20](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L20) сохранена; при commit [:156](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L156) в неё по-прежнему копируется значение. Ни call, ни resource не получают нового заимствованного pointer. Private model/tag pointers теперь адресуют другой member того же allocated call с тем же временем жизни. Все guard/Fence sites, staged allocation ownership, map Reset и outer unwind остались прежними. Удалённое поле находилось после actorBefore; сам snapshot и защита всего actual call через `sizeof(*c)` остаются в принадлежащем ему объекте.

При callbacks call/snapshot не освобождается Reset; смена owner/live actor обнаруживается прежними checks. Warm post-Resource Reset может освободить cached slot, но неизменённый post-Fence по-прежнему отказывает до его dereference. Полные доказательства reset/read/staging границ и ограничения adversarial private mutations находятся в [FACE resource audit](../iteration-0011/face-resource-boundaries.md). Candidate не делает допустимым прямой private call с искусственно расходящимися копиями, которые actual entry никогда не создаёт.

## Заранее установленные gates

Статических blockers не найдено. Это разрешает проверяемый experiment, но само по себе не принимает production candidate.

1. Детерминированное уменьшение actual MSVC call `sizeof` и allocation bytes — не менее 2048 байт на call; точное изменение alignment проверяет сборка. Числа allocations/Fence и bindings/checksum остаются прежними.
2. Full 468 resource cases, canonical/quiet/ASan, central 15 suites и whole GAME build — PASS. Source-pose includes собираются в настоящем GAME translation unit; strict compiler/source/binary/resource provenance сохраняется.
3. Root запускает восемь paired A/B и B/A пар в каждой из четырёх ячеек warm/cold × 1/32 owners. Медианная paired CPU regression должна быть не выше +3% **в каждой** ячейке. Raw CPU/wall/peak-memory/receipts сохраняются.
4. CPU speed claim допустим только при aggregate warm paired median ≤−2%, не менее 12/16 warm wins и не менее 6/8 wins в каждой warm ячейке. При непрохождении speed gate, но прохождении footprint/semantic/build/no-regression gates, допустимо `ARCHITECTURAL_ONLY` по пользовательскому §8, без заявления об ускорении. Иначе — REJECT и restore control.

Measurement scope остаётся component seam: fixture копирует полный call template, использует controlled FS/authority leaves и не исполняет полный public Matrix entry/sampler/Session/GAME tick. Меньший template также влияет на benchmark; положительный результат не устанавливает стоимость оригинальной GAME, всей query цепи или полного серверного тика. Root принимает окончательное решение только после всех gates.
