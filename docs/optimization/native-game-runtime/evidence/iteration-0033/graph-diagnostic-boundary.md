# E0035: ASan graph diagnostic boundary

Checkpoint остаётся **INCOMPLETE_ACTUAL_ENGINE_PUBLIC_OBSERVER_PROOF**, full_acceptance=false. Plain actual ENGINE/public observer и отдельные plain/ASan ABI units не превращают незавершённый ASan graph в успешную проверку. Два watchdog attempts 180/600 сохраняются как failed/incomplete, даже если успели выдать первый корректный public state. Пустой stderr до принудительного завершения не равен завершённому ASan pass. Этот документ не разрешает третий слепой retry или ослабление graph completion gates.

## Конечный внешний объём, неизвестный внутренний прогресс

Source-only цепочка: [StageBuildImpl](../../../../../src/game/g_cod1_node_graph_stage.inc#L125) → [GraphLoadV7/GraphBuild](../../../../../src/game/g_cod1_dynamic_path_graph.h#L93) → [PlaceCandidate](../../../../../src/game/g_cod1_dynamic_path_place.h#L12). Для известного Training graph 199 nodes PlaceCandidate вызывает не более двух capsule traces на node: верхняя граница **398 placement traces**. Это ограничение внешнего цикла, не доказательство местоположения или конечного времени текущего ASan процесса.

На успешной ordinary acquisition ветке одного placement trace source допускает до 12 полных проходов по entity-count:

| Участок | До проходов по slots |
|---|---:|
| Pre/post GraphAcquireCurrent: каждый содержит два WorldCurrent; каждый WorldCurrent содержит WorldReady scan и snapshot comparison loop |8|
| PathQueryTrace: pre/post WorldReady scans и pre/post trace snapshot loops |4|

Независимый [source guard census](graph-guard-census.md) закрепляет те же шесть исходных файлов и не выдаёт формулу за runtime result. Это следует из [GraphPlace/Acquire](../../../../../src/game/g_cod1_node_graph_stage.inc#L52), [WorldCurrent](../../../../../src/game/g_cod1_path_entity_registry.inc#L382) и [QueryTrace](../../../../../src/game/g_cod1_path_entity_registry.inc#L309). При **условии неизменного cohort count 233**, совпадающего с первым public snapshot, внешний арифметический предел составляет `398 × 12 × 233 = 1,112,808` slot iterations. Частичные отказы сокращают работу. Этот расчёт не является наблюдённым counter или CPU attribution; он не включает всю внутреннюю работу per-slot providers, traces, resource/Session certificates, setup/final validation и graph publication.

Дополнительно GraphAcquireCurrent вызывает [PreparedCurrent/PreparedRefs](../../../../../src/game/g_cod1_node_prepare.inc#L20): проход по prepared nodes с проверкой каждого cached Begin ref через настоящий Session. Для известной plain publication BeginRefs 20 это ещё вложенные проверки, но source не устанавливает стоимость этих callbacks или то, что timeout находится именно здесь. `session_node_script_current` и map/program certificates сохраняют собственные reentry/current fences. ENGINE trace/backend и все транзитивные providers нуждаются в отдельном наблюдении. Увеличение счётчика внешнего цикла, bounded path или отсутствие sanitizer diagnosis сами по себе не доказывают живой прогресс внутреннего callback.

## Что получилось при попытке sampling

По отдельному разрешению root подготовлен scratch `sample_wow64.py`: OpenProcess только QUERY/READ, exact PID/image guard, проверка thread owner, WOW64 context/Ebp-chain read и парный SuspendThread→ResumeThread в finally. Новый C/helper binary не компилировался. В единственном запуске helper `OpenProcess(11240)` сразу вернул Win32 error87. **Ни одного SuspendThread, context/stack sample или memory write не произошло.** Get-Process в этом audit context также не показал target; это не устанавливает liveness или причину завершения в root context и не заменяет stack sample.

После первоначальной ошибки helper source дополнительно закрепил проверку thread-owner PID; этот вариант не исполнялся. Никаких sampled addresses/hot frames не получено. Поэтому нельзя приписать 527s/600s работы конкретной source функции или объявить доказанным ASan slowdown, deadlock либо endless loop. Scratch diagnostic не включается в accepted compilation/functional counts; frozen GAME/observer/input files не менялись.

## Следующий самостоятельный B2B

Подготовить отдельный заранее объявленный diagnostic supervisor для **нового собственного PID**, сохранив тот же frozen GAME+observer и original resources. PID/image/creation identity должны браться непосредственно из Popen/живого handle; sampling запускается в том же process-visibility context до истечения watchdog, с уже готовым helper. Короткие read-only snapshots снимаются в объявленных контрольных точках после первого state, с обязательным Resume в finally, сохранением pause durations/addresses/modules и root map/PDB/source resolution. Не подменять отсутствие frame pointers или недоступный process фальшивым stack.

Цель такого отдельного запуска — получить реальное состояние или прогресс внутри graph prepare и выбрать ограниченную проверяемую причину. Он не должен молча становиться третьим retry с большим таймаутом. До доказательства причины ASan full graph остаётся TESTING; plain public allocation/lease evidence и отдельный ASan ABI/cold observation остаются ограниченными своими фактами. Check elision, fake current/resource results, уменьшение cohort или modification оригинальных GSC не допускаются.
