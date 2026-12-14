# Состояние восстановления кампании

**0489/E0491. На начальном дереве Actor активный UpdateProne выполнил пять правок без изменения строки перехода 273.** [E0491](evidence/iteration-0489/README.md)

Родитель 43e06dabbd06b9ef0c96d345662fc9828b9b6331. Отдельный кандидат iteration-0489/candidate-src с хешем набора db270200ddb26182e6cbf9a7719e4b20ea90d7ef1fd5acda5be192f9596ddbc9. С исходными GAME и ENGINE x86 сопоставлены десять вызовов UpdateProne до первого кадра. В обоих вариантах VM совпали порядок 30 операций и восемь полей в 138 наблюдениях строк. При активной стойке два Set на 282 и 284 сопровождаются тремя SetWeight на 283, 255 и 281. Узел 255 является родителем перехода. Повторный запуск 273 через этот обработчик не обнаружен. Видимая поза, продвижение времени и потребитель CGAME пока не проверены. Рабочие src и tools сохранены. E0338 подтвердил штатное завершение Training и переход через 20 реплик us_intro до загрузки Pathfinder. E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

В диагностическом MAIN на одном Actor через VM и Session приняты SetAnim, SetProneAnimNodes и UpdateProne. Остановку при подготовке Pathfinder этот опыт не менял. Игра не запускалась.

**0488/E0490. Обработчик SetAnim создал граф Actor и выполнил пять команд на одном дереве до DObj.** [E0490](evidence/iteration-0488/README.md)

Родитель a99b6e022fcf7ac59b216d191c8ecaa17cbf78f5. Отдельный кандидат iteration-0488/candidate-src с хешем набора 28193726b57d73c2b8b11e99b9111a9a7312ee8b65209164392818dfaaae1203. В каждом из режимов x86 и ASan 18 сессий, 60 вызовов, 46 принятых команд и 14 ожидаемых отказов. Четыре полные последовательности прошли до ожидания. В исходных GAME и ENGINE x86 80 наблюдений серверных строк совпали по восьми полям с портом. Немедленный повтор 273 изменил только остаток смешения с 0,2 до 0,1998 с. Видимый повтор пока не объяснён. Рабочие src и tools сохранены. E0338 подтвердил естественное завершение Training и переход через 20 реплик us_intro до загрузки Pathfinder. E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

В диагностических корнях проверены цепочки MAIN и aitype → INIT → MAIN без активного кадра и DObj. Это не подтверждает запуск Pathfinder. Игрового запуска в данном опыте не было.

**0487/E0489. При проверке SetAnim на 273 потребовался зарегистрированный лист 284, которого не было среди изменённых строк.** [E0489](evidence/iteration-0487/README.md)

Родитель 93a35c13c8cffee5d3541c2521fc4b113784f0cd. Отдельный кандидат iteration-0487/candidate-src с хешем набора cf0e2eeb9bb9930d1d9959f60f6e5834a5112a4e031f7c470c528eb4f09c55df. По 30 сессий x86 и ASan. В 12 случаях частная проверка прошла, в 6 завершилась отказом до current и в 12 после него. Вызовы обработчика не опубликовали изменений. Нативная инициализация Actor без DObj и освобождение проверены, прежние граф и строки заданы стендом. Активные src и tools сохранены. E0338 подтвердил штатное завершение Training и переход через us_intro с 20 репликами до загрузки Pathfinder. E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

Данные прежней команды заданы стендом. Прохождение проверки не является успешным вызовом GSC на карте. Причина отказа E0462 не изменилась, игрового запуска не было.

**0486/E0488. Две команды UpdateProne прошли ActorLookFence и остановились до копирования из-за отсутствия графа Actor.** [E0488](evidence/iteration-0486/README.md)

Родитель 1019b881ff82baad536714f6d4b4b236f03fb922. Отдельный кандидат iteration-0486/candidate-src с хешем набора d09a5a663dcd76520fa406e9727036612f8856d0bcd9385b92e055de79aa9b78. В x86 и ASan по 16 сессий. Проверены срок действия команды и отмена при изменении владельца или данных. На стенде в дереве слота подготовлены и отброшены шесть строк SetAnim. На отдельном дереве все 40 серверных строк совпали по восьми полям с E0484. Штатный SetAnim по-прежнему остановился на ActorGenericBuild. Вызовы не опубликовали изменений. Активные src и tools сохранены. E0338 подтвердил штатное завершение Training и переход через us_intro с 20 репликами до загрузки Pathfinder. E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

Диагностический MAIN не подтверждает запуск исходного сценария. Причина отказа E0462 не изменилась, повторного игрового запуска не было.

**0485/E0487. GAME проверил ресурс 273 и оба листа UpdateProne до и после current без выдачи часов.** [E0487](evidence/iteration-0485/README.md)

Родитель 10a3371d91504f718d80edcb8ed0dda118a193ee. Отдельный кандидат iteration-0485/candidate-src с хешем набора 6a7b9d5b08fcb2e782ea016cb22fa5b68c3fe0631ea9cb266ea6bd0319802660. В 16 сессиях на конфигурацию четыре запроса прошли проверку ресурсов, 12 контролей отклонены. В отдельной трассе UpdateProne остановился на требовании TurretAnimationMapCurrent(0) в ActorLookScope. Все команды в итоге отклонены, дерево слота не изменялось. Для 273 установлены 26 кадров, частота источника 30 и одна авторская метка. Активные src и tools без изменений. E0338 подтвердил штатную загрузку Pathfinder, E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

Диагностический MAIN вызывает SetAnim либо UpdateProne. Реальные веса и события персонажей кампании в этом опыте не менялись. Повтор E0462 зависит от изменения причины отказа.

**0484/E0486. Исходная строка 273 получила индексы 5 и 12 в двух определениях VM. Проверена передача индекса и родителя в GAME.** [E0486](evidence/iteration-0484/README.md)

Родитель fc0ced72ca1e345d3dca2cdc638f253bfa8cb3bc. Отдельный кандидат iteration-0484/candidate-src с хешем набора aa7a65283f6de7edc657052f1a479d98153f8b014619c128cabd89401603cef3. Для 16 определений совпали порядок и родители по данным оригинального ENGINE E0410. Обе VM проверили четыре размера на одном ATR. При смене идентичности таблицы или подмене повторного ответа команда остановилась до старой проверки. Стабильные запросы дошли до ActorGenericBuild и были отклонены. Активные src и tools без изменений. E0338 подтвердил штатную загрузку Pathfinder, E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

Номера 5 и 12 получены на диагностических корнях. Фактические номера в кампаниях зависят от собственного набора ссылок. Повтор миссии остаётся зависимым от допуска общего механизма.

**0483/E0485. Дерево слота пережило освобождение Actor. При повторной выдаче того же слота старые ссылки отклонены.** [E0485](evidence/iteration-0483/README.md)

Родитель 008a25457754c3dee604598e3e160958663ad4fe. Отдельный кандидат iteration-0483/candidate-src с хешем набора bf6f16aa0f45a78ecb2b218ff969b4406c50d6f90b38c4b63fdd1c8e4ffbef70. В двух VM проверены резервирование до и после подготовки банка, два вида отката, все 32 слота, повторное выделение и сброс. Смена ревизии дерева или позы в current остановила вызов до invoke. При стабильном дереве команда дошла до хоста и была отклонена. Подготовка дерева не даёт разрешения на воспроизведение. Активные src и tools без изменений. E0338 подтвердил штатную загрузку Pathfinder, E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

Тестовые корни управляют проверкой срока жизни. Сценарий кампании не запускался. Повтор E0462 остаётся зависимым от допуска общего механизма.

**0482/E0484. Оригинал выделяет деревья всех 32 слотов Actor до размещения. Записи воспроизведения появляются при обращении.** [E0484](evidence/iteration-0482/README.md)

Родитель 5cfde2cee1a53bc5b433c39135cef2dea1891a18. GAME и ENGINE x86 создали 32 дерева Actor, одно отдельное и 64 для тел с нулём занятых строк. На двух контролируемых Actor привязка DObj и SetAnim выбрали одно и то же дерево. В 80 сравнениях серверных строк совпали все восемь полей с арифметикой порта. При активном 273 повторный SetAnim и отдельные команды 282/284 сохранили фазу. SetAnimRestart обнулил её без нового выделения. Игровая причина двойного prone пока открыта. На полном каталоге частный ActorGenericFresh и его копия с активным листом отклонены ActorGenericActiveAssets. Активные src и tools и кандидат E0483 без изменений. E0338 подтвердил загрузку Pathfinder, E0462 остановился при подготовке maps/pathfinder:1338 до MAIN.

