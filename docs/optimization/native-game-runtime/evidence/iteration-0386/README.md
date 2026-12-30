# E0388 / 0386 — Штатные вызовы Actor grenade

В отдельной композиции Program привязывает `checkGrenadeThrow`, `pickupGrenade` и `throwGrenade`. Runtime проверяет живую задачу и выделение получателя. Session проверяет карту, текущую программу Actor и переводит логическое время в физическое. GAME сверяет эпоху, кадр и часы перед входом в существующий владелец Actor и после возврата. `checkGrenadeThrow` доставляет вектор или undefined. Оба остальных метода выполняют обычные выражения аргументов и завершаются без сценарного значения. При выпуске уже удерживаемой гранаты готовность нового броска не требуется. [Патч](actor-grenade-methods.patch)

Двенадцать случаев проверили два исполнителя VM, переход через ожидание, три типизированных вызова, компоненты вектора, ошибку параметров и снятие допуска при смене кадра, карты, выделения и переданных данных. Нижний Actor в этом опыте управлялся стендом. Тринадцать физических случаев отдельно исполнили настоящие тела Actor/GAME для подбора и выпуска, неподготовленного броска и порядка checks. ENGINE-регистрация моделей, матрица руки, ответы WeaponDef и геометрия в физическом стенде заданы управляемыми провайдерами. Оба набора дали одинаковый результат в x86 и ASan. [Транспорт](VM_TRANSPORT.txt) · [Физические случаи](ACTOR_PHYSICAL_METHODS.txt)

В новой паре ENGINE/GAME собраны 62 и 60 единиц трансляции. В GAME сохранились 2090 предупреждений, новых C4013 нет. Загрузка GAME и запросы ABI 78 прошли, а прямой запуск с прежними файлами CGAME/UI получил нативный профиль Pathfinder и подготовил оригинальный source graph до прежней границы. Первый отказ Runtime переместился с `throwGrenade` в combat:665 на `teleport` в cover_crouch:82. Загрузка CGAME и исходный сценарий Pathfinder ещё не достигнуты. Тест использовал адресный запуск карты, исходные GSC и ресурсы сохранены, игровой процесс штатно собран супервизором. [Входы сборки](BUILD_INPUTS.json) · [ABI](GAME_ABI.txt) · [Игровая квитанция](PATHFINDER_METHOD_ADMISSION.json)

В установленном оригинальном GAME подбор устанавливает бит 1 в поле +0xA0, выпуск очищает тот же бит. В шести машинных случаях оригинальный ENGINE при установленном бите переходил к следующей сущности до записи текущей в список серверного снимка. Соседние биты сами по себе не вызывают этот переход. Это обосновывает `SVF_NOCLIENT` при удержании и возврат публикации при выпуске той же сущности. Проведение этого поля в кандидат, живая матрица руки и ветка безопасности отскока остаются открытыми. Сравнение FPS и CPU не проводилось. [Оригинальные GAME и ENGINE](RETAIL_HELD_SNAPSHOT.json)

```powershell
$e = 'docs/optimization/native-game-runtime/evidence'
$w = 'build/native-game-runtime/iteration-0386'
python "$e/iteration-0386/prepare_candidate.py"
& "$w/build_actor_grenade_transport.cmd"
& "$w/build_native_held.cmd"
& "$w/build_game_verified.cmd"
& "$w/build_engine_verified.cmd"
& "$w/build_game_abi.cmd"
python "$e/iteration-0386/verify_retail_snapshot_grenade.py" <retail-gamex86.dll> <retail-engine-memory-fixed-pe.bin> "$e"
python "$e/iteration-0386/run_actor_grenade_entry.py" --out 'build/native-campaign-runtime/e0388-actor-method-pathfinder-replay'
```

Машинная проверка оригинала использует Python с Unicorn. Бинарники и журналы игры хранятся локально. [Манифест](MANIFEST.json)
