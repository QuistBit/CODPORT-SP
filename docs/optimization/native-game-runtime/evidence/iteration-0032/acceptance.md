# E0034 — actual pre-ready entity lifecycle

Итерация 0032, NGR-0117B1. Parent `4a474499019ac548309ae6dfe01a0556d9a74abe`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`. Протокол согласован с root по source call graph и фиксируется до нового native runtime. Это критерии bounded proof, а не утверждение PASS.

## Цель и точный bootstrap

Исполнить настоящие public EntityMapBegin/MapReady refusal/MapEnd, G_Spawn/G_InitGentity/G_FreeEntity, EntityCapture/EntitySameAllocation на полном production GAME object set. Новый standalone main не копирует production bodies, не заменяет registry logic и не заполняет private Actor/Generic/map state.

Единственный прямой bootstrap fixture — ОДИН РАЗ в холодном процессе три GAME-owned присваивания из G_InitGame prefix: `level.gentities=g_entities`, `level.clients=g_clients`, `level.num_entities=MAX_CLIENTS`. Это явный неполный GAME prefix fixture, не ENGINE-owned input и не исполнение G_InitGame. В следующих lifecycle transitions сохраняются реальные arrays/count; повторные raw memsets, ручные entity fields, private registry counters, Actor/Generic fills, mapflag или cvar assignments не допускаются.

G_Spawn и G_InitGentity сами создают entity fields и вызывают Born. Identity доступна до Ready по исходному public контракту; положительная allocation identity не означает script-host admission. Настоящий G_Cod1MapEntities остаётся false, RNG policy — фактический LEGACY0. MapReady должен сохранять refusal, а positive warm CoD actor reserve/Anim остаётся недоступным до реального BSP59 spawn profile. Запрещены fake mapflag/cvars, фиктивные owners и check skipping.

## Импортируемая ENGINE граница

Установить настоящий import callback через public DLL-entry interface, если это нужно adapter. Adapter исполняет только два source-validated контракта: LocateGameData registration с проверкой реальных pointers/count/strides и UnlinkEntity no-op исключительно для уже unlinked entity в пустом spatial domain. Все аргументы, вызовы и transitions записываются, неожиданный trap немедленно завершает child с ошибкой. Возврат default success для неизвестного import недопустим.

Это ограниченная модель двух операций ENGINE, не реальный ENGINE init/world registration, collision scene или full trap implementation. Cleanup вызывает реальные GAME branches. Доказательство empty-owner/no-link domain и отсутствия неподдержанного import обязательно по source и runtime trace.

Отдельные finite fault cases могут намеренно выполнить reentrant inner Free→Spawn либо MapEnd на import boundary. Это явно маркированные injections, не утверждение о нормальном поведении ENGINE Unlink. Проверяются настоящие source ownership fences: outer free не должен очистить новую same-slot allocation после inner free/spawn; MapEnd должен сделать captured identity stale без private counter mutations. Обычный same-slot reuse должен получаться через actual Free/Spawn и реальную allocation policy.

## Code reuse и provenance

Переиспользовать замороженные E0033 plain60 и ASan60 GAME objects/IR, не компилировать их заново ради этого proof и не объявлять новой compilation. Проверить source-tree/hash bridge от E0033 compile generation к текущему неизменному production src5aee, actual Source/Includes/header snapshots, object hashes, compiler/linker/recipe и configuration. Source head старого GAME object set и head нового main сохраняются отдельно.

Свежо компилируются только два main objects и связываются новые plain/ASan console EXE. Новый main и его actual dependency/header state, exact compile/link commands, EXE/map hashes и linkage к полным 60 actual GAME objects каждой конфигурации фиксируются. Старый E0033 main object не линковать. В plain GAME IR сохраняются production GL/LTCG свойства, ASan GAME IR — прежняя принятая sanitizer recipe; различия нового main/link явно перечисляются.

Замороженные E0033 tools/evidence не изменяются. Использование builder-кода E0033 и его manifests не означает повторного запуска прежних47cases. Original commercial assets для выбранного pre-ready scope не нужны и не публикуются. Нового production patch, full four-module build или архива нет.

## Native semantic и protocol gates

Четыре свежих plain children и один свежий ASan child проходят один finite source-derived набор cases. До запуска main/validator должны зафиксировать typed ABI, порядок cases, expected epochs/generations/refusals и exact allowed trap traces. Не подгонять ожидаемую classification по runtime.

Нужны public map epoch transitions, pre-ready Capture/SameAllocation positives, Ready admission refusal, actual free invalidation, same-slot Free→Spawn generation change, stale refs через map boundary и declared reentry protection. Positive ActorReserve/warm Anim не входит в эти native cases; его blocker сохраняется по source prerequisite, без подмены ready/profile. Все IDs должны быть выданы actual API; мутации публичных копий ref для negative cases не являются private registry writes. Cleanup/state assertions точно ограничиваются наблюдаемым public domain, не whole GAME reset/equality.

До native GO зафиксирован набор из 18 finite cases. На каждый child ожидаются три Begin/End epochs, пять actual Spawn и семь Free/Unlink вызовов, две Locate registrations. Три prefix assignments выполняются один раз, direct private writes равны нулю. Все test-spawned entities к концу освобождены actual API, public map epoch равен0; это не whole GAME byte reset.

Source audit подтвердил import IDs из actual GAME compile context:609A header ведёт к g_public541A, Locate17/Unlink33 совпадают с default enum, x86 argument contract зафиксирован. Adapter domain предполагает пустой spatial/worldsector и уже unlinked entities. Reentry replacement/final MapEnd guard cases являются объявленными injections, не нормальным вызовом ENGINE callbacks.

Plain/ASan semantic receipts совпадают кроме declared source/build/config identity. ASan завершает finite path без diagnostics, каждый child имеет exit0 и полный строгий native receipt, связь с actual binary/source/dependencies обязательна. CLI/schema/input negative checks выполняются после final builds, временно изменённые inputs восстанавливаются точно до collector readback. Unsupported API/import/cold-domain failure записывается честно и не маскируется другой fixture.

## Приёмка и пределы

При успехе принять только bounded pre-ready entity lifecycle proof NGR-0117B1. Общие NGR-0117 и B actual warm provider/cost остаются IN_PROGRESS; positive actor/Anim требует отдельной реальной BSP59/profile границы. Exact blocker должен сохранять source prerequisites и доступный следующий шаг, без обхода admission.

CPU user/kernel/total, wall, WS/pagefile — whole-child bookkeeping. Performance experiment, paired cost attribution, min-CPU benchmark gate, per-query cost, speed claim и сравнение стоимости с E0033 не проводятся. Новое создание актёров, тики, clocks/events, resource/Anim initialization, VM/Session, campaign/player lifecycle, full SV tick и client integration не принимаются автоматически. Simulation не меняется, automation ACTIVE каждые30мин. E0032 остаётся REJECTED и в этом опыте не повторяется.