Порядок привязки и команды задавался на стенде. Порядок в исходном сценарии и фактическую публикацию CGAME ещё предстоит проверить. Миссию повторно не запускали.

**0481/E0483. Установлено первое условие отказа SetAnim. Исправлена проверка полной команды в отдельном кандидате.** [E0483](evidence/iteration-0481/README.md)

Родитель ec5be49517bd4203374c140caa1dd03e9ef8a0b6. В E0482 восемь вызовов с подменой после проверки Actor доходили до старого сборщика. Запись не происходила. В E0483 все восемь отклонены раньше. В каждой из двух конфигураций на 42 диагностические сессии пришлось шесть неизменённых SetAnim. Все остановлены в ActorGenericBuildFrom(NULL) при уже опубликованном владельце карты. Дерево и часы не запускались. GAME и ABI 85/61 проверены. Активные src и tools без изменений. E0338 подтвердил естественную загрузку Pathfinder. E0462 остановился при подготовке maps/pathfinder:1338 до MAIN. Игру повторно не запускали.

Проверка изолирована на трёх диагностических корнях. Первая команда исходного Pathfinder и визуальный повтор prone остаются отдельными задачами.

**0480/E0482. В отдельном кандидате проверка получателя SetAnim проходит. Обработчик по-прежнему отклоняет команду.** [E0482](evidence/iteration-0480/README.md)

Родитель 745a62b4371d2f953a9115d23e4ed8d536d4772c. На каждом из стендов x86 и ASan выполнены 22 сессии с двумя вариантами VM. Шесть обращений из aitype, INIT и MAIN дошли до ActorImmediateInvoke, запусков клипа нет. Двенадцать подмен и повторных входов отклонены в GAME, ещё две поздние замены Actor при той же сущности обнаружены в VM. Отдельная GAME собрана, ABI 85/61 проверен. Активные src и tools без изменений. E0338 подтверждает естественную загрузку Pathfinder. В E0462 подготовка программы остановилась на maps/pathfinder:1338 до MAIN. Игру повторно не запускали.

Наблюдались диагностические корни с управляемым размещением одного Actor. Первая команда исходного Pathfinder и визуальный повтор prone остаются отдельными задачами.

**0479/E0481. При полностью загруженном банке карты ActorGenericValidate отклоняет SetAnim до вызова обработчика.** [E0481](evidence/iteration-0479/README.md)

Родитель a84a69645fb34b3e36e7524b773652202056f7b7. В x86 и повторно под ASan по восемь сессий на двух вариантах VM. Все 263 клипа загружены через GAME. Два контрольных запуска дошли до ожидания в диагностическом MAIN. Шесть команд из aitype, INIT и MAIN отклонены на ActorGenericBuild при действующих аренде Actor, времени и ресурсах. Обработчик анимации не вызывался. Размещение и сценарии задавал стенд. Игровой код и кандидат E0471 не менялись. Подтверждение E0338 до загрузки Pathfinder и остановка E0462 на maps/pathfinder:1338 при подготовке программы сохраняются.

Вызовы первого ряда при раздельном конструировании и начальном INIT воспроизведены на диагностических корнях. Первая команда настоящего Pathfinder и причина визуального повтора prone ещё не установлены.

**0478/E0480. Две программы с одним ATR дали 4 и 50 узлов VM при одинаковых 2078 узлах GAME. Каталог карты не разрешает перенос дерева E0479.** [E0480](evidence/iteration-0478/README.md)

Родитель 2cc4ab6af5b6489c58b701f03da8842ea7824f61. В двух сессиях x86 и повторно под ASan через штатную подготовку получены идентификаторы программы, каталога, VM, пространства имён и определения. В обеих сессиях отклонены старый путь создания банка, получение XAnim и перенос. Создание записи Actor проверено отдельно под управлением стенда. Условие rows_available менялось вместе с числом узлов VM. Воспроизведение карты и вызов MAIN не выполнялись. Исходники кандидата E0471 и рабочий игровой код без изменений. Сохраняются E0338 до загрузки Pathfinder и остановка E0462 на maps/pathfinder:1338 при подготовке программы.

В стенде намеренно отсутствовали ресурсы локомоции. Отказ GscMapActorBankReport в этих условиях не отменяет ранее подтверждённую загрузку ресурсов Pathfinder.

**0477/E0479. В исходном ENGINE клиент получает новый DObj до очистки вытесненного дерева. На следующем тике анимация продолжается до вызова обработчика типа 13.** [E0479](evidence/iteration-0477/README.md)

Родитель d868c7bb0d9c023b3c1f8d2d829a06ae250498f9. Четыре опыта прошли через 28 вызовов диспетчера ENGINE. Служба 146 передала индекс 3 клиенту, затем 105 освободила строки прежнего тела. Обработчик 1 в 17100 назначил срок 17150. В компоненте GAME x86 и ASan выполнены по две передачи C1GARecord и C1ActorXAnim с сохранением указателей, отклонены 17 случаев изменения или отмены операции. Выделение модели и источники ресурсов контролировал стенд. Кандидат E0471 и рабочий код не менялись. Сохраняются E0338 до загрузки Pathfinder и остановка E0462 на maps/pathfinder:1338 до MAIN.

Вместо вложенного чтения E0478 выполнены исходные службы ENGINE. Полный сценарий карты, привязка настоящей модели и причина видимого повторения prone на полосе препятствий остаются открытыми.

**0476/E0478. При заполненной таблице исходный GAME освобождает прежнюю сущность, а дерево нового тела остаётся доступным в том же слоте.** [E0478](evidence/iteration-0476/README.md)

Родитель b95e10f53014b7d5e4251807c6139455f72d7bda. В девяти вытеснениях и одном опыте со свободной строкой совпали все 85 значений квадрата расстояния и десять решений. Проверены 19 вложенных чтений дерева при управляемом вызове службы 94. Обычное освобождение в порте разрушает состояние XAnim. Серверный CDT_Select отклоняет активного Actor. Замена модели с сохранением дерева проверена только для обычной сущности с прежним ключом. Кандидат E0471 и рабочий код не менялись. Сохраняются E0338 до загрузки Pathfinder и остановка E0462 на maps/pathfinder:1338 до MAIN.

Вложенное чтение инициировал стенд. Его результат подтверждает доступную в этот момент версию дерева. Поведение реального ENGINE при вызове службы 94 и повторение prone курсантов остаются открытыми.

**0475/E0477. После возврата 2 из Think исходный GAME освободил Actor и Sentient, сохранил сущность и передал её дерево в таблицу тел.** [E0477](evidence/iteration-0475/README.md)

Родитель 55dd148a6dde21180ed5170e5b337d2b9bd99f57. В 12 контролируемых опытах слот 144 дошёл до фазы 7 с типом 13 и сроком 17100. Проверены две свободные позиции, перенос шести полей позы и три момента очистки команды. Отдельно вызванный ActorRetireSentient кандидата E0471 сохранил ссылки на противника и его срок, которые оригинал очищает раньше. Компонент x86 и ASan сопоставил 36 записей наблюдателей, позу перед расчётом опоры и выбор дерева. Рабочий код и E0471 не изменены. Принятая цепочка E0338 до загрузки Pathfinder сохранена. E0462 остановлен на maps/pathfinder:1338 до MAIN.

Вызов создания модели проверен с фиктивным идентификатором. Реальные ресурсы, повторное использование слота и игровая приёмка остаются открытыми. Эта серия не объясняет видимое повторение prone.

**0474/E0476. В исходном GAME подписчики groundEntChanged возобновились в начале следующего кадра, до подготовки анимации.** [E0476](evidence/iteration-0474/README.md)

Родитель 4e475a6acb90058b2787daa188e49b266309a366. В четырёх опытах пройдены фазы 6 и 7 и следующий кадр до входа в 2004D4D0. При частичном результате 122 повторился анимационный шаг, Think остался один. В фазе 7 опубликована позиция. В отдельной серии из 36 вызовов обнаружены две независимые причины связи сущности. Порт x86 и ASan совпал по проверенным решениям и по очереди в 18 сессиях на конфигурацию. Использованы синтетические сценарии и контролируемые ответы. Рабочий код и кандидат E0471 не изменены. Сохраняются E0338 и остановка E0462 на maps/pathfinder:1338 до MAIN.

