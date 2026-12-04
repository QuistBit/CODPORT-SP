# E0051 / iteration0049 — software OpenGL visual smoke

Принят ограниченный результат: системный CPU OpenGL рисует меню и настоящую 3D-сцену Training на этом VPS. Автоматизация **PAUSED** по прямому запросу пользователя после проверки; следующий шаг — дождаться корректив.

- Parent: `08343d4acf5a83c37edcd74615cfeed7cc98ca49`; src-tree: `0fe962e5eb7495f8727f177ddc42b0a228895658` неизменён.
- [Наблюдения, driver и пределы](visual-result.json), [план](acceptance-plan.json).
- [Первый процесс](menu-process-report.json), [прямой map процесс](map-process-report.json), [точные4 модуля/config](build-summary.json).
- [Исходный menu supervisor](software_gl_trial.py), [map supervisor](software_gl_map_trial.py). Это сохранённые точные launchers, не центральный тестовый интерфейс; они требуют исходных локальных pinned build/evidence paths и свежего отсутствующего case directory.

Фактически загружен `C:\Windows\SysWOW64\opengl32.dll`, SHA256 `f20e91acf2fa883716d68797139ce62ecb1c37be55d7df2f1ed625d844b053b0`: Microsoft Corporation / GDI Generic /1.1.0. Mesa/LLVM не устанавливались. Runtime/profile изолированы от Steam. После обоих запусков все16PK3 и4 binary copies unchanged. Raw game logs и игровые ресурсы не публикуются, в отчётах только hashes/metadata. Снимки показывались через computer-use skill; commercial screenshot files в репозиторий не добавлялись.

Команда успешного запуска для PowerShell (подставить отдельные runtime/profile пути, содержащие точные четыре модуля сборки; профиль не использовать параллельно):

```powershell
$runtime = 'C:\path\to\isolated-runtime'
$profile = 'C:\path\to\isolated-profile'
$gameInstall = 'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty'
& "$runtime\WolfSP.exe" +set dedicated 0 +set fs_basepath $profile +set fs_homepath $profile +set fs_cdpath $gameInstall +set fs_game main +set vm_game 0 +set vm_cgame 0 +set vm_ui 0 +set logfile 2 +set com_introplayed 1 +set r_allowSoftwareGL 1 +set r_glDriver opengl32 +set r_fullscreen 0 +set r_mode 3 +set r_ignorehwgamma 1 +set r_picmip 2 +set sv_fps 20 +set g_skill 1 +set cg_drawFPS 1 +set r_speeds 1 +spmap training
```

Первый процесс без прямого map command дошёл через меню до загрузки и был остановлен watchdog240с. Это не driver crash. Второй запущен с bound600с; реальная сцена и меняющийся output наблюдались до собственного завершения на398с. Alt+F4 не дал подтверждённого выхода; supervisor завершил только свой pinned PID/creation identity. Exit1 у обоих обусловлен нашим terminate, оба reaped. Финальные reports намеренно сохраняют `visual_acceptance:false`: supervisor не умеет оценивать изображение, отдельная человеческая/agent visual acceptance записана в visual-result.json.

Управлять курсором автоматически пока ненадёжно: пользователь помог пройти меню, desktop/game cursors отличаются. Два кадра подтверждают меняющееся изображение, а не корректность всех анимаций/AI/событий. Headless GAME, полная кампания, native Actor readiness, численное соответствие оригиналу и2мс GAME tick здесь не приняты. sv_fps20/config сохранён; точность wall/simulation clocks не проверялась. Повторных component/ASan builds для изменения только окружения не требовалось; свежая4module PASS сборка и прежние E0050 component результаты сохранены без нового claim.
