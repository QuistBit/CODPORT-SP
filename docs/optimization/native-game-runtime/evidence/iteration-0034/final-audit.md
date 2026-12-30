# E0036: independent final audit

PASS для ограниченного `ACCEPTED_LIVE_GRAPH_DIAGNOSTIC_EVIDENCE`. [Decision](decision.json), [summary](validation-summary.json) и [independent readback](independent-final-readback.json) согласованы: NGR-0117B2B1 DONE, NGR-0117B2B2 TESTING; full E0035 acceptance остаётся INCOMPLETE. Проверка выполнялась только чтением и арифметикой, без новых native jobs, sampling calls или изменения GAME/input files.

## Исходники и сохранение доказательств

Parent `73610916329bc2f6bd6a74c88006e552d4b25911`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a`; `git diff HEAD -- src` и untracked src пусты. SHA256 [input manifest](input-manifest.json): `9c06316b3feea2764c31b51327f37ac038fd288c0678f16fc29e5fff8f797fc6`.

Independent readback повторно разжал и сравнил с фактическими файлами 94 новых raw artifacts, 6 referenced JSON containers и 101 physical pin; 3 опубликованных E0035 witnesses сравнены с точными Git bytes указанного parent. В этой серии все retained raw payloads помещаются в один zlib+base64 descriptor каждый; ordered multi-part raw chunks не понадобились. Сохранены report/bursts, source witnesses, compiler/link outputs и superseded/preflight records. Старые E0035 GAME/SDK/MAP payloads не выданы за новую компиляцию и не дублированы. Readback содержит собственный исходный скрипт UTF-8 и его SHA256 `6f4caf73950d4a9c491b943227b2e78ba957ed6243c2cb8a61171dd86de7e8fa`.

Frozen source hashes, повторно прочитанные из фактических файлов:

| Test-only source | SHA256 |
| --- | --- |
| wow64_sampling_fixture.c | `a3b05974cff077e4c212ea82b876b819bd3235c4d540157e091570c64cbcbc20` |
| run_wow64_sampling_test.py | `b8e0ee7b18656dc9c0701e4e47ae7b7b12f245411d9de517da9c14c963aa9430` |
| native_game_wow64_sampler.py | `9486eb6d11a323b923e54f92799bfea43acec8060f0dfd706ae1f1dd358a0c40` |
| run_actor_engine_graph_diagnostic.py | `090630ae3e4c56084573972651dd2c685b95315da8da46985e13260b6fca0b36` |
| validate_native_game_diagnostic.py | `79b285af85fe149e91ab1e8210466637c4376e5bc57238c55b2ebb6475c18b0c` |

## Самостоятельная sanity fixture

Фактически было 4 standalone fixture compile/link attempts; финально принимается один PE32 C fixture build. Это 0 GAME compilations и 0 reused GAME objects внутри fixture. Для каждого из четырёх manifest проверены actual dependency JSON, ровно один compiler capture, exact 128-row source/include multiset (100 unique paths), все входные bytes, compiler/linker/explicit kernel32 library и generated object/EXE/MAP. Старые source pins восстановлены по retained exact source snapshots. Implicit CRT/SDK default libraries описаны environment/command context, их отдельная исчерпывающая byte pinning не заявлена.

Финальная fixture: 10/10 actual EIP внутри независимой `.wprobe` CODE section, 10/10 actual Step returnframes; 6 identity/architecture refusals с нулём всех suspension counters. Context preallocation MemoryError дала 0 Suspend/0 Resume; frame-read MemoryError после настоящего Suspend дала 1/1 balanced pair. Hook restoration подтверждено; оба child завершились exit0. Это отдельная native ABI/context/frame/cleanup sanity, без вызова GAME.

Первоначальный MODULE|MODULE32 duplicate-main refusal, следующая прошедшая fixture со старым sampler и source-fix abort сохранены как superseded/preflight evidence. В abort actual owned PID был остановлен до graph marker и до sampling: contexts0, не успешный live capture. В ходе независимого metadata checker был исправлен только собственный ошибочный unique-Includes assumption на exact multiset comparison; GAME, доказательства и native jobs от этого не менялись.

## Фактический live capture

Успешный capture относится к одному новому owned `Popen`: PID11840, creation FILETIME134407967129709842, sampled TID15588. Ровно 3 ordered bursts ×5 валидных control contexts; 15 successful Suspend и 15 successful Resume, `balanced_suspends=true`, `all_threads_resumed=true`, memory writes0. Максимальная observed pause 0.0059148999862372875s. Проверены owner/image/creation/architecture, thread owner/times, temporal marker/window, raw control registers, bounded EBP chain, prior/resume results и post-run source verification.

Actual GAME base `456327168` отделён от preferred/offline base `268435456`. Independent PE byte parser и f+executable-CODE MAP token parser повторно проверили module/RVA, static/alias symbols, object owner и offsets. Raw EIP не уменьшается; только return-address lookup использует явно помеченное minus-one callsite estimate. MAP predecessor не считается точной границей функции, source line или полным unwind.

Owned child был намеренно остановлен после получения контекстов: `diagnostic_capture_complete`, child exit1, supervisor успешен. Wall95.8372376s и CPU91.015625s — bookkeeping всего diagnostic child, включая startup и sampling; они не являются component benchmark или численной оценкой стоимости отдельного механизма.

## Независимая схема и offline resolution

[Capture protocol](capture-protocol.json) содержит 62 distinct rejected record/wire mutations: types, owner, timing, suspension/resume, register/frame semantics, resolver/base/RVA/CODE/alias и duplicate/nonfinite JSON. Все отклонены; actual files не менялись, restoration не требовалась, native jobs0. Public validator вызван повторно на sealed report и burst bytes; summary совпадает с protocol positive.

[Offline GAME resolution](actual-pdb-resolution.json) точно соответствует 347 current/return-site observations из sealed contexts, 59 unique RVAs и всем 15 contexts. Проверены exact observation arrays, query coverage, symbol-offset arithmetic, raw CodeView/PDB GUID/Age и DLL/PDB/MAP pins. 58 queries имеют actual compiled/current GAME source byte witness с объявленным CRLF→LF bridge к parent Git; один `ObserverVmMain` query относится к test wrapper, его `strong_current_source_line_claim=false` сохранён. Expanded inline frames и повторный DbgHelp run независимым checker не заявляются.

[Offline ASan resolution](actual-asan-runtime-resolution.json) соответствует ровно 12 actual EIP observations (11 unique RVAs) в ASan runtime. Проверены actual EIP kind/address/base/RVA, runtime DLL/PDB bytes и CodeView/PDB identity. В оставшихся 3 contexts текущий EIP находится в GAME. Эти числа не превращаются в CPU share, стоимость вызова, установленную причину торможения или доказательство прогресса графа.

## Границы приёмки

[Sampler safety audit](sampler-safety-audit.md) сохраняет best-effort Python try/finally boundary: нормальные programmatic exceptions фактически проверены; supervisor death и asynchronous interruption между native return и Python store не имеют обещания native/CER cleanup. 100ms — checked observed-pause threshold, не абсолютная гарантия scheduler latency.

Production patch, production speed gain, natural GAME shutdown, завершение ASan GraphPrepare, полная E0035 equivalence, warm actor/GETEYE authority, campaign и full server tick не приняты. Следующий шаг — NGR-0117B2B2: отдельная причинная проверка механизма по сохранённым контекстам/source mapping с сохранением прежних graph completion/equivalence gates.
