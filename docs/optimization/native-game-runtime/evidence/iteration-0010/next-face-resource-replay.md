# Следующий NGR-0104: FACE resource entry

После E0012 следующий конечный replay — actual [`ActorFaceTagRead/Resource:121–158`](../../../../../src/game/gsc_host/g_cod1_actor_face_tags.inc#L121) под actual Current/Fence из [E0008](../iteration-0006/face-owner-boundaries.md). Это ещё не включённый acquisition/cache этап outer Current→provider chain. Изолированное добавление `ActorControllerAnimationPrivate:32` не выбрано: оно проверяет один static range и само по себе не подтверждает дорогой P1 hotspot.

Использовать существующий captured Foley composition: четыре models, восемь проверенных model/parts, 104 bones, TAG_EYE ordinal77. Новая [resource regression интеграция](resource-regression-boundaries.md) предоставляет exact hashes и temporary original bytes. FS service контролируется, но читает эти действительные bytes; production `C1AD14_Create`, cache publication и private staging/unwind существующего outer entry сохраняются.

Приёмка следующей проверяемой части:

- Cold resource load и повторный cache hit одного composition возвращают тот же resource/topology/tag lookup; повтор не выполняет cold FS acquisition.
- Воспроизведены Current/Fence после open/read/close и перед resource publication. Mutation owner/generation/input/resource/map-reset на каждой внешней границе даёт отказ без stale publication и staged leak; новый корректный вызов после unwind успешно повторяется.
- Counted и quiet CPU серии разделяют warm/cold и resource work/callback counts. Это baseline фактического выбранного этапа, не время полного тика.
- Неисполненные readiness/clock/Session и прочие provider leaves явно обозначены. GPU, renderer, клиентская и shared ABI реконструкция не затрагиваются; оригинальные GSC не меняются.

Production кандидат допускается только после этого baseline и lifetime/reentry proof. Отклонённые E0007 и typed FaceFrame не повторяются. Этот план не расширяет принятую component приёмку до полноценного GAME/campaign execution.
