# X64. Потребители SETANIM на E0661 с E0333, X61 и X63

**Look phase собран в двух режимах. Eye/Face собран в двух режимах, оба функциональных запуска с --main вернули 1.** В четырёх списках зависимостей MSVC присутствует Core, нет setanim_look.inc. Флаг SETANIM_STANDALONE_LOOK отсутствует во всех четырёх командах. Дополнение X63 для самостоятельного теста не активировалось. SETANIM повторно не запускался.

## Разделение причин

* [X61](../x61/tests.patch) нужен текущему вызову SAOriginalCore в actor_setanim_transaction_test.c для передачи тринадцатого аргумента vmAnimationCommand. В Look phase для исторической ссылки 72b13af9163c6af0d185fc701dbb8521fbe27cb4 он остаётся только в обёртке. Генератор вызывает прежнюю функцию с 12 аргументами. [Проверка](verify.py) сверяет именно подменённый фрагмент с Git и control_override. Родительский манифест SET в этой ветке описывает предшествующую генерацию. Оба вызова build() и обе сборки x86 успешны. Запуск phase требует оригинальной DLL, поэтому здесь проверялась только сборка. Сохранились предупреждения MSVC C4405, C4090, C4028, C4005.
* Старый run_actor_look_candidate_test.py:66 ограничивал SET ранним распознавателем yaw. Дальше сборка Eye/Face останавливалась на отсутствующем ActorFaceTagMatrixRead (C2129). Проверка в run_actor_eye_face_benchmark_test.py:172 ожидала 30 тел при фактическом составе 31 ещё до расширения. [Частное дополнение](eye.patch) допускает по хешу действующий классификатор только в режиме SET, извлекает шесть необходимых тел из исходников, закрепляет порядок и полный состав 37 сигнатур. Для отсутствующих в фикстуре Session и scripted sample сохранён жёсткий отказ. В исходники GAME правок нет. При подготовке комплекта также потребовались dobj_bone_query_test.c и штатные квитанции ресурсов.
* В обеих запущенных сборках сверка 37 тел и обратная проверка Core прошли. Далее actor_eye_face_benchmark_test.c:47–52 сравнивает ответ GET_EYE с переносом TAG_EYE, проверив плотное вычисление для кости 77 и точные биты. В g_cod1_actor_look_host.inc:263 ActorEyeInvoke на промахе уже запрашивает BIP01 HEAD. Это расхождение контрактов присутствует в 3783b4f6. В обоих запусках первый отказ на строке 52 при побайтовом сравнении вектора. Непосредственный источник вектора при конкретном обращении за пределами этой проверки. Выбор новой эталонной кости, вектора и хеша требует независимого основания. Проверку и константы сохраняем. Дальнейшие случаи матрицы и CPU не проверены.
* Для контроля [baseline.py](baseline.py) возвращает к 3783b4f6 только Core и три тестовых файла X61/X63, сохраняя Aim и общее дополнение Eye. Набор отличий проверен целиком. Получен тот же текст отказа и тот же извлечённый модуль Eye. До этого места регрессии от E0333/X61/X63 не обнаружено. [Квитанция](receipt.json) фиксирует коды и хеши. Успех verify означает воспроизведение известного отказа.

## Повторение в новых каталогах

Из корня worktree, в окружении x86 MSVC с CL=/MP1. X63TREE — подготовленный комплект [X63](../x63/README.md), MAIN — локальный каталог архивов. Ни один скрипт здесь не запускает игру. Для двух команд Eye ожидается код 1. Каждую команду запускать отдельно.

```powershell
$x='docs/coordination/work/x64'
$w='build/worker/x64'
python -B "$x/prepare.py" $X63TREE "$w/tree"
python -B "$x/prepare.py" $X63TREE "$w/replay"
python -B "$x/phase.py" "$w/tree" "$w/current1" current
python -B "$x/phase.py" "$w/tree" "$w/legacy1" legacy
git apply --directory="$w/tree" "$x/eye.patch"
git apply --directory="$w/replay" "$x/eye.patch"
python -B "$x/baseline.py" "$w/replay" "$w/base"
python -B "$w/tree/tools/tests/run_actor_eye_face_benchmark_test.py" --main $MAIN --build-dir "$w/eye6"
python -B "$w/base/tools/tests/run_actor_eye_face_benchmark_test.py" --main $MAIN --build-dir "$w/previous"
python -B "$x/verify.py" "$w/tree" "$w/replay" "$w/base" "$w/current1" "$w/legacy1" "$w/eye6" "$w/previous"
```
