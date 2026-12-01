# Измерение серверного тика без текстового профиля

Приватный Wolf пишет QPC-метку для каждого завершённого логического тика и отмечает два штатных сообщения Training. На обоих обычных проходах использован один Wolf, CGAME и UI. Отличалась только GAME. Серверный и игровой текстовые профили выключены. [Результаты и хеши проходов](../../../docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text/README.md)

## Границы

Формат V3 сохраняет раскладку V2. Заголовок занимает 24 байта (`<Iiiiq`), запись 20 байт (`<qIii`, QPC, thread ID, тип, аргумент). Максимальная ёмкость равна 524 288 записям. Частоту QPC берут из заголовка. Типы 1–27 сохранены. Тип 1 соответствует возврату из фактического swap. [События V2](SLICE_MEASUREMENT.md)

| Тип | Аргумент | Где стоит метка |
|---|---|---|
| 28 | Серверное время завершённого тика в мс | При нескольких готовых тиках в одном вызове метка промежуточного тика следует после `SV_RunDueFrame` и получения нового `SV_FrameQuantum`. Её ставят, если остатка хватает на следующий шаг. Для последнего тика метка следует за возвратом из `SV_PublishFrame`. Время тика сохраняется до публикации. |
| 29 | 1 для `here.`, 2 для `got2carbine` | В `Com_Printf` сразу после форматирования сверяется полный исходный аргумент с префиксом `z:        `. Отдельный перевод строки оставляет обычный вывод и не порождает вторую метку. |

Ранний частичный шаг и отдельная публикация без завершённого логического тика не создают тип 28. Внутри `SV_TickReport` прежняя метка удалена. Обычные записи swap и активности сервера остаются независимыми. Полное активное время определяется по объединению интервалов работы внутри границ тика. Расстояние между соседними метками QPC включает время ожидания. [Независимый анализатор](silent_frames.py)

## Повтор измерения

Из x86 Native Tools Command Prompt for Visual Studio взять завершённый приватный V2-03 с исходниками `patched`, историческими заголовками `units`, ответными файлами компилятора и доступными объектами первоначальной штатной сборки. Запустить из корня checkout. Сборщик сам создаёт каталог `<new-v3>`. Проверка бинарника выполняет реальные инструкции в Unicorn 2.x.

```text
python tools/tests/actor_owner_observer/build_route_observer.py <retained-v2-03> <new-v3>
python tools/tests/actor_owner_observer/verify_route_observer_image.py <new-v3>/input/WolfSP.exe <new-v3>/image-check.json
```

Сборщик применяет частный patch к копии четырёх файлов, пересобирает три объекта и перелинковывает Wolf с остальными входами V2. Оригинальный проход и повторная сборка имеют разные хеши PE. Контроль инструкций и значений аргументов прошёл на обоих образах. Проверка привязана к раскладке x86 этого наблюдателя. [Patch V3](route_v3.patch) · [Хеши и адреса](../../../docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text/observer-v3-build.json) · [11 проверок в собранном PE](../../../docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text/observer-v3-x86.json)

Для нового парного прохода выбрать один V3 Wolf, CGAME и UI, использовать соответствующую внедряемой GAME карту символов только для драйвера ввода и для каждого процесса задать в `CODPORT_ACTOR_TRACE` новый путь к файлу. На обеих сторонах нужны `sv_gscTickProfile 0`, `g_cod1FrameProfile 0`, `sv_framerate_smoothing 1`, `g_cod1GscStackVm 1`, `g_debugMove 0`, `g_cod1NativeAnimTree 1`, `g_cod1NativeDObj 1`, `g_cod1SharedDObj 0`, `cg_cod1SharedDObjCompare 0` и `cg_cod1SharedDObjRender 0`. Подтвердить чтение настроек, два сообщения Training, оба подбора M1, следующую инструкцию Муди, штатный выход и отсутствие строк обоих текстовых профилей. Окно измерения задаётся событиями 29 в QPC. [Фактическая конфигурация контроля](../../../docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text/control-receipt.json) · [Конфигурация кандидата](../../../docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text/candidate-receipt.json)

Из каталога локального оконного драйвера обычный ввод для двух опубликованных запусков выполнен следующими командами. Эта обёртка использует локально установленные игровые данные и подготовленные комплекты модулей.

```text
python -B -u stage6-run.py native-notext-main-v3 native-notext-main-short quiet 1 short 0 0
python -B -u stage6-run.py native-notext-face-v3 native-notext-face-short quiet 1 short 0 0
```

Пересчёт опубликованных результатов из Git работает без игры, MSVC и локального драйвера.

```text
python tools/tests/actor_owner_observer/silent_frames_test.py
python tools/tests/actor_owner_observer/silent_frames.py docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text control
python tools/tests/actor_owner_observer/silent_frames.py docs/optimization/evidence/native-actor-runtime/typed-faceframe/no-text candidate
```
