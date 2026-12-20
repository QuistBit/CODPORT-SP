# CODPORT-SP E0691 · Pathfinder · Windows x86

[Скачать ZIP, 28 МБ](https://raw.githubusercontent.com/QuistBit/CODPORT-SP/refs/heads/downloads/e0691-pathfinder-x86/download/CODPORT-SP-E0691-Pathfinder-x86.zip)

Проверяемая сборка из прогона route74d. Нужна установленная Call of Duty (2003) для ПК. Игровые архивы в комплект не входят. Распакуйте ZIP и перетащите папку игры на `Pathfinder.cmd`. Если видеодрайвер не поддерживает запуск, используйте `Pathfinder-CPU.cmd`.

После выстрела первого противника возможна остановка при обновлении позы. Прохождение карты и сохранения пока не подтверждены. Подробности и управление приведены в README-RU.txt.

В [исходниках E0691](https://github.com/QuistBit/CODPORT-SP/tree/72a3dd6459cc65ee829a3def29f2528e11b1bc4c) для этой версии используется профиль `python tools/build_windows.py --campaign --output <NEW_DIR>`. В исполняемых модулях этого прогона дополнительно включена диагностика пересечений и вывода модели. [Лицензия движка](../COPYING.txt) приложена. Для программного OpenGL использованы [библиотеки Mesa x86 26.3.1](https://github.com/pal1000/mesa-dist-win/releases/tag/26.3.1).

SHA-256 `72190a11937fbc2b0b89cf078d449297e83b748fe2a06627fd0fd5eb18dda91e`
