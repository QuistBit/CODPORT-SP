# Повтор измерения на Windows x86

Для записи нужны файлы оригинальной игры. Используйте исходники полной 05 с ABI `0x44535003`, зафиксированные в [сборочной ведомости](../production-05.json). Каталоги исходников и выхода должны быть разными. Сборка использует обычные группы MSVC и соответствующие каждой группе исторические заголовки.

Из корня checkout в Developer Command Prompt выполните следующие команды. Задайте абсолютные пути для `LAB` и `ASSETS`. Создайте `LAB` заранее, а `stage4-prof-src`, `diagnostic-bin` и `short` должны быть новыми.

~~~bat
set "COST=%CD%\docs\optimization\evidence\native-actor-runtime\stage-4\paired\cost"
set "KIT=%CD%\tools\tests\actor_owner_observer"
python "%COST%\prepare_scopes.py" . "%LAB%\stage4-prof-src"
pushd "%LAB%\stage4-prof-src"
python tools\build_windows.py --output "%LAB%\diagnostic-bin"
popd
set "CODPORT_SHARED_COST=%LAB%\short\shared-cost.bin"
python "%KIT%\capture.py" --engine-bin "%LAB%\diagnostic-bin\bin" --game "%LAB%\diagnostic-bin\bin\qagamex86.dll" --assets "%ASSETS%" --output "%LAB%\short" --native-anim 1 --native-dobj 1 --shared-dobj 1 --shared-compare 1
python "%COST%\extract_cost.py" "%LAB%\short" "%LAB%\exported-cost"
python "%COST%\self_time.py" "%LAB%\exported-cost"
~~~

Пройдите дневник и полосу по штатному маршруту, подберите обе M1 и дождитесь следующего указания Муди. Затем выйдите из игры. Оставьте `g_debugMove 0`. Контрольные границы вычисляются по первой реплике Фоули и маркеру второй M1. Для повторного разбора уже сохранённых данных выполните `python self_time.py .` из этого каталога.

Генератор берёт исходный QPC-наблюдатель и добавляет пары вход/выход в ENGINE и CGAME, а также имеющийся профилировщик GAME. При частной сборке для автоматического прохождения использовалась та же вставка ввода, что и в чистой паре. Для каждой группы объектных файлов сохранён свой комплект заголовков, три исполняемых модуля переcобраны с диагностикой. [Состав чистой пары](../build.json) · [Хеши диагностических модулей](capture.json)
