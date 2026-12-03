# E0036 — bounded actual ASan graph diagnostic

Decision `ACCEPTED_LIVE_GRAPH_DIAGNOSTIC_EVIDENCE`. NGR-0117B2B1 DONE; B2B2 и общий B2 TESTING, NGR-0117 IN_PROGRESS. Parent `73610916329bc2f6bd6a74c88006e552d4b25911`, production src-tree `5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a` unchanged. E0035 full ASan graph/equivalence остаётся INCOMPLETE. [Acceptance до capture](acceptance.md) · [Decision](decision.json) · [Validation](validation-summary.json)

Actual child PID 11840 дал 15 WOW64 contexts в трёх bursts; все Suspend/Resume сбалансированы, memory writes 0, max pause 0.0059148999862372875 с. Same E0035 ASan DLL/runtime и E0029 unsanitized ENGINE проверены до и после. Owned child остановлен и reap выполнен по причине `diagnostic_capture_complete`, exit 1. Whole process CPU 91.015625 с / wall 95.8372376000043 с / peak WS 649773056 B / peak pagefile 1071329280 B — bookkeeping diagnostic window, не benchmark или активный тик.

347 GAME address sites разрешены в 59 distinct PDB RVA; 58 имеют current production-source byte witness, один — test ObserverVmMain line. Три actual EIP в R325_Avx2Equal, остальные 12 в compiler ASan runtime. Matching runtime PDB разрешил 12 actual EIP / 11 RVAs в ASan checks. EIP и return-minus-one caller candidates различаются, inline frames не реконструировались. Доли contexts не являются CPU share, exact calls/cost, доказанной причиной watchdog либо graph progress. [Actual GAME PDB](actual-pdb-resolution.json) · [ASan runtime PDB](actual-asan-runtime-resolution.json) · [Source boundary](source-boundary.md) · [Interpretation](runtime-boundary.md)

Fixture-v3 прошёл 10 normal contexts, шесть pre-Suspend identity negatives, preallocation fault с нулём Suspend и post-Suspend MemoryError с обязательным Resume. 62 protocol mutations отвергнуты без новых native jobs. Initial unsafe-draft owned child остановлен до sampling, contexts 0; три superseded fixture attempts и initial sources сохранены. GAME заново не компилировался, нового four-module build/archive нет; E0029 reference действует. [Protocol](capture-protocol.json) · [Manifest](input-manifest.json) · [Safety audit](sampler-safety-audit.md)

## Воспроизведение

Команды относятся к frozen E0036 parent/tools и требуют Windows x64 Python для WOW64 target. Runner проверяет exact parent/source и immutable E0035 inputs; сначала нужен source-pinned x86 selftest. Каждый `--build-dir` / `--output` должен быть новым. Повторный live diagnostic является отдельным evidence run, а не продолжением сохранённого процесса.

Ниже записаны исторические команды для HEAD `73610916329bc2f6bd6a74c88006e552d4b25911` с точным E0036 tool overlay, сохранённым в source witnesses. На новой вершине опубликованной ветки этот frozen supervisor намеренно откажет по parent gate. Следующая итерация должна подготовить новый source-pinned supervisor для своего проверенного parent; рабочую ветку автоматизации не откатывать и проверку HEAD не обходить.

```powershell
. .\tools\build_windows.ps1
Initialize-MsvcEnvironment
$gameInstall = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty'
python -B tools/tests/run_wow64_sampling_test.py --build-dir build/native-game-runtime/iteration-0034/reproduce-fixture
python -B tools/tests/run_actor_engine_graph_diagnostic.py --game "$gameInstall" --fixture-report build/native-game-runtime/iteration-0034/reproduce-fixture/report.json --output build/native-game-runtime/iteration-0034/reproduce-capture
```

Actual accepted capture находится в `build/native-game-runtime/iteration-0034/live-graph-probe-v2`. Fixture report — `final-sampler-fixture-v3/report.json`. Offline helpers retained by collector читают только sealed reports/bursts и local symbol files: `resolve_captured_pdb.py` для GAME и `resolve_asan_runtime_pdb.py` для runtime. Они не вызывают GAME entrypoints и не открывают target process. Полные PDB/PK3 не публикуются; identities, SHA/length и resolved metadata сохранены. [Lossless records](input-manifest.json)

Retained JSON raw blobs имеют объявленные encoding, length и SHA256; zlib+base64 декодируется в точные bytes и проверяется перед JSON parsing. Immutable E0035 compiler/object/MAP witnesses связаны по опубликованным SHA и не дублируют старые многомегабайтные payloads.

Следующий NGR-0117B2B2 — source/size/call/callback attribution actual ReadEntity→Health/WeaponMask/CAR_Current bank comparisons, затем bounded plain/ASan cost protocol. Никакого candidate, SAN/full-byte-check disable, Pathfinder/client/shared change или третьего слепого long graph retry из этих samples не следует.
