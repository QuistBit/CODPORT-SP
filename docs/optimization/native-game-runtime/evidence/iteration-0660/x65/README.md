# X65. Источник координат глаза

**Старые числа годятся для проверки конкретного TAG_EYE. У текущего Actor GET_EYE другой контракт с отдельным тестом.** Исправлять расхождение X64 заменой трёх чисел в E0031 нельзя. Изменились и запрашиваемая кость, и частота обращений к поставщику.

## Происхождение

1. В [E0030, границы поставщика](../../../optimization/native-game-runtime/evidence/iteration-0028/provider-boundary.md) и [E0031](../../../optimization/native-game-runtime/evidence/iteration-0029/README.md) выбран обычный unmounted, Face selected, scripted=false, sourcePose=0. В 669ea3ec и ad0f2c0a сам ActorEyeInvoke запрашивал TAG_EYE. Числа 1119615803, 3252733800, 1116773586 — битовые представления XYZ в run_actor_eye_face_test.py:138 для случая 6 после ordinal 2041. В actor_eye_face_benchmark_test.c:47–60 они повторены для нулевого владельца, с поправкой X у следующих. Контрольная матрица использует кость 77 конкретной сборки из 104 костей. Имя тега переносимо, этот индекс и численный результат для произвольной модели не установлены.
2. [E0096](../../../optimization/native-game-runtime/evidence/iteration-0094/original-eye-contract.json), actor_cache, документирует четыре случая положительной ветви зарегистрированного geteye с предоставленной матрицей. При одинаковом времени повтор возвращал прежнее значение, на следующем сроке поступало новое. В [E0097](../../../optimization/native-game-runtime/evidence/iteration-0095/README.md) с b4019654 появился BIP01 HEAD с кэшем XYZ. Отчёт прямо исключает перенос старых чисел TAG_EYE на голову. Вне доказательства остаются отсутствие головы, другие писатели метки, побочный эффект направления головы и полная эквивалентность расписания.
3. [E0098](../../../optimization/native-game-runtime/evidence/iteration-0096/README.md) добавил ограниченное чтение ранее зафиксированной позы. Выбор головы сохранился. В [X64](../x64/README.md) обе версии Core дошли до ошибки строки 52 уже после проверки TAG_EYE. Это согласуется с историей. Конкретный hit/miss на том обращении журналом X64 не установлен.

## Что определяет выбор

Исходники на 3783b4f6 под src/game/gsc_host, дополнительно сверены сохранённые пять файлов X64. Ссылки ниже даны на функции, чтобы учитывать разницу нумерации.

| Запрос и состояние | Действие |
|---|---|
| ActorEyeInvoke, GET_EYE без ActorGoalLease | Передаёт запрос G_Cod1SpatialNativeHost. В g_cod1_spatial_natives.inc требуется PlayerNativePlayer и используется CalcMuzzlePointForActivate. Отсутствие головы у уже принятого Actor сюда не переводит. |
| GET_EYE с Actor, тот же физический tick и полное совпадение lease | Возврат сохранённых мировых XYZ с проверкой владельца, запроса и снимков Actor/Entity. Повтор после изменения положения в том же тике сам по себе не требует новой матрицы. Сброс ActorLookReset очищает кэш. |
| Промах | g_cod1_actor_look_host.inc:248–272 запрашивает BIP01 HEAD. Публикация после проверок. В ActorLookTagMatrix сначала возможен ActorFaceTagMatrixRead по разрешению фазы, затем scripted Face, иначе turret для mounted либо unmounted. Последний делегирует Face при ActorFaceClockSelected. Внутри g_cod1_actor_face_tags.inc источник позы определяется отдельно через sourcePose, scripted или FaceUnmounted. Наличие ветви ещё не гарантирует успех запроса. |
| Unmounted с выбранным Face и отставшим деревом | ActorLookPrepareQuery требует ActorPoseReadBegin. В g_cod1_actor_pose_read.inc проверяются текущая фаза Session, предыдущий tick, владелец, закрытая запись Face, пустая очередь и идентичность. Для обычной записи разница 50 мс, для scripted 50/100/150 мс и ровно следующий gameFrame. При ненулевом frame требуется generation=frame+1. Сам по себе интервал права не даёт. |
| ActorAimAtPos | Только scripted clock, без mounted. Проверяет метод, пустые лишние поля, aimNodesSet, runtime/catalog, lease, текущий graph tick и шесть листьев. После ActorLookPreparePose читает ActorLookTagWorld с TAG_EYE через Face, затем вычисляет C1AAM14_Weights и вызывает ActorAimTransaction. Кэш ActorEyeInvoke не участвует. E0661 затрагивает частное SetWeight, E0333 добавляет 0 в вызов Core с sourceOwned. Обе правки сохраняют выбор тега. Независимого свидетельства о полном оригинальном Aim из проверенных текстов нет. |
| G_Cod1ActorLookFrame | Отдельный TAG_EYE для шага Look после проверки владельца и шага 50 мс. При отсутствии строки или готовности, повторе tick либо неактивном Look с нулевым yaw эта часть не выполняется. |

## Следствие для тестов

Сохранить старый тест как исторический с соответствующим источником. Для актуального GET_EYE ориентиром служат tools/tests/run_actor_eye_cache_test.py и actor_eye_head_resource_test.c. Ветка resources заменяет прежний main, сравнивает ответ с матрицей головы, проверяет повтор без обращения Face и обновление на следующем подготовленном тике. В парах (nativeAnim, nativeDObj) участвуют (0,0), (1,0), (1,1). Для (0,1) штатного допуска нет. Отдельно проверять Aim по входу TAG_EYE и весам, без использования старого номера 77 как общего.

**Не переносить eye.patch X64 глобально.** В actor_pose_read_fixture.py для resources уже добавляются G_Cod1GscActorReadPhase, тела из pose_read, ActorFaceUnmountedSampleRead, ActorFaceTagMatrixRead и ActorScriptedSampleFullRead. Повторная вставка создаёт конфликт определений и наблюдателей. Перед отдельной проверкой cache нужно оставить одного поставщика каждого тела и проверить, как добавить недостающие две Look-проверки. Современная сборка этого варианта здесь не проверялась.

[Сверка](verify.py) выполняет только чтение текстов через git show и сверяет [23 SHA256](sources.json). Из корня выполнить `python -B docs/coordination/work/x65/verify.py`. Флаг `--held` дополнительно читает пять исходных .inc X64 из локального worker. Игровые ресурсы, исполняемые модули и сборки не использовались. Ожидаемые результаты оставлены прежними.
