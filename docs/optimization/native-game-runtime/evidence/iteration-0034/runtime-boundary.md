# E0036 — фактические адреса в bounded GraphStage diagnostic

Контролируемый capture сохранил 15 WOW64 contexts в трёх bursts после validated `training_before` и queued graph marker. Во всех contexts Suspend/Resume сбалансированы, записей в память target нет. Owned child остановлен и reap выполнен по причине `diagnostic_capture_complete`. Это завершённый diagnostic capture, а не завершённый graph или полная приёмка E0035. [Итог](validation-summary.json) · [Независимый protocol](capture-protocol.json) · [Source boundary](source-boundary.md)

Целый diagnostic process использовал 91.015625 CPU s и 95.8372376000043 wall s. Peak working set составил 649773056 B, peak pagefile — 1071329280 B. Эти величины включают startup, ASan, graph work, ожидания и sampling. Они не являются сравнением производительности или временем активного SV тика.

## Разрешение GAME адресов

[Actual PDB resolution](actual-pdb-resolution.json) связывает 347 GAME address sites из sealed bursts с 59 различными RVA. Все 59 запросов разрешены в function extent и source line через matching local DLL/PDB. Для 58 имеется дополнительное byte-level соответствие compiled source copy, текущего production source и parent Git content. Один запрос относится к test `ObserverVmMain`; его line сохранена отдельно и не объявляется production-source witness.

DLL SHA `472ac3a71bdc44fac5ad53ec452584d525a13a5462b0425c7d768088b0b16860` и PDB SHA `18081df81be4c88c47f01941d159fa4d8e321dbfd7f12893e8c86c7b61bd73af` имеют совпадающие RSDS GUID `aadfd7b9-d0a1-4368-90d2-1107b494851c`, age 1. Адрес вычисляется через фактический module base из context; preferred base используется только в отдельном DbgHelp namespace. EIP остаётся без поправки. EBP return-address candidate сохраняет raw address, а lookup использует явно отмеченное `address - 1`. Inlined frames не реконструировались. Ни GAME entrypoints, ни target process при offline resolution не вызывались и не открывались.

Все 15 contexts содержат actual GAME sites в `R325_Avx2Equal` и caller candidates через `R242ExactATRBytesEqual`, `Cod1HealthCurrent`, `G_Cod1PathEntityRead` и GraphStage chain. В трёх contexts `R325_Avx2Equal` является непосредственно sampled EIP. Остальные двенадцать EIP находятся в compiler ASan runtime. Caller candidates уточняют source boundary, но не превращаются в точный call count или доказанный unwind всех возможных inline frames.

| Наблюдаемый участок | Source boundary | Что подтверждено |
|---|---|---|
| `R325_Avx2Equal` / `R242ExactATRBytesEqual` | [exact bytes](../../../../../src/qcommon/cod1_exact_bytes_r242.h#L58) | Actual code addresses внутри совпавшего PDB extent |
| `Cod1WeaponMaskCurrent` / `Cod1HealthResource` / `Cod1HealthCurrent` | [weapon mask](../../../../../src/game/g_cod1_weapon_mask.inc#L34), [health](../../../../../src/game/g_cod1_health_mask.inc#L38) | В части chains присутствуют full-definition current/resource checks |
| `CAR_CacheMatches` / `CAR_Current` / item lifecycle current | [ammo registry](../../../../../src/game/bg_cod1_ammo_registry.h#L209), [item lifecycle](../../../../../src/game/gsc_host/g_cod1_item_lifecycle.inc#L154) | Другие фактические caller candidates проходят через cached bank identity и lifecycle guards |
| `G_Cod1PathEntityRead`, world current / ready / trace | [registry](../../../../../src/game/g_cod1_path_entity_registry.inc#L203) | Health/resource authority находится внутри actual entity-read path |
| Graph acquire / place / build / load / stage | [GraphStage](../../../../../src/game/g_cod1_node_graph_stage.inc#L46), [GraphBuild](../../../../../src/game/g_cod1_dynamic_path_graph.h#L58) | Captured chains локализуют выполнявшийся участок до final publication |

## Отдельное разрешение compiler ASan EIP

[Runtime resolution](actual-asan-runtime-resolution.json) разрешает 12 actual runtime EIP observations в 11 разных RVA. Local compiler DLL SHA `2454136c93f64bd9d46e2858d34f0fb88ddd9638b245d7e6d935a7160a3b3ca0` и PDB SHA `361314433a81a368faee2721a06375607986b58c27997476214cdccea09e6bbc` имеют совпадающие GUID `76b1d2a8-2304-1f36-668d-8157db09a38a`, age 2. Symbol extents соответствуют `__asan_loadN`, `__asan_region_is_poisoned`, `__asan::MemToShadow`, `__asan::AddrIsInMem` и `__sanitizer::mem_is_zero`. Vendor source-line и inline claims не делаются; полный PDB не публикуется.

Это 15 целевых contexts одного diagnostic window, не статистический CPU profile. Доли contexts не измеряют CPU share, сравнительную стоимость ASan, частоту bank comparisons или причину предыдущих watchdog timeout. Capture не устанавливает число пройденных graph nodes и не закрывает ASan graph/equivalence gates E0035.

Следующий NGR-0117B2B2 должен измерить actual `ReadEntity → Health/WeaponMask/CAR_Current` bank comparisons. Сначала нужны source-derived definition sizes, actual bank count, вызовы и callback/lifetime boundaries; затем bounded plain/ASan cost experiment с заранее объявленными условиями. Данные этого capture не разрешают отключать sanitizer или full-byte guards и не обосновывают production candidate сами по себе.
