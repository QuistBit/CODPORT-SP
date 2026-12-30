# E0036: sampler ownership, cleanup и independent validation

Source/native-sanity review PASS для frozen [sampler](../../../../../tools/tests/native_game_wow64_sampler.py), SHA256 `9486eb6d11a323b923e54f92799bfea43acec8060f0dfd706ae1f1dd358a0c40`. Это test-only diagnostic utility; производственный GAME/ENGINE, client interfaces и оригинальные GSC не менялись. [Acceptance](acceptance.md) не превращает controlled diagnostic stop в завершение E0035 или performance test.

## Ownership и read boundary

Bind принимает настоящий live `subprocess.Popen`, сравнивает creation FILETIME его собственного handle с открытым PID, проверяет exact canonical image и native PE32 i386. `OwnedProcess` удерживает Popen binding; PID без этого объекта не допускается. Sampling повторно проверяет image/creation/exited state, а выбранный по actual cumulative CPU times thread — через GetProcessIdOfThread и thread creation time. Это фактический выбор занятого owned thread, не заранее угаданный GAME TID. Неправильные expected PID/image/creation, foreign/missing TID и x64 target отклоняются до Suspend.

Process handle запрашивает QUERY_INFORMATION|VM_READ; thread handle — QUERY_INFORMATION|GET_CONTEXT|SUSPEND_RESUME. SetThreadContext, WriteProcessMemory, VM_WRITE/VM_OPERATION и debugger attach не используются. Публикуются только EIP/ESP/EBP и bounded EBP/return addresses, без raw stack/Game buffers. Один ReadProcessMemory читает 8 bytes, не больше разрешённых 64. Chain ограничена 40 frames, monotone/aligned pointers и span guards; это **не полный debugger unwind**. Неснятые или неразрешённые кадры не заменяются fabricated stack.

Все context/frame allocations и начальный clock подготовлены до Suspend; try/finally установлен **до** native call/result. При записанном successful return finally первым вызывает ResumeThread, затем обновляет bookkeeping. Read/file/map work и JSON formatting выполняются с возобновлённым target. Observed pause должен быть меньше 100ms; при overrun отказ происходит после Resume. OS scheduling/API latency не имеют абсолютного предела. Python не гарантирует cleanup после смерти supervisor или asynchronous interruption между native return и Python result store; этот предел явно сохранён в source, не скрыт обещанием C/native reliability.

## Нативная sanity, без GAME реализации

Окончательный [fixture report](../../../../../build/native-game-runtime/iteration-0034/final-sampler-fixture-v3/report.json), SHA256 `20e6469cdaeb2da0819be70c330a1eb3696d0d71c5c4a2d0ec27f817575e5683`, относится к отдельному x86 executable. Его noinline Probe находится в собственной `.wprobe` CODE section, caller Step сохраняет frame pointer; C/PE/MAP/READY дают независимые PID/TID/base/RVA witnesses. Это проверка Windows sampling API, **не упрощённый GAME** и не benchmark.

Все 10 normal contexts имели EIP в independent Probe section и return frame Step ; 10 Suspend/Resume сбалансированы. Max observed normal pause — 0.0008782s. Шесть preflight negatives имели 0 suspend/resume attempts. Дополнительно fixture-only context-constructor MemoryError дал 0/0, а injected frame-read MemoryError после настоящего Suspend — 1/1 с observed pause 0.0003994s. Hooks восстановлены; native child затем нормально продолжил и остановился: 733 rounds/1687ms, оба owned children exit0. Эта конечная проверка не доказывает невозможное поведение при любом OS failure/OOM, но реально проверяет нужные programmatic exception paths.

Ранний run безопасно отказал до positive Suspend, потому что MODULE|MODULE32 вернул один и тот же EXE mapping дважды. Win64 MODULEENTRY32W ABI 1080 и offsets 24/32/40/48/560 подтверждены actual enumeration. Fixed source объединяет только exact name-casefold/path/base/size duplicates; настоящая basename ambiguity не замалчивается. Последующий source review обнаружил preallocation gap до finally; original live pre-capture attempt остановлен до sampling, source copies/abort сохранены. Accepted source — последняя 9486… version после нового native fixture, не прежние e25…/c85… variants.

## PE/MAP resolution

Runtime module base берётся из фактической Toolhelp enumeration. Это не MAP preferred base. Bound module file SHA, PE32 SizeOfImage/preferred base и raw MAP SHA проверены; map rows должны иметь flag `f` и находиться в executable **CODE** section. Static functions допускаются, похожие DATA/ASan names не становятся code evidence.

Current EIP не уменьшается. Raw return address сохраняется отдельно; только lookup для return frame использует явно помеченное minus-one callsite estimate. Resolution — nearest preceding qualified code symbol/aliases/object owner, не доказательство function extent или source line. PDB/source-line readback может дополнять это отдельно; sampler не выдумывает его.

## Реальные записи и independent parser

[Controlled driver](../../../../../tools/tests/run_actor_engine_graph_diagnostic.py) SHA256 `090630ae3e4c56084573972651dd2c685b95315da8da46985e13260b6fca0b36` остался frozen. Completed capture привязан к owned PID 11840/creation 134407967129709842 и тому же original E0035 ASan GAME DLL, без GAME rebuild. Получены 3 bursts по 5 contexts, 15 сбалансированных resume, max observed pause 0.0059148999862372875s. Controlled stop child exit 1/wall 95.8372376000043s не называется normal graph completion или sanitizer success; ENGINE сам не instrumented.

[Independent validator](../../../../../tools/tests/validate_native_game_diagnostic.py), SHA256 `79b285af85fe149e91ab1e8210466637c4376e5bc57238c55b2ebb6475c18b0c`, не вызывает sampler/process APIs. Он использует другой PE byte-offset/MAP-token parser и проверяет raw control/return types, cross-record owner/birth/thread/time/resume consistency, actual loaded-base RVA, executable sections, aliases/object owners/offsets и declared claim scope. Независимо подтверждены 347 GAME sites в 3 bursts при actual base 456327168. Это число **встречающихся stack sites**, не unique functions, CPU percentage или caller cost.

[Capture protocol](capture-protocol.json), SHA256 `9aef9845d3454a30b2a380d8b7464629b4f9195bc123525189f5a469771eb196`, прошёл 62 distinct negative mutations. Они меняют только deep-copied records и входят прямо в semantic/type/resolver checks, поэтому отказ не сводится к внешнему несовпадению SHA. Проверены owner/type/phase/timing/resume/control fields, raw EIP versus return-1, CODE/RVA/base/symbol/offset/owner/alias bindings, false acceptance claims и duplicate/nonfinite JSON. Все 62 дали ValueError; actual files/resources не менялись и native jobs не запускались этим parser.

Source/Game inputs и предыдущие frozen E0035 tools сохранены. Диагностика обеспечивает новые live stack witnesses для следующего ограниченного исследования; она не разрешает check elision, CPU-attribution по 15 contexts, третий слепой graph retry или объявление полноценного headless GAME/campaign/tick принятым.