Раннее завершение синтетического потока привело ко входу в преобразование через 50 мс. Работа с настоящим деревом и штатным сценарием карты остаётся открытой. Результат не устанавливает причину повторного prone курсантов.

**0473/E0475. При одном Think состояния 6 начальная и повторная выборки опоры разделены движением и публикацией позиции.** [E0475](evidence/iteration-0473/README.md)

Родитель 0e3b294565f692851b8d22315833fcc4b6d0c57c. Исходный диспетчер завершил 27 вызовов, в том числе 18 подряд с шагом 50 мс для одного Actor. В 800 мс после группового события 6 Sentient сменил команду с 2 на 4. Связи с Actor сохранились, один из двух запросов области прекратился. Компонент x86 и ASan совпал по 357 запросам капсул, 52 запросам областей и постоянным данным физики. Выявлено одно отличие локальной рабочей памяти при неподвижности. Ответы движка контролируемые. Изменений активного кода и кандидата E0471 нет. Сохраняются E0338 и остановка E0462 на maps/pathfinder:1338 до MAIN.

Две выборки относятся к состоянию 6. Они не доказывают причину повторного перехода курсантов. Игровая приёмка Pathfinder ожидает привязки общего метода.

**0472/E0474. В состоянии 6 поле +18C отключает обычный prone и разрешает отдельную коррекцию по поверхности.** [E0474](evidence/iteration-0472/README.md)

Родитель 021be50611dfb6d123604036bffdcc19ae195243. В исходном GAME проверены 19 входов через диспетчер и 12 отдельных продолжений после движения. На 31 проверке изолированное предложение для x86 и ASan совпало по 211 запросам капсулы, состоянию позы, решениям о связи и допуску контроллера. По шесть отказов без публикации результата. Ответы мира контролируемые. Полный Think и настоящий владелец движения ещё не проверены. Рабочий код и кандидат E0471 не изменены. E0338 сохранён, E0462 остановлен на maps/pathfinder:1338 до MAIN.

Данные состояния 6 не устанавливают причину повторного перехода курсантов. Проверка полного сценария Pathfinder пока ожидает поддержки метода на этапе подготовки карты.

**0471/E0473. Значение damageYaw из предыстории стека влияет на выбор клипа в исходном death.** [E0473](evidence/iteration-0471/README.md)

Родитель 7f6193890980221b0cfb7cd75d712007ec55a30d. Исполнены 22 участка двух скомпилированных анимационных сценариев и 19 чтений через исходные ENGINE и GAME. При rand = 25 угол 180 вместо 0 изменил выбранную ссылку. В pain обнаружены два источника запуска PlayHitAnimation. Это отдельный механизм, причина повторного prone остаётся открытой. На каждом из трёх режимов VM порта проверено десять сессий R203, включая шесть предусмотренных отказов. Вывод x86 совпал с ASan. Нет изменений рабочего кода или кандидата E0471. Сохранены E0338 и остановка E0462 на maps/pathfinder:1338 до MAIN.

Вызов chessSpecialDeath в 1423 находится в комментарии. Внешнее упоминание в других просмотренных GSC не найдено. В 2262, 2034 и 2037 есть настоящие вызовы цепочки windowGuyAutomaticDeath с ожиданием 25 секунд и отменой по death перед 2009. Требуется полноценная поддержка метода на этапе подготовки всего модуля.

**0470/E0472. В исходном GAME повтор уведомления pain и повтор выбора сценария возможны без нового запуска потока.** [E0472](evidence/iteration-0470/README.md)

Родитель b5f8297bd9b32163e70ed398ab5171d03e030d0b. В семи опытах ENGINE и GAME выполнены 22 входа в диспетчер, 16 выборов и шесть запусков синтетических функций через штатные слоты. В одном опыте пять уведомлений pain соответствовали одному запуску. При выходе 7 возобновление 2 вернуло замену на 4, возобновление 4 оставило стек без замены. Восемь обработок очереди и 18 вызовов сверены с Cod1ActorStateConsume на записях оригинала. Потребитель VM через R216 в каждом режиме завершил четыре сессии и получил четыре ожидаемых отказа на неподтверждённых полях. Вывод x86 и ASan совпал. Исходники кандидата E0471 и его GAME сохранены. Выбора в карте нет, E0462 остановлен на maps/pathfinder:1338 до MAIN. Естественная загрузка E0338 сохранена.

**0469/E0471. При совпадении точки с позицией Actor значения damageDir и damageYaw в исходном GAME зависят от предыдущих записей в стек.** [E0471](evidence/iteration-0469/README.md)

Родитель 45af5a43bdba489b14630182f4ab23b82b782a36. В совместном опыте ENGINE и GAME проверены 15 случаев, 17 вызовов и 59 чтений полей. При одинаковых параметрах четыре выравнивания стека дали углы 0, 90, 45, 45. В отдельном кандидате на E0470 сумма, место, события, очередь и векторы сущности обрабатываются отдельно. Чтения двух недостоверных полей закрыты. Это остаётся расхождением с оригиналом. На режим VM десять сессий, семь сопоставленных исходов, 19 частичных возвратов. Вывод x86 совпал с ASan, GAME 60 единиц и ABI 85/61 прошли проверку. Выбора в карте нет. Сохранены остановка E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 и прежние активные src и tools.

**0468/E0470. Условия приёма DoDamage теперь принадлежат нативной записи Actor и текущему GAME.** [E0470](evidence/iteration-0468/README.md)

Родитель 4d64c55c333b31a8f7f04d7357e078e316446d58. Инициализатор GAME устанавливает +129 и флаги +134. Переменная 20298CAC идентифицирована как g_reloading. В кандидате убраны внешние acquire/current и проверка унаследованного takedamage. В исходном GAME сняты 22 трассы, 12 случаев Actor сопоставлены с каждым режимом VM. По 36 сессий на режим, включая семь штатных ранних возвратов без события и 19 отказов. Вывод x86 совпал с ASan, GAME 60 единиц и ABI 85/61 прошли проверку. Отдельный кандидат на E0469, выбора на карте нет. Сохранены остановка E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 и прежние активные src и tools.

**0467/E0469. Обработчик Actor после уведомления сам обновляет очередь и поля.** [E0469](evidence/iteration-0467/README.md)

Родитель bffcf4d6add7e467bae3a5854fa817c1d26492ba. В исходном GAME сняты 20 трасс. На 16 прямых случаях совпали наблюдаемые состояния и команды. В каждом из трёх режимов VM проверены 32 сессии, девять завершений Actor, одно предотвращение без изменения здоровья и один выход с освобождением записи. Вывод x86 и ASan совпал. GAME 60 единиц и ABI 85/61 прошли проверку. Кандидат на E0468 остаётся отдельным. Внешний допуск пока задаётся на стенде. Сохранены остановка E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 и прежние активные src и tools.

**0466/E0468. Команда DoDamage читает коэффициент из таблицы текущей карты.** [E0468](evidence/iteration-0466/README.md)

Родитель 37a140009a946fba7ffa783beed4409c1df62735. В оригинальном GAME проверены 25 входов загрузчика с настоящим числовым преобразованием. На 19 принятых совпали все 19 ячеек, на шести остальных кандидат не публикует данные. В трёх режимах проверено по 32 сессии. При смене ресурса для команды с числом 12 получены 48 и 30. Вывод x86 и ASan совпал. GAME 60 единиц и ABI 85/61 прошли проверку. Отдельный кандидат на E0467, активации метода в карте нет. Допуск и завершение Actor остаются на стенде. Сохранены остановка E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 и прежние активные src и tools.

**0465/E0467. Отложенное действие принадлежит Actor. Внешний Think и посещения состояния имеют разную кратность.** [E0467](evidence/iteration-0465/README.md)

Родитель 010403027fb653bc8282e96883500f430f5dd57a. В оригинальном GAME при защите состоянием 9 или 11 слово +D0 выставляется даже при здоровье 1. После снятия обоих состояний хвост Think передаёт в общий обработчик текущее здоровье плюс 1. Проверено девять случаев. В шести отдельных трассах с контролируемыми возвратами один внешний Think дал до трёх внутренних посещений и не более одной проверки +D0. Кандидат на E0466 использует действующие записи Actor и Sentient, очередь, allowdeath и запись +D0. Решение для хвоста пока доступно только на чтение. В трёх режимах по 29 сессий, x86 и ASan совпали. GAME 60 единиц и ABI 85/61 прошли проверку. Метод в карте не выбран. Сохраняются остановка подготовки E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 и прежние активные src и tools.

