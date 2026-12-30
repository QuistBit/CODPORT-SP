# E0076 / итерация0074 — производственная очередь активаций

Parent `722b98942bc77b7dc0679fa5b16a18a960026092`; новый production src-tree `54d5d0b447746e27f10a052ef4de7c02476625c8`, прежний `1f24b412b4365fd91b48bc26db9966e15ab1f69e`. Принята проверяемая часть B4C2: общий алгоритм очереди, настоящий GAME producer и current-frame consumer в существующем native-thread mode43. Это не готовый magicbullet и не полная игровая приёмка.

## Реализация

Исходное основание — [E0075](../iteration-0073/README.md) и сохранённый original stage1 scheduler. Новая оригинальная дисассемблировка/полные предыдущие frame опыты не понадобились.

- `g_cod1_trigger_queue.h`:256 записей с receiver/source `GscEntityRef`; map epoch и поколения обоих участников сохраняются до доставки. Представление порта не заявляется равным оригинальным12B records.
- Поддерживаются direct notify при полном count, один receiver slot за wave, byte-tag rollover, удаление обработанных/устаревших записей заменой последней и текущая VM между waves. Это не FIFO. Решение о повторной wave берётся из duplicate flag предыдущего sweep; сохранён original final-wave clear.
- Cursor/VM phase сохраняются при partial return. Уже отправленные уведомления не воспроизводятся после resume. Incarnation меняется при retirement; старый callback не может перезаписать состояние новой очереди. Рекурсивный drain отклоняется.
- `g_cod1_trigger_queue_host.inc` связывает алгоритм со штатными entity allocation checks, Session notify и R237 current phase. Только idle guarded TOUCH/USE с одним actor payload в существующем mode43/nativeThreads; vehicle/старые конструкторы сохраняют прежний путь. Нового Cvar или mission-name исключения нет.
- `g_cod1_gsc_test.c` направляет принятые TOUCH/USE в очередь и очищает её при Drop. `g_cod1_native_thread_frame.inc` обслуживает её перед actor/goal стадиями. Current pass не продвигает VM bucket; прежний exclusive pass закрывает логический кадр. Если ранний pass завершил последние потоки, кадр закрывается через EXCLUSIVE перед POST, без вызова actor producers на COMPLETED Session.
- Существующие GAME busy/Session reentry guards сохранены. Для COMPLETED/active_threads0 одноаргументная активация имеет доказанно ноль получателей; адаптер проверяет ссылки и завершает её без повторного запуска Session. COMPLETED с active threads, занятая Session и потеря владельца отклоняются.

Все новые символы статические, public DLL exports и клиентский ABI не менялись. Частота симуляции остаётся50мс/20Гц. Renderer, camera, prediction, Pathfinder и оригинальные GSC не изменены.

## Проверки

[validation-summary.json](validation-summary.json) содержит source/tool/binary hashes, команды, direct-child diagnostics и фактические результаты. Принятый MSVC14.52 HostX86 compiler/linker совпадает с сохранённым reference.

| Уровень | Результат |
|---|---|
| Производственный queue kernel | Plain и ASan PASS: swap-order,256 одинаковых получателей/rollover, direct overflow, удаление/reuse обоих участников, current-VM pause и deadline resume, append, rebind, recursive drain refusal, final-wave clear |
| Настоящий GAME adapter include с наблюдаемыми сервисами | Plain и ASan PASS: selection, Session busy/completed, current-frame resume, потеря Session/map/time/early certificate. Сервисные fixtures не являются genuine GAME/Session authority |
| Реальная VM и существующий compare suite | Plain и ASan, control и stack PASS: два одинаковых queued события возобновляют два последовательных waittill после повторной регистрации; endon отменяет отдельный поток, эффекта99 нет |
| Стандартная Windows сборка | ENGINE/GAME/CGAME/UI PASS. GAME source dependency report подтверждает новый header, host include и frame consumer; четыре текущих производственных файла совпадают с compiled snapshot |

Восемь принятых native runs, не восемь полных игровых испытаний. Kernel/whole-GSC tests скомпилированы на промежуточном src-tree `5e02d634b646774545f494d8d19481e964aeac07`; единственный последующий source diff — frame integration file вне их include sets. Эти неизменные проверки переиспользованы. После добавления завершения раннего COMPLETED кадра отдельно собраны actual adapter tests и все финальные модули на54d5. Whole GAME не ASan-инструментирован.

Первый новый VM fixture без map certificate получил штатный R243 authority refusal; исправлен fixture, guard не ослаблялся. Первоначальный default HostX64 запуск не используется как toolchain reference; все принятые результаты привязаны к pinned HostX86. GAME warnings2090, включая2070 прежних C4102; в новых queue header/host include warnings нет. Неуспешная подготовка теста не объявляется регрессией производственного кода.

## Воспроизведение

Из MSVC x86 developer terminal, сохраняя исходные compilation flags/hashes из summary:

```text
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS tools/tests/cod1_trigger_queue_test.c /Fe:queue.exe /link /STACK:8388608
queue.exe
cl /nologo /std:c11 /O2 /Gy /D_CRT_SECURE_NO_WARNINGS tools/tests/cod1_trigger_queue_host_test.c /Fe:queue-host.exe /link /STACK:8388608
queue-host.exe
python tools/tests/run_gsc_stack_compare.py --rounds 1
python tools/build_windows.py --output build/native-game-runtime/repro-e76-windows-x86
```

Для ASan добавить `/fsanitize=address` к component/compare compile commands в summary и использовать matching `clang_rt.asan_dynamic-i386.dll`. Не сравнивать ASan/plain diagnostics как performance A/B.

Финальные бинарники: `build/native-game-runtime/iteration-0074/windows-x86/bin/`. GAME `qagamex86.dll`:4009984B, SHA256 `ecfc570fdd911bf015b5e1cc3aa6edc7e637a42b9bbc06edf157073b7652d162`; остальные три hashes в summary. Условие выбора этого пути — уже допущенный профиль `+set g_cod1GscTest 1 +set g_cod1GscEntityTest 43 +set g_cod1GscNativeThreads 1 +set sv_fps 20`. Это только delta выбора существующего профиля, не полный startup CFG и не обход известных resource/link blockers. Незавершённый этап не выделялся в отдельный релиз; коммерческие ресурсы не публиковались.

## Непокрытая граница и продолжение

Не менялись activation wait/random timer, mod filter, два damage notify arguments и старые damage producers. Их полная native семантика ещё не принята. Этот patch не разрешает мировую сущность, hit damage/penetration, native bullet events или magicbullet descriptor. Save/restore queue не реализован; текущий fresh-map профиль уже отклоняет загрузку save. Доступность kernel не является новым полномочием VM host callback.

Следующий B4C2 — явная native event authority при исполнении VM: связать реальный producer с queue/notification continuation без повторного Session entry, сохранив endon/current task, overflow, deletion/reuse и поздний отказ. Изучить существующие typed native scopes и committed event paths, затем реализовать отдельную часть с реальным потребителем. Нельзя просто снять `gscTestBusy`, расширить публичный notify или добавить неиспользуемый API. World-source и общий bullet host остаются последующими частями.

Игра не запускалась: выбран component/build уровень, а обычная игровая приёмка остаётся pending. Это существенное изменение порядка событий требует полной интеграционной проверки Training→us_intro после конкретного исправления E0071 input. Technical74/count10, due70–72 остаётся BLOCKED, attempt69/passnull; прежний blocked run не повторялся и cadence не сбрасывалась. Performance A/B, полная стоимость SV и ускорение не измерялись.
