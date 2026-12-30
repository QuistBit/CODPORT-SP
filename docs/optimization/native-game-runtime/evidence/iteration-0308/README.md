# E0310 / итерация 0308 — физический GetEye и ASB

[Неприменённый патч](query_pose_read.patch) расширяет E0309 до закрытой завершённой строки предыдущего тика в открытой native-фазе. VM receipt удерживает поколение, открытость и time root. GAME сверяет точный физический запрос, callback/context, владельца VM, epoch и время с текущей фазой. ActorPoseReadBegin проверяет lease актёра, законченный соседний кадр, уведомления, заголовок дерева и ревизии ресурсов. Только ASB использует новый readonly вход. Операции ArmFrame/Step/Drain проходят через прежнюю проверку допуска.

Холодный ActorEyeInvoke откладывает запись XYZ до финальной проверки VM. При отзыве после выхода GAME и Session запись освобождается. Cache hit в пределах GAME-тика возвращает XYZ без повторного сэмплирования. Новый вход ограничен previous-row GetEye и открытой фазой.

## Компонент с ресурсами

16 сочетаний и их повтор под ASan. Classic/stack и pointer/owned покрыты во всех четырёх сценариях. Успешный сценарий читает XYZ из матрицы BIP01 HEAD, совпадающей побитово с отдельным холодным чтением того же дерева. Повторный issued GetEye в том же тике читает кэш. Поздний отзыв сертификата VM, поздняя смена ревизии Scripted и незавершённая строка проверены отдельно. При отказах кэш пуст, а проверенные заголовки часов и числовое дерево совпадают со снимком. При отзыве task сам scheduler вправе завершить вызов успешно, при этом значение и кэш не публикуются. [Plain](asb-plain.json) · [ASan](asb-asan.json) · [Состав](COMPONENT_VALIDATION.json)

Живую ссылку и serial берёт реальный ActorGoalLease из ресурсного fixture. Использованы сохранённые доказательства E0306 и локальные ресурсы с четырьмя моделями, 104 костями, Face47 и Scripted60. Actual VM/Session открывает очередной кадр штатно, доставляет событие и возобновляет waittill. GAME cursor/profile и начальные actor/tree/resources остаются контролируемыми входами. Native GAME bootstrap, AnimationStep и занятость реального анимационного контроллера остаются открытыми задачами.

## Проверка фаз и финальной публикации

20 сочетаний plain и столько же ASan. Четыре действительных запроса из closed phase6 отказаны новым фазовым входом. В 16 open-native сочетаниях проверены строгие привязки и четыре исхода отложенной публикации, включая отзыв после GAME и Session. Эти 20 сценариев отдельно проверяют транспорт на авторском payload. [Plain](phase-plain.json) · [ASan](phase-asan.json)

Полный предложенный GAME x86 скомпилирован и слинкован в приватном наборе исходников. 60 единиц трансляции, 2090 существующих предупреждений, 0 C4013. ABI 77/59, четыре проверки неверного размера. DLL не издавалась. [Сборка](GAME-build.json)

Воспроизведение из корня checkout. Для ASB используются сохранённые generated fragments E0306 из build/native-game-runtime/iteration-0304/plain-final, которые создаёт прежний run_asb_query.py. Переменная originalMain содержит путь к Main локальной оригинальной установки. Для каждого запуска требуется новый выходной каталог.

~~~powershell
$e = 'docs/optimization/native-game-runtime/evidence/iteration-0308'
$b = 'build/native-game-runtime/iteration-0308'
python -B "$e/proposal_sources.py" "$b/recheck.patch"
git apply --check "$b/recheck.patch"
python -B "$e/run_pose_phase.py" --build-dir "$b/phase-plain-v2"
python -B "$e/run_pose_phase.py" --build-dir "$b/phase-asan" --asan
python -B "$e/run_issued_asb.py" --main $originalMain --build-dir "$b/asb-recheck"
python -B "$e/run_issued_asb.py" --main $originalMain --build-dir "$b/asb-recheck-asan" --asan
python -B "$e/build_candidate.py" --output "$b/game-recheck"
~~~

Следующий шаг — допуск у реального native GAME владельца между partial/resume и проверка current-строки. Для активации нужен общий механизм по картам и профилям. Игровая приёмка logical7000, Look и Training → us_intro остаётся открытой. CPU, wall, память и масштабирование не измерялись.