**0464/E0466. DoDamage передаёт событие от действующей команды через VM, Session и GAME на стенде.** [E0466](evidence/iteration-0464/README.md)

Родитель 536b181b3834c27ec2ca5f2cecdfaac2f27f9464. Отдельный кандидат на E0465. В каждом из трёх режимов проверены пять вызовов и 12 отказов. Получатели damage видят 48 и WORLD, порядок 3, 1, 2 и локальное значение 17 совпали с исходным ENGINE. При изменении здоровья после постановки события проверено повторное чтение. Восемь частичных возвратов в четырёх корневых случаях на режим без повторного получения данных Actor. Вывод x86 и ASan совпал. GAME 60 единиц и ABI 85/61 прошли проверку. Право приёма, данные и завершение Actor заданы стендом. Для игры метод ещё не выбран. Сохраняются остановка подготовки E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 и прежние активные src и tools.

**0463/E0465. Исполняющийся отправитель переживает собственный endon. Очередь одной группы зависит от порядка подписки.** [E0465](evidence/iteration-0463/README.md)

Родитель eb4c8ab10a121e8f8001da165100c1f6f0adcd92. В десяти опытах с оригинальным ENGINE, включая семь вызовов настоящего DoDamage из скомпилированного синтетического сценария, проверены отмена и восстановление архива. В исходном порте E0464 собственный endon преждевременно завершал текущий поток. У шести получателей порт выполнял 654321 вместо 246135. Отдельный кандидат на E0464 исправляет обе наблюдаемые ошибки для R237. Одинаковый результат x86 и ASan в трёх режимах, по пять сессий на режим. GAME 60 единиц и ABI 85/61 прошли проверку. Порт проверен через сценарный notify и свободный вход WORLD. Метод в порте ещё не связан. Исходная игровая приёмка остаётся на адресной остановке E0462 maps/pathfinder:1338 до MAIN, естественная загрузка E0338 сохранена. Активные src и tools без изменений.

**0462/E0464. Объект мира у получателя damage и death в свободной Session.** [E0464](evidence/iteration-0462/README.md)

Родитель 2c832989563274b9104b0def2a9d6a30e5aff158. Отдельный кандидат на основе E0462. Захват WORLD сохраняет объект VM у ожидающего потока. Подтверждены порядок выходов, повторная ссылка в том же тике, частичный срез с возвратом, endon, отдельные NONE и ENTITY, смена кэша под контролем стенда и отказ в следующей VM. В обеих конфигурациях x86 и ASan по 21 сессии на каждый из трёх режимов, включая компактный стек с архивами. По 18 отрицательных случаев на режим. Проверки выделений, модуля и карты задаёт стенд. GAME 60 единиц, ABI 85/61 прошёл. Вызов из исполняющегося сценария ещё не подключён. Не повторяли игру. Сохраняются естественная загрузка E0338 и адресная остановка E0462 на maps/pathfinder:1338 до MAIN. Активные src и tools без изменений.

**0461/E0463. DoDamage зависит от перспективного стека Actor и порядка уведомлений.** [E0463](evidence/iteration-0461/README.md)

Родитель 4c9f2d6c7c542db5ecf895b1be6ff181937c838e. На исходном GAME выполнены 50 случаев с 60 передачами уведомлений в контролируемый импорт. У Actor исходное число сначала усекается, затем применяется загруженный коэффициент записи 2. Состояния 9 и 11 при allowdeath=0 могут оставить единицу здоровья. В момент damage изменено здоровье, но ещё видна старая запись Actor. При ранении в двух раздельных посещениях pain возник только в Think состояния 7. У обычного Actor смерть передаётся до обработчика, а у игрока в проверенном случае внутри обработчика. В ENGINE для 14 вариантов проверен лексический порядок выходов waittill. На x86 и ASan сопоставлены 44 расчёта и пять случаев существующего пути E0462. У порта запись Actor опережает уведомление. При пустом направлении возможна потеря событий после изменения здоровья. Служба Session на стенде контролировалась. Расчёт отдельный, подключение, исходный MAIN и естественная приёмка Pathfinder остаются открытыми. Состояние адресной загрузки E0462 на 1338 и естественная загрузка E0338 сохранены. Активные src и tools без изменений.

**0460/E0462. Pathfinder прошёл связывание setHintString и остановился на DoDamage в строке 1338.** [E0462](evidence/iteration-0460/README.md)

Родитель 9d2c3ced4552852e8b9fd78a2fa91ae600957624. В отдельном кандидате на базе E0461 общий метод назначает составной текст trigger_use и Actor. На каждой VM под x86 и ASan проверены шесть операций и восемь отказов. Проверены 32 строки, повтор, очистка и потеря владельца. GAME и CGAME собраны, 93 единицы, 2093 предупреждения, ABI 85/61. В одной адресной загрузке на строке консоли 576 первый отказ сместился с maps/pathfinder 1120 на 1338. GAME наблюдался в процессе, CGAME нет. Подготовка остановлена до ClientBegin и MAIN. Supervisor завершён, входы неизменны. Назначение текста и видимость в игре не подтверждены. Естественная загрузка E0338 сохранена. Активные src и tools без изменений.

**0459/E0461. Новый отказ при подготовке Pathfinder на setHintString, строка 1120.** [E0461](evidence/iteration-0459/README.md)

Родитель 32e2175b50778c1f34a2db1434eba13cc724b2cc. В отдельном кандидате на базе E0460 общий выбор R243 подключает провайдер связей до связывания программы. Обе VM на x86 и ASan выполнили по 99 обновлений script_origin и 99 публикаций игрока при связи с моделью. detach player на тике 99 пробудил один поток и привёл к двум unlink разных получателей. Все 136 строк родителя на VM совпали с E0460. GAME 60 единиц, 2090 предупреждений, ABI 85/61. В одной адресной загрузке вместо отказа linkto на 840 первым стал setHintString на 1120. Оба нужных trigger_use приняты в слоты 287 и 185. prepared=1, ClientBegin, MAIN и фактического linkto на карте пока нет. Supervisor завершён, входы неизменны. E0338 до естественной загрузки Pathfinder сохранён. Активные src и tools не изменены.

**E0337 /0335.** Штатная кнопка pregame восстановила прогноз и выбор оружия. В игровом прогоне завершены цели 1–9, две серии М1, перезарядка, винтовочная и пистолет-пулемётная цели и три гранатных попадания. Штатно взят и установлен заряд. Прогон закончился смертью игрока внутри радиуса заряда. Переходы ещё предстоит подтвердить. [Игровые свидетельства](evidence/iteration-0335/README.md)

**E0336 /0334 — Штатное удаление Фоули и два подбора М1 в Training.** После первого +activate исходный close_door удалил Фоули. GAME приняла запись удаления аллокации 199/228 и продолжила кадры. Второй +activate вызвал got2carbine, реплики Муди завершились. На рубеже серверные снимки после штатного выбора и +attack показывали weapon=0. Цель 5 осталась текущей. Полный Training→us_intro открыт. [Доказательства](evidence/iteration-0334/README.md)

**E0335 /0333 — Первый карабин и остановка часов актёров в Training.** В обоих прогонах прицеливание и штатный +activate вызвали подбор первого карабина. Сценарий зарегистрировал got1carbine, запросил автосохранение и начал следующую реплику Moody. В этом же кадре GAME завершила Session после отказа в NATIVE_COURSE. Цель 5 оставалась текущей. Полный Training→us_intro открыт. [Доказательства](evidence/iteration-0333/README.md)

**E0334 /0332 — Штатное прохождение полосы препятствий Training.** Игрок прошёл трубы и низкую перекладину в приседе, перепрыгнул три барьера, прополз под проволокой и поднялся по лестнице. Цель 4 завершена, цель 5 активна. Moody провёл инструктаж у карабинов. Полный Training→us_intro открыт. [Доказательства](evidence/iteration-0332/README.md)

**E0333 /0331 — Ранний UPDATE_PRONE и продолжение Training.** В обоих профилях Training исходная команда UPDATE_PRONE записала узлы 282 и 284 через общий допуск VM к предыдущей строке. Часы дерева остались у штатного владельца. GAME продолжила выполнение за прежней точкой отказа. За воротами проверено движение до участка труб. Четвёртая цель текущая, полный Training→us_intro открыт. [Доказательства](evidence/iteration-0331/README.md)

