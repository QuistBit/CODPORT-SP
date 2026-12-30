# E0042 — GetMoveDelta: граница общего допуска

Исследование NGR-0117B4D1 завершено. Производственный код не изменён, GAME/ENGINE не запускались. Простое включение существующего флага R129 не обосновано: обработчик уже существует, но общий Actor-профиль не располагает независимым namespace-допуском.

[Факты и source pins](delta-admission.json) · [Census всех архивов](delta-census.json) · [Независимая сверка lexer](delta-census-crosscheck.json).

Контроль: parent `ac7b9d0a6a82ebc449d5b745267b75c85d546305`, production src-tree `73dc8ae6befdfcec9b1cdab81f223295b60dd173`. Исследованы все16 оригинальных PK3 из Steam Main: 901 GSC members, 809 effective archive keys и83 winning ATR keys. Порядок задаётся `FS_AddGameDirectory`/`FS_PathCmp`: более поздний отсортированный архив перекрывает ранний. `sp_`/`mp_` архивов и неоднозначных одинаковых case/separator keys внутри одного архива нет. Loose/profile overrides и фактическая mounted closure сюда не входят. Хеши16PK3 до/после совпали; оригинальные тексты и бинарные данные не записывались.

В winning GSC найдено11 лексических кандидатов вызова в9 модулях. Независимое исключение строк/комментариев подтвердило тот же набор `(module,line)`; script definitions с именем GetMoveDelta не найдены. Четыре авторских случая проверяют границы лексического extractor. Это не typed compiler binding, выбранная активная closure, число runtime вызовов или профиль частоты.

| Winning module, все из pak5 | Строки | Первый аргумент |
|---|---|---|
| `animscripts/combat.gsc` | 752,789 | Два literal `%stand_shoot_run_back` |
| `animscripts/corner.gsc` | 270 | Dynamic identifier |
| `animscripts/exposedcombat.gsc` | 193 | Dynamic expression |
| `animscripts/melee.gsc` | 251 | Literal `%melee_charge2right` |
| `animscripts/setposemovement.gsc` | 1085 | Dynamic identifier |
| `animscripts/traverse/ladder_down.gsc` | 27 | Dynamic identifier |
| `animscripts/traverse/ladder_up.gsc` | 21,23 | Dynamic identifiers |
| `animscripts/traverse/stairs_down.gsc` | 27 | Dynamic identifier |
| `animscripts/traverse/stairs_up.gsc` | 25 | Dynamic identifier |

Все11 мест имеют предшествующее лексическое объявление `generic_human`. Единственный найденный кандидат со строкой752 находится в `combat.gsc::tryBackPedal`; это уточняет census, но не превращает старую строку console в новый compiler record. Три literal sites используют два имени, оба входят в текущий provider21. Для восьми dynamic arguments значения не установлены; `%` references соседней функции/модуля нельзя считать доказанной GetMoveDelta leaf closure.

Все21 имени из реального `move-delta-resources.h` найдены как уникальные unflagged leaves в winning `generic_human.atr`, и для каждого присутствует winning XAnim. ATR разобран отдельным структурным metadata reader по текущей грамматике. Production catalog/parser/decoder и загрузка GAME bank не исполнялись; наличие файла не доказывает decoder acceptance, численный результат или runtime coverage. В частности, весь возможный dynamic domain не объявляется покрытым21 ресурсом.

Цепочка допуска уже разделена на несколько уровней:

- Program MoveDelta selection выполняется до компиляции и требует `anim_data_selected` плюс `animation_namespace_selected`; descriptor принимает имя только после `move_delta_selected`.
- Session MoveDelta selection требует EMPTY state, текущий immutable namespace, execution extensions и настоящий provider с `query/resource_owner`. Пропагация Program/Runtime уже существует.
- GAME Prepare загружает actual generic_human/21 clips и проверяет реальные epoch, фазу загрузки, catalog leaves, decoder и root flag2. Live query дополнительно требует ready Actor map, неизменные owner/catalog/host time и точный текущий Session/native call origin.

Непосредственный перенос имеющихся callers нарушил бы эти границы:

1. Generic `gsc_session_select_map_animation_namespace` умеет1..8 copied catalogs и сам не требует broad arithmetic, но требует `root_map_enabled` и тот же certificate. Root-map flag влияет на start, а не только на metadata.
2. `gsc_session_start` сохраняет отказ ordinary root-map + admitted Actor bootstrap без composed map Actor capability. У composed map Actor selector обязательна `map_source_float_enabled`, которая намеренно несовместима с новой typed-float32 scalar capability.
3. Старый R211 non-map selector избегает root-map, но фиксирует generic_human и два Training jump catalogs. Его нельзя выдавать за общий namespace для кампании.
4. Широкий `GscMapAnimationNamespace` caller добавляет шесть catalogs, pose/length/developer/quoted-string capabilities и вызывается после map-source-float. Автоматический R129 shortcut ограничен старым Training opening bundle. Эти bundles не подходят для нового общего пути.

Следующая проверяемая часть — NGR-0117B4D2: спроектировать GAME-private независимый selection copied declaration namespace с реальным epoch/current certificate, без установки root-map execution и без broad arithmetic. Можно повторно использовать существующие parser/storage,1..8 descriptor, Program/Runtime namespace identities и R243 provider. Новыми будут узкая Session admission boundary и доказанная совместимость с настоящими Actor declaration/admission/start phases. Старые root-map/composed-Actor guards следует сохранить.

До runtime admission нужны component co-order/currentness/reentry проверки и фактические required-tree metadata выбранной compiler closure: generic_human у11 вызовов не доказывает, что остальной граф не требует других ATR. NGR-0117B4D3 отдельно устанавливает value flow восьми dynamic arguments и необходимый loaded-leaf domain. Нельзя заменять отсутствующие клипы fake IDs/нулевым результатом или создавать MapReady/Actor authority для прохождения теста. После этих частей — bounded original-module/ENGINE проверка и существующие ownership regressions.

Решение: NGR-0117B4D1 DONE в source/lexical scope; B4D2/B4D3 TODO. Handler absence, полная загрузка, игровая семантическая эквивалентность и ускорение этим исследованием не подтверждены.
