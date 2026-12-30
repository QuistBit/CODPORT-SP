# E0026 — production Look64 candidate acceptance

Итерация 0024, NGR-0203. Parent `5b08f2e37e083799553437326b48bf6c88087058`, control src-tree `eae7fc69f713d46159eed88441b5c9c26d36d975`. Эти критерии закреплены до изменения production и запуска измерений.

Гипотеза: native-on same-tick unmounted/non-detached `frame=0 / YAW_LIMITS` может подготовить Look64 в защищённом временном record без плотного Clone. E0025 подтвердил bounded API/writer/lifetime proof; нынешняя итерация должна собрать и проверить точную производственную реализацию. Сохраняются Clone refusal preconditions, full-tree validation, MG/resource/frame guards, оба callbacks и порядок final fence, captured triple ranges, отдельная proposal range, borrowed cleanup и stale importedRevision/follow-up import. Shared/client interfaces и arithmetic kernel не меняются.

Control собирается из фактического исходного production до patch. Candidate — из фактически изменённого production; экспериментальный overlay не выдаётся за candidate source. Сохранить исходные raw hashes, compiler source/includes, команды, build IDs и обратимое соответствие точному E0025 patch. Прежние инструменты E0024/E0025 остаются неизменными.

До timing требуются:

- Actual control/candidate semantic differential E0025: 24 inherited и 32 proposal cases, 31 permitted-API return/order/state cases совпадают, отдельный raw-private-write counterexample остаётся ожидаемым различием. Canonical четыре свежих процесса каждой стороны, quiet и MSVC x86 ASan по одному. Отклонить semantic/source/privacy/cleanup regression.
- Бounded API/writer и pointer-observability ограничения сохраняются. Generation/serial injection не считается полным recreate, resource Build refusal не подтверждает late active-assets path, outer LookInvoke/VM/Session/campaign/full SV tick не принимаются по компоненте.
- Сопоставимые actual-source counted и CPU-quiet benchmark builds с оригинальным ATR2078/пятью clips, одинаковым native-on ready0 YAW_LIMITS workload для 1 и 32 owners. Проверить checksum, полный итоговый state oracle и отдельный follow-up Acquire. В loop прежние 3 snapshot allocations, 2078 validation rows и 2 callbacks; candidate не вызывает Clone и сохраняет storage identity. Счётчики explicit copies не равны physical traffic или CPU attribution.
- Доступные центральные 15 suites/16 runs и прежний SETANIM production regression; actual full four-module build и bounded graph smoke обязательны до окончательной production приёмки.

Производительность: сначала отдельный pilot с N100000 для обеих сторон и обеих cells. Если хотя бы один CPU interval <1 с, сохранить pilot и выбрать больший fixed N отдельной calibration до formal. Formal — восемь пар на cell, чередование A/B и B/A, 32 дочерних процесса для двух cells. Каждый child CPU >=1 с; никаких собственных параллельных компиляций/тяжёлых jobs во время formal. Whole-child CPU/wall/memory включают parsing/setup/prime/request formation/loop/checksum/final oracle/follow-up import/cleanup; PK3 extraction вне child. Сравнение не вычитает unrelated timings.

Главная performance приёмка: в каждой cell медиана парного CPU delta `(candidate/control-1)*100 <= -3%`, candidate CPU меньше control не менее чем в 6 из 8 пар. Peak working set и peak pagefile candidate в каждой cell не выше максимума control+1 MiB. Wall публикуется отдельно, не подменяет CPU; full-tick/original equivalence не заявляется.

Допустимый альтернативный статус ARCHITECTURAL_ONLY заранее ограничен: если speed gate не проходит, но все semantic/source/full-build/integration gates проходят, dense Clone действительно устранён и каждая CPU cell <=+2% при тех же memory limits, можно принять устранение архитектурно избыточной копии без speed claim. Это не переименовывает failed speed gate в ускорение. При превышении no-regression/memory limits либо любом нарушении семантики сохранить candidate evidence, отклонить production candidate и восстановить только два собственных production файла к проверенному control.

После принятия — source commit, тестовый архив с настоящим опубликованным SHA, SHA256 модулей/архива, конфигурацией, параметрами +set и перечнем игровых проверок; коммерческие ресурсы не включаются. Не оставлять некомпилируемый production. Следующий шаг выбирается из фактического результата, расписание сохраняется при наличии доступных задач.