**E0332 /0330 — Штатный GetEye Elder→Foley и отдельное открытое чтение ASB.** В обычном и sparse XAnim/DObj профилях штатный Elder→Foley прочитал SourcePose предыдущего тика через допуск E0328. Повторы GetEye вернули побитово тот же XYZ из кэша. Открытое чтение ASB подтверждено отдельно на исходном первом Look Foley. Следующая остановка VM на UPDATE_PRONE/282 после первых трёх целей. Полный Training→us_intro открыт. [Доказательства](evidence/iteration-0330/README.md)

**E0331 /0329 — Две реплики Elder и штатный GetEye к Foley.** В Training обе реплики Elder прошли через штатный поток PCM и завершились через animscript facesound. После второго dialog_done исходный go_gate разбудил Look, дочерняя задача Elder получила GetEye к Foley в открытом кадре VM. Программный выход снял препятствие для функциональной проверки. Полный Training→us_intro и аппаратный звук остаются открыты. [Доказательства](evidence/iteration-0329/README.md)

**E0330 /0328 — Штатное касание start_gate и ожидание реплики Elder.** В двух прогонах Training обычные команды игрока завершили первые две цели. GAME из текущего дерева восстановила start_gate, приняла контакт капсулы и завершила третью цель. Исходная задача go_gate дошла до ожидания dialog_done от Elder. Четвёртая цель активна. Первая реплика Elder не получила подтверждения завершения в опыте с отказом DirectSound. Полный Training→us_intro остаётся открыт. [Доказательства](evidence/iteration-0328/README.md)

**E0298/0296 — latest user Training progress, new deterministic boundary.** Two initializations origins750/16200 fail hosts7750/23200,both logical7000,FLAGGED_ALL164/runanim/Core494. Old4300 progresses; user reports two posters counted. No full Training/us_intro/objective-count proof. Source clock/phase family next. [E0298 / контактный damage и новый runanim frontier](evidence/iteration-0296/README.md)

**E0297/0295 — Training targeted attempt, not completion.** Actual latest GAME native/GSC2000warmup; deadline during client resources before old4300. No new full Training attempt/pass or us_intro evidence. Corrected batch packaged, connected acceptance pending. [E0297 / связанный Look audit и batched acceptance](evidence/iteration-0295/README.md)

**2026-12-10 / E0291 — user Training partial run, NOT fullpass.** Fresh full-build renderer stamp/native Training admission observed; scripted init/voice and VM3800 result1, note4100 progress. Named KNOB_ALL Look2044 refuses at4300; user hears only first speech fragment, nearly same visible stopping location. Later failed0 is after VM shutdown. Objectives/full Training/us_intro transition unaccepted; three save refusals/unsupported FX remain separate. Exact loaded GAME hash absent. [E0291 / lexical outputs and new user frontier](evidence/iteration-0289/README.md)

**0136/E0138:** Training named facial early command repaired in actual Core/general provider components;12control refusals→38candidate cases/config plain/ASan and GAME PASS. [Evidence](evidence/iteration-0136/README.md). Corrected E0137 route to Generic→Locomotion map bank. Exact user3800 call/next frame still TESTING, no fresh game run/fullTraining/us_intro acceptance. Do not mark the mission restored from this result.

**0135 new user latest-DLL Training replay:** SHA3040f487…6b885, remote module hash unverified. Previous lookAtTarget refusal absent, native/current/exclusive3550..3750 PASS; at3800 named Face FLAGGED_RESTART refuses previous3750 selected clock in early phase. Save requests refused because GSC VM/Session is not serialized. No full Training/objective sequence/us_intro acceptance or VPS GUI unblock. Next NCR-200D3. [Diagnostic](evidence/iteration-0135/user-proton-log-diagnostic.json).

**E0107 /0105:** real proposed GAME legacy Training GSCstart950 and15completed native/current/exclusive frames1000..1700 accepted bounded, allinputs immutable/ownchildreaped. [Compatibility/coverage](evidence/iteration-0105/README.md). No objective/input/fullTraining/us_intro/Proton or independent map owner acceptance; selected legacy profile excludes that route. No complete mission checkbox changed; fullattempt69/passnull, technical105/count41/frontier86.

**E0102 /0100 — bounded initial Training native frames accepted.** Actual unchanged source/modules/GL/originalGSCstart950, native/current/exclusive groups1000–1700 each5calls/paused0/failed0. [Receipt](evidence/iteration-0100/game-acceptance.json). This closes the missing first-frame witness, not objectives, input, full Training or us_intro/Proton. No complete mission checkbox changed. Own client reaped, all original assets unchanged; technical100/count36/fullattempt69/passnull, independent graph frontier86 unchanged. Return to independent model-startup reconstruction.

**E0101 /0099 — addressed startup lacks a decisive next-frame receipt.** Actual4modules/GL/GSC start950, prior373 SetAnimKnobAll error absent; no recorded next source instruction/first native completion before owned300s deadline. [Receipt](evidence/iteration-0099/game-acceptance.json). Do not mark the call, Training, goals/input/us_intro accepted or diagnose a hang from silence. Next existing frame-profile observer with600s budget; no unchanged scenario repeat. Fullattempt69/passnull, independent graph frontier86 unchanged; technical99/count35.

**E0099 /0097 — addressed Training passes GetTagAngles194.** Оригинальный GSC/real4modules/software GL; новый frontier SetAnimKnobAll at animscripts/look.gsc:373/8427. [Receipt](evidence/iteration-0097/game-acceptance.json). Это не full Training, цели/input/us_intro или приёмка всех native методов. Owned client reaped, original archives/runtime immutable; technical97/count33/fullattempt69/passnull. Следующий NCR-200D — этот конкретный новый native call; independent graph frontier86 unchanged.

**E0098 /0096 — real Training startup now passes GetEye185.** [Receipt](evidence/iteration-0096/game-acceptance.json). Actual original GSC starts950 and reaches GetTagAngles194/8325 at host1000/phase1; next typed tag branch refuses. This is source-correlated progress, not goals, input, full natural Training or us_intro. Existing software Mesa/full modules verified; owned watchdog reaped/all original inputs unchanged. Next shared tag-origin/angles read capability. Technical96/count32/full attempt69/passnull; independent native spawnTurret path remains separate.

**E0097 /0095 — head/cache restoration, no new game attempt.** [Receipts](evidence/iteration-0095/README.md). Prepared real head queries and same-tick eye caching now match qualified native behavior, with resource/ownership components and GAME compile PASS. First cold pre-animation GetEye preparation remains unchanged; no Training objective/pass/us_intro acceptance or startup unblock inferred. Technical95/cadence31/full attempt69/passnull; next explicit phase-owned read then changed-path replay. Independent native spawnTurret graph separate.

**E0096 /0094 — GetEye architectural diagnosis, no new game run.** [Results](evidence/iteration-0094/README.md). Current Training frontier remains E0095 pose preparation. Actual callback-valid component reproduces it; original DLL proves head-bone/per-tick eye cache differs from current TAG_EYE getter. Fix pending NCR-200B2; no objective, natural Training or us_intro pass inferred. Full attempt69/passnull/cadence30; native independent spawnTurret path unchanged.

**E0095 /0093 — current-build Training startup observed, not completion.** [Receipts](evidence/iteration-0093/README.md). Loaded actual E0094 GAME and paired modules via direct spmap in disconnected Windows session/software GL, original resources immutable. GSC start950ms; passes old Look parameter refusal, then GetEye185/phase1 at1000 fails pose preparation. Observer captures generic/face950, selected scripted owner199/2. No input/goals/full Training/us_intro acceptance. E0071 menu/input not retested/fixed; direct startup now proved independently of it. Next original pre-animation read contract; native independent spawnTurret graph remains a separate path.

**E0094 /0092 — Training reported failure corrected on actual components, replay pending.** Log phase1/current VM precedes actor preparation; original Target changes only parameters. Bounded GAME fix preserves that phase order and all clocks;28control/56candidate/8original helper cases/GAME build PASS. [Results](evidence/iteration-0092/README.md). No actual new user/VPS game replay or full Training/us_intro acceptance yet. A2 targeted startup replay next; E0071 input remains unchanged.

