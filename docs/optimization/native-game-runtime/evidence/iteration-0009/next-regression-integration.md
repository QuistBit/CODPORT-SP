# Следующая итерация: original-resource suites в центральном runner

Это интеграция уже принятых проверок E0010 из
[original-resources.json](../iteration-0008/original-resources.json), а не новое
исследование того же witness. Ресурсы Steam доступны; новый fixture не нужен.

Минимальная проверяемая часть P6:

- Добавить явный `--main` (каталог с PK3) в `tools/tests/run_native_game_runtime.py`
  и отдельно именованные `dobj-bone-witness` / `dobj-group-provider` suites.
  Существующий default без assets сохранить. Явно запрошенный resource suite
  при отсутствии PK3 должен завершаться отказом, а не silent skip/PASS.
- Переиспользовать `run_dobj_bone_query_test.extract`: compressed archived
  witness, его SHA-256, восемь model/parts с hashes из receipt. Group source
  имеет `--names` для списка 84 stock clips; VFS selection и clip hashes уже
  сохранены в E0010. Исходные коммерческие bytes держать во временном каталоге,
  удаляемом finally. Центральный retained directory хранит compiler deps,
  команды, EXE, stdout/stderr и resource metadata.
- При необходимости добавить отдельный `cwd` в `measure`, сохраняя log directory
  отдельно. EXE запускать абсолютным путём; extract/compile делать до measured
  functional run. CPU/wall продолжат относиться к прямому child.
- Bone C main запускается именно с `--witness`; неизвестный аргумент может
  оставить только synthetic checks с exit 0. Поэтому приёмка требует и
  оригинального Training tick/104 bones witness marker. Group приёмка требует
  сообщения о трёх providers, 8 poses × 104 bones и 84 stock clips, а также
  существующих bitwise/phase checks. Exit 0 сам по себе недостаточен.
- Проверить explicit missing-input refusal, полный report обоих suites,
  compiler/runtime/input provenance и прежний набор без `--main`. ASan
  применять существующим способом, не заявляя этим full GAME acceptance.

Производственные GAME/ENGINE, оригинальные GSC и клиентские интерфейсы эта
часть не изменяет. После неё продолжить P1/NGR-0104 на реальных входах,
сохраняя ограничение fixtures и запрет повтора отклонённого E0007 без новых
доказательств.
