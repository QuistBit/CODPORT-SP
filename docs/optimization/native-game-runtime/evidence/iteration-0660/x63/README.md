# X63 · Штатная проверка SETANIM на E0661 + E0333 + X61

**PASS actor setanim transaction cases=193**. Настоящая команда tools/tests/run_actor_setanim_transaction_test.py с --main и --build-dir завершилась с кодом 0. В режиме counted сборка MSVC x86 /MP1 и функциональный процесс вернули 0. Участвовали шесть проверенных входов из штатного набора, 2078 узлов, цель 1691, ветвь 1614, два callback на операцию. Отчёт подтвердил удаление временных игровых материалов штатным механизмом. Остались предупреждения C4405 в cod1_native_turret_control.h и C4090 в cod1_actor_clock_ranges46.h.

## Какую ошибку исправляет патч

В /0659/ordinary-src не было двух входов теста q_math.c и g_cod1_ai_array_host.inc. Источники для комплектации теста взяты из 3783b4f6. После комплектации и [X61](../x61/tests.patch) получен отказ MSVC 2 при линковке. LNK2019 из SAOriginalCore относится к ActorLookStateOnlyProposal и ActorLookNodeCommandProposal. При дополнительной проверке на этапе подготовки обе исходные функции в Look сравнивают указатель мутации с ActorLookApply.

[Дельта](standalone.patch) поверх X61 включает только actor_setanim_transaction_test.c и run_actor_setanim_transaction_test.py. Собственный CLI добавляет блок из g_cod1_actor_look_host.inc с точными телами ActorLookBinding, ActorLookApply, обеих проверок и ActorLookCommandPreservesNamed. Обычная функция build_command при импорте сохраняет прежний состав, поскольку дочерние тесты самостоятельно поставляют Look. Ни одно значение предикатов не зафиксировано константой. В этой фикстуре ActorFaceClockSelected и ActorPhaseCommandBegin уже исключают ранний путь Face. На случай достижения его замыкания добавлен аварийный abort без успешного ответа. Эта проверка не заменяет тест активной фазы Face.

[Сверка](verify.py) проверяет обратимость инструментирования Core, пять функций Look, SHA входов и наблюдателей, реальное включение обеих транзакций, заголовка Look и нового фрагмента по /sourceDependencies. Второе изолированное наложение дало те же 495 входных файлов с нормализацией LF. [Квитанция](receipt.json) фиксирует хеши комплекта. Поле tracked_diff в штатном манифесте относится к родительскому репозиторию. Частные изменения учитываются отдельно по хешам текстов.

## Воспроизведение

Из корня worktree, в окружении MSVC x86. REPO содержит 3783b4f67fa11f67f9269726a6442b6203378b70, ORDINARY указывает на /0659/ordinary-src до E0333, MAIN на локальную папку игровых архивов. Использовать новые каталоги worker. В команде ниже предполагается CL=/MP1.

```
python -B docs/coordination/work/x63/prepare.py REPO ORDINARY build/worker/x63/new
python -B build/worker/x63/new/tools/tests/run_actor_setanim_transaction_test.py --main MAIN --build-dir build/worker/x63/test
python -B docs/coordination/work/x63/verify.py build/worker/x63/new build/worker/x63/test
```

Первый шаг применяет точный E0333, сверяет четыре новых текста с [X61](../x61/receipt.json) и накладывает обе тестовые дельты. На подготовленных E0661 + E0333 + X61 достаточно одной standalone.patch. Полная GAME, карта, ASan, временной профиль и отдельные потребители Look/Face в эту проверку не входят.