**Пользовательская проверка в ходе0091:** Windows-сборка запущена напрямую в среде, названной пользователем Proton; PowerShell отсутствует. [Диагностический результат](evidence/iteration-0091/user-proton-log-diagnostic.json): OpenGL/OpenAL/Training и два GSC start750/37500ms наблюдаются, затем в обоих случаях отказ lookAtTarget с generic core463. В текущем source это ActorFaceClockSelected && stage.tick!=now, точные значения/первое расхождение ещё не записаны. Это новый адресный actor/face-clock блокер, не ошибка запуска из-за отсутствия PowerShell. Хеши пользовательских модулей не предоставлены; полное Training/us_intro не подтверждено и VPS E0071 не снят.

**Следующая первоочередная задача NCR-200A:** воспроизвести реальный generic/face-clock порядок через существующие компоненты, найти исходную фазу и исправить последовательность с сохранением ownership/reentry/clock guards. Не удалять проверку и не считать причиной Proton/ARM/SMP без опыта. Текущий отдельный registration prototype сохранён; его B2B2 independent startup interval остаётся в очереди перед current tags/pose/selector.

**E0071 /0069 — ранний полный Training заблокирован до карты.** Source9de/new GAME b0fc был только staged: оба sequential menu cases (новые и прежние CGAME/UI) не отреагировали на New Game/Return, GAME не наблюдался loaded. Никаких новых целей, загрузки миссии или перехода не принято; E0065 first3 — отдельная историческая bounded приёмка. Fullpass=null, due BLOCKED; не повторять неизменный scenario без исправления. Независимая архитектура продолжается. [Результат](evidence/iteration-0069/README.md).

E0066 / итерация0064: первый original trial проверил prototype stance payload `85da6bc4…42e7201`. Integer camera `(4280 -4615 -30):-82` после M2 `gocrouch` дала Z−50, после M2 `goprone` Z−79; следующий plain `gostand` оставил Z−79. После M1 со штатным `+gostand` наблюдался визуальный подъём, но numeric after sample не снят. Общий plain-stand selector отклонён; это не доказательство отсутствия регистрации команды. Fixed v2 оставляет M2 crouch↔prone и одиночный M1 `+gostand` для штатного подъёма/прыжка. Проверки source/default (31) и 7 refusal PASS; полный live v2, jump и port R241 trace остаются TESTING. [Доказательства](evidence/iteration-0064/README.md).

Одновременные rendered original-v2 и port-v1 совпали с WGC timeouts обоих; после закрытия порта original capture восстановился, причинная связь не установлена. Последовательный port-v2 дошёл до menu/loading, GSCstarted750ms и дневника, но собственный 360s deadline истёк во время последнего diary input. Posture/jump/R241 captures не получены. Все 4 game processes reaped, immutable pins PASS; RDP1500s самостоятельно завершился за 1501.392s, exit0/reap/jobclose. Production CoD src0fe, ENGINE e406fbfc…8b7f7, 3DLL и original GSC не менялись; CoD build не выполнялся, T launcher остаётся отдельным tooling.

Первые три задачи из E0065 сохраняют прежнюю приёмку и в E0066 не переигрывались. Полный Training, original parity и performance не приняты. Далее — последовательный fresh port со `stance-trace`: реальный прыжок, R241 start acknowledgement/stop и валидная пара trace, устойчивые posture checkpoints; затем original-v2 при наличии времени окна. Cheats и игровые settings не менялись.

E0065 / итерация0063: в одном новом port-прогоне естественно выполнены первые три задачи Training с неизменёнными GSC/VM. Numeric-only checkpoint chain: command576/index1/state3 → command577/index2/state4, цель `[4051,-4636,-70]`; обычные ON/OFF movement действия дали command832/index2/state3 → command834/index3/state4, цель `[4479,-3434,-50]`; нормальный подход к воротам дал command1570/index3/state3 → command1572/index4/state4, цель `[4772,-5868,-60]`. Это три конкретных игровых продвижения, не приёмка всей миссии. Оригинал в E0065 не запускался. [Доказательства](evidence/iteration-0063/README.md).

Пять табличек пройдены zero-scroll mouse-look запросами `sky.scroll(x,y,scrollX=0,scrollY=0)` без MOUSE1 в API request. Контрольный запрос изменил yaw−82→−65 при неизменных camera XYZ4283,−4612,−30; forward markers во время этого жеста отсутствовали. Внутренние physical-button/attack состояния не измерялись. Полный Training, prone/jump/weapon, save-load, услышанное аудио, original parity и performance не приняты. Production CoD/original GSC не менялись; opt-in actuator не исправляет keyboard scan path. Далее — общие jump/posture controls и естественная полоса препятствий; в fresh процессе повторять первые gates только для доступа, не повторять smoke-приёмку.

E0064 / итерация0062: в двух новых нормальных Training-прогонах original/port проверен только опциональный общий controls-actuator `--test-mouse-controls`. Fixed private CFG исполняется штатным `+exec`: wheelup печатает ON и вручную защёлкивает `+forward`, wheeldown явно делает `-forward`, MOUSE3 запрашивает `viewpos`, MOUSE2 через `vstr` переключает `+scores/-scores`. В обоих процессах реальные MOUSE2 действия открыли и закрыли Mission Objectives. [Доказательства](evidence/iteration-0062/README.md).

Integer camera `viewpos`: original `(4281 -4616 -30):-82` → ON `(4346 -4852 -27):-82`; port `(4283 -4612 -30):-82` → ON `(4346 -4852 -27):-82`. После явного OFF и трёх look drags dx300 оба дали два одинаковых отсчёта `(4346 -4852 -27):179`. Это доказательство тестового actuator и остановки камеры, не body/server coordinates, physical hold, автоматический release при focus loss или исправленный keyboard input; OFF обязателен. Первую задачу в E0064 намеренно не завершали; отдельная приёмка five-sign задачи E0063 ниже сохраняется. Полный Training, исходный live parity, услышанное аудио и performance не принимаются. Production CoD/original GSC и mouse-capture source checkpoint948386ad/ENGINE e406fbfc…8b7f7 не менялись; T launcher публикуется отдельным tool-only commit без src merge.

E0063 / итерация0061: в новом port Training-прогоне реальные Sky mouse drags по пяти табличкам завершили первую look-at задачу. Numeric-only checkpoint `objectives-look-006.json`: native epoch1, GSCstarted750ms, command766/index1/state3(done), затем command767/index2/state4(current). Это фактическое продвижение исходного неизменённого GSC после игровых действий, не приёмка по одной загрузке. [Доказательства](evidence/iteration-0061/README.md).

OSK UIA-click W увёл фокус из собственной fixture, W receipt0: отказ ограничен этим способом доставки, не всей OSK/клавиатурой. OSK закрыта штатно, W fixture300s/exit0. Mouse-capture test branch948386ad и ENGINE e406fbfc…8b7f7 остаются изолированными; production CoD и original GSC не менялись. Полный Training, остальные задачи/lifecycle/save-load/переход, услышанное аудио, original live parity и performance не приняты. Scan-preserving keyboard input для следующей movement target остаётся открытым.

E0062 / итерация0060, parent `3aa25ad4a7b0877c4d982e8baaeb6e5db0e0abc4`: оригинал и порт прошли настоящий путь NewGame → Regular → дневник → Training3D; наблюдались Foley, указатели и HUD. В порте приняты native profile `training`, graph199nodes/2234links, actor prefix10placed/10returned и начало GSC на800ms. Нормальное закрытие дневника дало `g_playerstart1 → cg_norender0 → g_playerstart0`. Отдельный отказ placement spawn156 сохранился; он не остановил startup и остаётся нерешённым.

Это bounded loading/init acceptance, не прохождение Training: задачи, полный actor lifecycle, диалоги, save/load и переход не закрыты. Автосохранение оригинала129953→30032B не является парной save-приёмкой. Оригинальная камера уже изменила pitch после UI-жеста, поэтому pristine-camera/pixel parity не заявляется. Порт использовал прежние3DLL и отдельный E0060 testEXE `e406fbfc…8b7f7`; production src0fe и client branch948386ad не менялись, merge не выполнялся. Все game pins/reap PASS, localRDP1500s завершился самостоятельно, без logoff. [Доказательства](evidence/iteration-0060/README.md).

