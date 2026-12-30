# Review: только server-private native-shot transport

- `src/game/cod1_gsc/gsc_native_turret_events.h`: явные селекторы и transient operation services current/begin/emit/end. Zero getter result сохраняет невыбранный путь; -1 — отказ выбранной операции. Token непродляемый и неприменим после возврата.
- `src/game/g_cod1_native_turret_events.h`: production Begin/Arm/End для существующего R234 single-hit producer; zero Begin сохраняет legacy вызов. Это не новый пустой handler и не смена retail DLL exports/syscall ABI.
- VM/Session structs private; их consumers пересобраны согласованно. GscTurretHost signature и script names не менялись.
- GAME binding сохраняет исходную Session current/context пару до logical/physical translation. Pointer на CombatEventTicket относится только к непосредственному G_Damage span.
- Возможные конфликты при будущей интеграции: server R232 transport, endon_cancel primitive, gsc_test combat dispatcher и turret-shot final preflight. Клиентские часы, renderer/DObj и shared event structs не менялись, отдельный common-interface patch не требуется.
- Приёмка ограничена README; real-game и full integration pending. Не объединять ветки автоматически.
