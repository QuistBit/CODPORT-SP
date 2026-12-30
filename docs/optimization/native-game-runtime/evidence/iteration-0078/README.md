# E0080 / итерация0078 — actual ENGINE API и world object

Принят конкретный исследовательский результат P1/B4C2V: впервые в этой серии получена **реальная**, не authored, таблица script API оригинального ENGINE вместе с его распакованным runtime-образом. Установлены тела entity-number push, integer push и notify, а также VM object lookup/create и 8-byte stack growth. Производственный код не менялся.

Parent `d995473b7a84e28bee45bf768722009dc52ba1ed`; src-tree `730f35a0cce5e837a270740c46b93f67ce4e0d9e` неизменен. [Проверенные метаданные](original-world-object-contract.json) содержат source/original/tool/image/closed-function hashes и пределы проверки. Сами образы, code bytes, инструкции, raw logs и ресурсы остаются приватными.

## Почему потребовался адресный запуск

GAME и его world-source2046/trigger caller уже закреплены E0074–75. E0040 ранее установил command13 и102-DWORD binder, но диск CoDSP.exe упакован: реальные тела ENGINE в нём недоступны. Bootstrap при ориентации был кратко перечитан до обнаружения сохранённого E0040 результата; это не объявляется новым исследованием/новой приёмкой. Дальше использован готовый binder contract, закрытые caller/backend/filter не декодировались повторно.

Сохранённого decoded ENGINE на VPS не оказалось. Однократно запущен оригинал через существующий bounded launcher в свежей приватной копии с16PK3 и уже принятой Steam/Mesa конфигурацией. Конкретный вопрос — actual import addresses и original VM world representation, не повтор меню/Training. Private command delta: `+set dedicated 1 +spmap training`; original CFG/GSC/бинарники не изменялись. Это не готовый headless режим: фактически загружались GUI/CGAME/Mesa, и headless приёмка не заявляется. Ввод, CUA и новая RDP-сессия не использовались.

Read-only observer связан с собственным Popen handle, PID/creation/image и actual preferred GAME base0x20000000. После естественной установки102pointers он прочитал таблицу и только main ENGINE image (21393408B); heap/stack и сторонние процессы не читались. Таблица совпала до/после snapshot, identity повторно проверена. Private PE derivative меняет только section raw offsets/sizes для dumpbin; процесс и original disk bytes не патчились. Capture завершён через8.820s после создания процесса.

**Ограничение запуска:** оригинал самостоятельно вышел с кодом1 через71.304s, причина не установлена. Supervisor reaped own child,16original PK3/module inputs/Steam/Mesa hashes unchanged. Stdin у запуска был закрыт: попытка completion stop через stdin не прошла; дополнительный identity-guarded stop уже не открыл завершившийся процесс, внешнего TerminateProcess не было. Это не успешное игровое испытание. Код/таблица были прочитаны до выхода; их статические выводы не зависят от дальнейшего gameplay. Не повторять запуск ради выяснения exit1, пока это не нужно конкретной приёмке/новых данных.

## Установленная граница

Названия ниже — аналитические роли, не найденные экспортируемые символы.

| GAME slot / API index | Actual ENGINE target | Подтверждённое поведение |
|---|---|---|
| 0x200e998c /21 |0x0046a630 | Принимает entity number и class number; lookup/create VM object, затем Value tag7 +16-bit object ID и parent reference count increment |
| 0x200e997c /17 |0x0046a580 | Push integer bits с Value tag5 |
| 0x200e9a98 /88 |0x00468640 | Existing-object lookup, current top/count×8 argument window, internal notify0x00467f50, reference cleanup |

`0x0045fd60..0x0045fe16` использует class root и key `(entity_number−0x800000)&0xffffff`; для world2046/class0 получается0x8007fe. При заполненной cache возвращает её VM object ID. Uncached path выделяет **VM object**, записывает entity number в16-bit поле и metadata `(class<<8)|0x6d`. Это выделение VM объекта, а не фиктивная allocation/generation нативного reserved gentity. В этом span нет отдельной ветки world2046.

Независимо от cache path entity-number push всегда публикует **обычный object-reference Value tag7**, не новый world Value tag. Native source tag E0079 остаётся внутренним переносчиком GAME identity; прямое объявление нового retail V_WORLD на его основании отклонено. Полный object-pool/field/lifetime контракт всё ещё нужен для корректного порта.

`0x0045fd00..0x0045fd57` — lookup существующей class/entity записи без создания, используется notify. Stack helper `0x00468f50..0x0046908c` продвигает top на8 и увеличивает count после очистки предыдущих временных аргументов. Notify ставит sentinel tag6 в base, вызывает внутренний primitive, восстанавливает tag и освобождает arguments. Это подтверждает окно/cleanup; **логический порядок привязки GSC waittill outputs не принят**, поскольку внутренний0x00467f50/VM continuation не закрыт.

## Верификация и пределы

Шесть закрытых функций: raw runtime span hashes, code identity между original memory image и decoder-only PE, instruction boundaries/last RET/direct branches проверены. Три switch tables по7entries прочитаны как data и ведут внутрь соответствующих закрытых функций. API indices вычислены от принятого E0040 base, actual102-DWORD data закреплены hash и before/after equality. GAME/original ENGINE/tool hashes совпали с ранее принятыми inputs. Это статическая проверка конкретных spans и ручного вывода, не полная формальная CFG/VM проверка. Individual ENGINE helpers не вызывались authored oracle.

Cached world object internal type, class-map teardown/retirement, поля/повторное создание сущностей и логический notify argument order остаются открыты. Внешний world/NONE payload порта по-прежнему undefined, source E0079 не расширен. Бездоказательная generation, новый retail world tag, no-op или blanket busy bypass не введены. Нет full magicbullet/trigger/save/campaign/visual/numeric parity или ускорения.

Компиляция/старые suites/A-B не повторялись: production dependency не менялась. Сохранены E0079 source/binary proof и GAME SHA`4054c37e5bb71f1a9dd950fd4840a169c126c76f088b8464329cb44979008bbc`. CPU200.125s/wall71.304s/memory — whole original startup/software-rendered process, не стоимость GAME тика и не hardware performance.

Technical78/count14. Full Training70–72 остаётся overdue/BLOCKED E0071, attempt69/passnull. Этот адресный original capture не заменяет полную попытку/успех и не добавляет production integration change.

## Следующий конкретный шаг

Материальная недоступность ENGINE для B4B2 изменилась: actual API index4 теперь разрешён в **GetFloat-shaped target0x00469e10**, bytes уже есть в приватном image. Тело в E0080 не декодировалось, numeric coercion/FP/error semantics не приняты. Вернуть приоритет этому обработчику как блокеру E0048 integer randomfloat/GSC graph: закрыть только его body/необходимые error/type helpers на сохранённом image, затем реализовать подтверждённую семантику с реальным VM/Session потребителем и достаточными компонентами. Это новые данные, не повтор unchanged refusal audit. Не запускать ещё один original capture/preflight, пока существующего image хватает.

B4C2V world object factory/type boundary сохраняется как DONE bounded finding; map retirement и notify continuation остаются IN_PROGRESS. Master/Pathfinder/GSC/client/renderer/20Гц не менялись, ветки не объединялись, original payloads не публикуются.