Одно W-нажатие в каждой игре не дало явного перемещения: результат INCONCLUSIVE. Новый собственный W-only fixture подтвердил Sky VK87/scancode0; текущий MapKey порта переводит scan0 в key0. Следующий шаг — проверить scan-preserving ввод через штатную Windows OSK и тот же fixture, без production VK fallback, затем продолжить mouse-only objective с пятью указателями. Приёмка зависит от завершения вступления и последующей случайной цели движения; menu/audio/lifetime нейтральные тесты повторять не требуется.

E0061/0059: bounded localRDP lifetime60..7200/default180 implemented and actual240s trial PASS (freshSky counter210 at225.688s; selfexit241.3196s/jobclose/reap, no userlogoff). Legacy180/225 and privacy/session guards retained. Helper-only change; server0fe and client948386ad unchanged, no new CoD/Training/speed grant. Next longer paired original/port input and Training checkpoints. [Evidence](evidence/iteration-0059/README.md).

E0060/0058: user-authorized separate client-test [948386ad](https://github.com/QuistBit/CODPORT-SP/commit/948386ad057908868f8ffc695abd0283ed21c415) compiled one ENGINE TU/LINK0diagnostics. Actual capture/clientclip and relative drags drove UI0,0→200,150→429,222 and NewGame skill dialog. Focus-loss/reacquire413samples and nativeAPI4checks PASS. Combined temporary test path only; original input parity, Training/campaign and performance remain open. Server0fe unchanged/no merge. Next boundedRDP lifetime then paired original/port Training checkpoints. [Evidence](evidence/iteration-0058/README.md).

E0059/0057: qualified read-only UI418samples, catcher2/DCmatches/menu37; post-NewGame cursor0,0, late305,0, no item focus/transition. Both journal queues REFUSED truncated, no absence proof. Existing Win32 capture/recenter gates need live diagnosis. Explicit user authorizes separate temporary test branch `test/native-window-mouse-capture` at ae049dd; no integration/campaign/speed grant. [Evidence](evidence/iteration-0057/README.md).

E0058/iteration0056: measured actual owned-window mousemask1→0/48.831ms and F8VK119/scancode0/14.808ms. Port source uses scan bits, index0→key0; original semantics unknown. Native UI DLL path/hash confirmed; simple centerclick didnotactivate menu. Next live engine/UI dispatch/focus/cursor witness, no blindclick or production workaround. Src0fe unchanged, no campaign/inputreplay/performance grant. [Evidence](evidence/iteration-0056/README.md).

E0057/iteration0055: ordinary local headlessRDP maintained existing session2, actual Sky frames and original menu/Miles worked without externalRDP; real CABLE PCM remained available after disconnect. Native job/privacy guards8cases PASS, all production/resource pins unchanged. One quickNewGame click had no transition; rawRDP exporter0BMP remains UNVERIFIED. No Training/campaign/input/performance grant. [Evidence](evidence/iteration-0055/README.md).

E0056/iteration0054: signed VB-CABLE installed/Started, actual retail menu and Miles sound init observed under active RDP/Remote Audio. After parent disconnect, WinMM0/capture0x80070057 remain; persistent desktop/audio acceptance withheld. VDD signed package only inspected; loopback TCP and disabled child-session API preflight accepted, no new RDP session created. Next bounded documented child-session/framebuffer/server-audio trial; no production client/renderer changes or gameplay/speed grant. [Evidence](evidence/iteration-0054/README.md).

E0055: новыхmissiongrants нет. OriginalrendererInit finished withdocumentedexplicitMesa2005profile, thenaudiofatal(0outputdevices); noacceptedmenu/map/Trainingtransition. PriorE0051Training visualscopeunchanged.

E0054: новых campaign checklist grants нет. PortMesa mainmenu наблюдалось, но levelне запускался; retail passedGLfeatures thencrashed beforemenu. Training сохраняет только E0051boundedvisual load, Training→us_intro UNVERIFIED.

E0053: новых campaign checklist grants нет. Original не прошёл GLfeatures доmenu; port input/capture blocked by disconnected display. Training остаётся только bounded E0051 visual load, Training→us_intro UNVERIFIED.

Итерация0050 / E0052, source parent `ac040d6976a21f0e5a161455aca7eb6d6a22317c`, производственный src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` без изменений. Эталон — локальная Steam Call of Duty Single Player; оригинальные ресурсы только читаются, их содержимое не публикуется.

Этот реестр покрывает33 оригинальные SP BSP-карты:26 игровых, включая Training,6 брифингов и credits. Для каждой карты ниже отдельный список приёмки. Порядок32 основных карт подтверждён31 статической ссылкой missionSuccess/changelevel между root GSC; это метаданные исходников, а не пройденная кампания. Дополнительная credits указана отдельно: переход Berlin→credits данным методом не установлен. Условные и developer-альтернативы сохранены в [машинном реестре](evidence/iteration-0050/campaign-order.json), не выдаются за основной выполненный маршрут. Прежняя перепись E0038 повторно не выполнялась: использованы её хеши и ZIP metadata; новые данные — только упорядоченные переходы.

Текущая приёмка E0062 охватывает настоящий путь меню/Regular/дневник до3D Training у оригинала и порта, а в порте — фактический старт исходного Training GSC на800ms. Исторический E0051 остаётся отдельным visual smoke. Полное исполнение оригинальных GSC, жизненный цикл всех актёров, задачи, события и исходные численные результаты ещё не доказаны. **Training→us_intro на текущей VPS-сборке NOT VERIFIED.** [Текущие доказательства](evidence/iteration-0060/README.md).

Исторические прохождения на других ревизиях/устройствах сохраняются в [NATIVE_ACTOR_RUNTIME](../NATIVE_ACTOR_RUNTIME.md) и [NATIVE_CLIENT_RUNTIME](../NATIVE_CLIENT_RUNTIME.md); они не автоматически закрывают этот новый регрессионный реестр. Для приёмки указывать SHA, четыре module hashes, retail identity, профиль, маршрут ввода, контрольные снимки и логи. Карта не считается восстановленной по одной загрузке. Save и load проверяются раздельно; переход включает начало следующей карты и фактическую работу её GSC/клиента.

Пункты без отметки означают UNVERIFIED, а не отсутствие функции. Для брифингов и credits применимость игровых задач, боевых актёров и пользовательских сохранений сначала устанавливается на оригинале; неприменимость подтверждать эталоном, не закрывать автоматически. Pathfinder здесь — имя карты кампании; чтение метаданных и наблюдение разрешены, защищённая реализация Pathfinder и оригинальные ресурсы не изменяются.

Следующая практическая проверка — scan-preserving ввод через штатную Windows OSK и собственный W fixture, затем mouse-only objective с пятью указателями и дальнейшее Training с естественным переходом в us_intro. Далее расширять маршрут в оригинальном порядке; диагностические запуски иных карт не считаются прохождением предшествующих миссий.

| № | Карта | Тип | Следующий основной этап | Текущая приёмка |
|---:|---|---|---|---|
| 1 | `training` | Игровая | `us_intro` | E0062 loading/init; E0065 port objectives1–3 done3→objective4 current4; остальное UNVERIFIED |
| 2 | `us_intro` | Брифинг | `pathfinder` | UNVERIFIED |
| 3 | `pathfinder` | Игровая | `burnville` | UNVERIFIED |
| 4 | `burnville` | Игровая | `dawnville` | UNVERIFIED |
| 5 | `dawnville` | Игровая | `carride` | UNVERIFIED |
| 6 | `carride` | Игровая | `brecourt` | UNVERIFIED |
| 7 | `brecourt` | Игровая | `us_mid` | UNVERIFIED |
| 8 | `us_mid` | Брифинг | `chateau` | UNVERIFIED |
| 9 | `chateau` | Игровая | `powcamp` | UNVERIFIED |
| 10 | `powcamp` | Игровая | `uk_6ab` | UNVERIFIED |
| 11 | `uk_6ab` | Брифинг | `pegasusnight` | UNVERIFIED |
| 12 | `pegasusnight` | Игровая | `pegasusday` | UNVERIFIED |
| 13 | `pegasusday` | Игровая | `uk_sas` | UNVERIFIED |
| 14 | `uk_sas` | Брифинг | `dam` | UNVERIFIED |
| 15 | `dam` | Игровая | `truckride` | UNVERIFIED |
| 16 | `truckride` | Игровая | `airfield` | UNVERIFIED |
| 17 | `airfield` | Игровая | `ship` | UNVERIFIED |
| 18 | `ship` | Игровая | `ru_stalingrad` | UNVERIFIED |
| 19 | `ru_stalingrad` | Брифинг | `stalingrad` | UNVERIFIED |
| 20 | `stalingrad` | Игровая | `redsquare` | UNVERIFIED |
| 21 | `redsquare` | Игровая | `trainstation` | UNVERIFIED |
| 22 | `trainstation` | Игровая | `sewer` | UNVERIFIED |
| 23 | `sewer` | Игровая | `pavlov` | UNVERIFIED |
| 24 | `pavlov` | Игровая | `factory` | UNVERIFIED |
| 25 | `factory` | Игровая | `railyard` | UNVERIFIED |
| 26 | `railyard` | Игровая | `tankdrivecountry` | UNVERIFIED |
| 27 | `tankdrivecountry` | Игровая | `tankdrivetown` | UNVERIFIED |
| 28 | `tankdrivetown` | Игровая | `allied_start` | UNVERIFIED |
| 29 | `allied_start` | Брифинг | `hurtgen` | UNVERIFIED |
| 30 | `hurtgen` | Игровая | `rocket` | UNVERIFIED |
| 31 | `rocket` | Игровая | `berlin` | UNVERIFIED |
| 32 | `berlin` | Игровая | Не установлен / финал | UNVERIFIED |
| — | `credits` | Дополнительная credits | Не установлен / финал | UNVERIFIED |

## 01. training

Ожидаемый следующий этап: `us_intro`; статический источник maps/training.gsc:763. Runtime переход UNVERIFIED.

- [x] Загрузка карты: E0062 original/port NewGame→Regular→дневник→Training3D/Foley/HUD; bounded scope.
- [x] Инициализация оригинального Training GSC: E0062 native profile, graph199/2234 и startup на800ms; полное последующее исполнение не принято.
- [x] Только первая five-sign look-at задача в порте: E0063 реальные mouse drags, index1/state3 и index2/state4; original live parity не проверена.
- [x] Только задачи2 и3 в порте: E0065 normal movement/gate progression, index2/state3 и index3/state3; задача4 лишь current4.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `us_intro` и начало следующего сценария.

Переход **Training→us_intro NOT VERIFIED** для этого VPS-прогона; видимые актёры не закрывают общий lifecycle и native Actor readiness.

## 02. us_intro

Ожидаемый следующий этап: `pathfinder`; статический источник maps/us_intro.gsc:165. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `pathfinder` и начало следующего сценария.

## 03. pathfinder

Ожидаемый следующий этап: `burnville`; статический источник maps/pathfinder.gsc:353. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `burnville` и начало следующего сценария.

## 04. burnville

Ожидаемый следующий этап: `dawnville`; статический источник maps/burnville.gsc:198, maps/burnville.gsc:1035. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `dawnville` и начало следующего сценария.

## 05. dawnville

Ожидаемый следующий этап: `carride`; статический источник maps/dawnville.gsc:3834. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `carride` и начало следующего сценария.

## 06. carride

Ожидаемый следующий этап: `brecourt`; статический источник maps/carride.gsc:1639. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `brecourt` и начало следующего сценария.

## 07. brecourt

Ожидаемый следующий этап: `us_mid`; статический источник maps/brecourt.gsc:358. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `us_mid` и начало следующего сценария.

## 08. us_mid

Ожидаемый следующий этап: `chateau`; статический источник maps/us_mid.gsc:92. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `chateau` и начало следующего сценария.

## 09. chateau

Ожидаемый следующий этап: `powcamp`; статический источник maps/chateau.gsc:1467. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `powcamp` и начало следующего сценария.

## 10. powcamp

Ожидаемый следующий этап: `uk_6ab`; статический источник maps/powcamp.gsc:215. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `uk_6ab` и начало следующего сценария.

## 11. uk_6ab

Ожидаемый следующий этап: `pegasusnight`; статический источник maps/uk_6ab.gsc:121. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `pegasusnight` и начало следующего сценария.

## 12. pegasusnight

Ожидаемый следующий этап: `pegasusday`; статический источник maps/pegasusnight.gsc:1381. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `pegasusday` и начало следующего сценария.

## 13. pegasusday

Ожидаемый следующий этап: `uk_sas`; статический источник maps/pegasusday.gsc:3185. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `uk_sas` и начало следующего сценария.

## 14. uk_sas

Ожидаемый следующий этап: `dam`; статический источник maps/uk_SAS.gsc:133. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `dam` и начало следующего сценария.

## 15. dam

Ожидаемый следующий этап: `truckride`; статический источник maps/dam.gsc:180. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `truckride` и начало следующего сценария.

## 16. truckride

Ожидаемый следующий этап: `airfield`; статический источник maps/truckride.gsc:775. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `airfield` и начало следующего сценария.

## 17. airfield

Ожидаемый следующий этап: `ship`; статический источник maps/airfield.gsc:398. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `ship` и начало следующего сценария.

## 18. ship

Ожидаемый следующий этап: `ru_stalingrad`; статический источник maps/ship.gsc:706. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `ru_stalingrad` и начало следующего сценария.

## 19. ru_stalingrad

Ожидаемый следующий этап: `stalingrad`; статический источник maps/ru_stalingrad.gsc:153. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `stalingrad` и начало следующего сценария.

## 20. stalingrad

Ожидаемый следующий этап: `redsquare`; статический источник maps/stalingrad.gsc:1206. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `redsquare` и начало следующего сценария.

## 21. redsquare

Ожидаемый следующий этап: `trainstation`; статический источник maps/redsquare.gsc:1919. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `trainstation` и начало следующего сценария.

## 22. trainstation

Ожидаемый следующий этап: `sewer`; статический источник maps/trainstation.gsc:47. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `sewer` и начало следующего сценария.

## 23. sewer

Ожидаемый следующий этап: `pavlov`; статический источник maps/sewer.gsc:80. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `pavlov` и начало следующего сценария.

## 24. pavlov

Ожидаемый следующий этап: `factory`; статический источник maps/pavlov.gsc:2266. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `factory` и начало следующего сценария.

## 25. factory

Ожидаемый следующий этап: `railyard`; статический источник maps/factory.gsc:105. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `railyard` и начало следующего сценария.

## 26. railyard

Ожидаемый следующий этап: `tankdrivecountry`; статический источник maps/railyard.gsc:205. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `tankdrivecountry` и начало следующего сценария.

## 27. tankdrivecountry

Ожидаемый следующий этап: `tankdrivetown`; статический источник maps/tankdrivecountry.gsc:119. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `tankdrivetown` и начало следующего сценария.

## 28. tankdrivetown

Ожидаемый следующий этап: `allied_start`; статический источник maps/tankdrivetown.gsc:326. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `allied_start` и начало следующего сценария.

## 29. allied_start

Ожидаемый следующий этап: `hurtgen`; статический источник maps/allied_start.gsc:149. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `hurtgen` и начало следующего сценария.

## 30. hurtgen

Ожидаемый следующий этап: `rocket`; статический источник maps/hurtgen.gsc:231. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `rocket` и начало следующего сценария.

## 31. rocket

Ожидаемый следующий этап: `berlin`; статический источник maps/rocket.gsc:279. Runtime переход UNVERIFIED.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Естественный переход в `berlin` и начало следующего сценария.

## 32. berlin

Финальный основной этап. Выход, экран завершения и связь с credits требуют отдельного оригинального наблюдения; next-map edge не установлен.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Оригинальное завершение / выход и следующий экран или карта.

## Дополнительно. credits

Отдельная карта credits присутствует в оригинальной установке; вход в неё после Berlin и выход ещё не установлены эталонным прогоном. Literal-call inventory содержит ссылку credits→training, но её runtime достижимость не доказана.

- [ ] Загрузка карты и соответствие исходному стартовому состоянию.
- [ ] Инициализация и фактическое исполнение оригинальных GSC.
- [ ] Создание, инициализация и удаление необходимых персонажей.
- [ ] Выполнение всех задач и условий успеха.
- [ ] Работа триггеров и пространственных условий.
- [ ] Порядок игровых событий и сценарных последовательностей.
- [ ] Диалоги, звуки и музыка.
- [ ] Анимации, движение и согласование игровых координат.
- [ ] Сохранение состояния в сопоставимой контрольной точке.
- [ ] Загрузка сохранения и продолжение без изменения семантики.
- [ ] Оригинальное завершение / выход и следующий экран или карта.
