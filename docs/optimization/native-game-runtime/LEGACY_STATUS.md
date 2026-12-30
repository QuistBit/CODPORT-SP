# RTCW legacy — исходная карта потребителей

**E0220/0218 — filesystem metadata gap, no deletion.** [evidence/real VFS and missing locale owner](evidence/iteration-0218/README.md) Native original paths include sp_/mp_ handling too, so filenames/origin alone cannot justify removal. The proven missing mechanism is localized/language ownership (native private20B versus port12B) and filtering, with a foreign-language PK3 counterexample. Original semantics must be restored before broader FS cleanup; no production legacy code was deleted.

**0152/E0154 — actual SP dependency map:** original indexed visibility plus registered GAME entity source differs from current SV_EmitPacketEntities→MSG delta→CL parsed entity ring/NETF8 and1024slot limits. These port paths have live consumers and remain. [Original and source evidence](evidence/iteration-0152/README.md). Do not remove common idTech3 serialization or change widths mechanically. First implement complete isolated native-source replacement with exact visibility/current owner/lifetime semantics; no native32turret bank adoption by unrelated actors.

E0052 /итерация0050. Это существующие source anchors и очередь аудита, не исчерпывающий call graph и не доказательство возможности удаления. Production src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` сохранён. Источники прежней реконструкции: [ACTOR_ARCHITECTURE_AUDIT](../ACTOR_ARCHITECTURE_AUDIT.md), [GSC_VM_ARCHITECTURE](../GSC_VM_ARCHITECTURE.md), [HANDOFF](HANDOFF.md). Не повторять завершённые исследования без новых оснований.

| Категория | Подтверждённые source anchors / потребители | Статус и недостающая приёмка |
|---|---|---|
| AI_Cast | src/game/ai_cast*.c; g_main.c AICast_Init/Active/StartServerFrame; native campaign predicates | IN_PROGRESS: есть условные обходы; перечислить actual map/entity/mode consumers до удаления |
| Botlib | src/server/sv_bot.c SV_BotLibSetup; g_syscalls.c trap_BotLibSetup; g_main.c BotAISetup | IN_PROGRESS: `campaignSkipsBotLib` не доказывает отсутствие всех потребителей; проверить campaign/runtime/save |
| RTCW animation scripts | старые animation/render paths и legacy actor modules | TODO: input-resource/consumer map, replacement coverage по всей доступной кампании |
| Старые actor structures | ai_cast.h, g_local.h, botai interfaces | TODO: размеры/ABI/save fields/живые reads-writes и lifetime до удаления |
| Старые игровые механизмы | g_main.c G_Script_ScriptParse/Event/Run и донорские entity handlers | TODO: классифицировать реально используемые общие idTech3 и RTCW-specific paths |
| SP network mechanisms | src/server + src/client snapshot/reliable paths | TODO: исследовать original SP контракт; client changes отдельной веткой |
| Resource duplicates | VM/Session/Game/renderer catalogs/adapters | TODO: карта владения/cache/currentness и all-campaign consumers |
| Graphics legacy | MD3/MDC и прочие switch cases в tr_main.c | TODO: consumer/resource audit перед удалением; наличие case не доказывает ненужность |
| Старые Cvar | rtcwconsole/wolfconfig/bot/etc | IN_PROGRESS: P9 [CVAR_STATUS](CVAR_STATUS.md), [CONFIG_STATUS](CONFIG_STATUS.md); names alone не consumer proof |
| Compatibility layers | native handlers/legacy Value/provider adapters | TODO: данные о суммарной стоимости и семантике; не удалять проверки механически |

Source anchors: g_main.c:1328–1329 init, :1517–1521 campaign Botlib condition, :2580 G_Script_ScriptRun, :2801 AICast_Active; sv_bot.c:518 Botlib setup. Эти номера относятся к текущему src-tree, не к будущему интегрированному клиенту. Общий код id Tech3 сохранять при необходимых потребителях независимо от происхождения. Master и Pathfinder не менять.

- [ ] Для каждого кандидата связный static call/data map и фактические modes/resources/maps.
- [ ] Отсутствие нужных consumers либо полноценная замена original behavior.
- [ ] Original GSC unchanged; все доступные campaign resources, не только Training.
- [ ] ABI/load/save/restore/events/ownership и runtime regressions.
- [ ] Compile затронутых модулей, rollback evidence и measurable cost при performance claim.

В E0052 удалений нет. Следующий шаг выбирать по конкретному campaign blocker/cost; общий census не является поводом вырезать AI_Cast/Botlib целиком.
