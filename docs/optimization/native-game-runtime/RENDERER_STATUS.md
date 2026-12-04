# Renderer — состояние восстановления

E0062 / итерация0060: в настоящих original/port menu→Regular→дневник прогонах наблюдались Training3D, Foley, указатели и HUD; в оригинале также mouse look. Порт использовал прежние3DLL и отдельный E0060 testEXE, production src0fe/renderer не менялись, client948386ad не интегрирован. Оригинальная камера изменила pitch после UI-жеста: кадры не являются pristine-camera или pixel-parity парой. Приватные checkpoint JPEG и их хеши перечислены в [доказательствах](evidence/iteration-0060/README.md); коммерческие ресурсы и исходные GSC не публикуются.

Оба owned game процесса завершены/reaped со всеми pins PASS, native localRDP1500s selfexit0/jobclose/reap. Whole-process нагрузки и длительности различаются; A/B, GAME speedup и аппаратная renderer performance не заявляются. Scope принятия — фактическое отображение начального Training, не материалы/освещение/анимации всей кампании. Дальше — mouse-only objective с пятью указателями при зафиксированных camera/view и фазе вступления, параллельно scan-preserving input через штатную Windows OSK и собственный W fixture. Повтор menu/audio/lifetime нейтральных тестов не требуется.

E0057/iteration0055: ordinary local headlessRDP maintained existing session2, actual Sky frames and original menu/Miles worked without externalRDP; real CABLE PCM remained available after disconnect. Native job/privacy guards8cases PASS, all production/resource pins unchanged. One quickNewGame click had no transition; rawRDP exporter0BMP remains UNVERIFIED. No Training/campaign/input/performance grant. [Evidence](evidence/iteration-0055/README.md).

E0056/iteration0054: signed VB-CABLE installed/Started, actual retail menu and Miles sound init observed under active RDP/Remote Audio. After parent disconnect, WinMM0/capture0x80070057 remain; persistent desktop/audio acceptance withheld. VDD signed package only inspected; loopback TCP and disabled child-session API preflight accepted, no new RDP session created. Next bounded documented child-session/framebuffer/server-audio trial; no production client/renderer changes or gameplay/speed grant. [Evidence](evidence/iteration-0054/README.md).

**E0055 /0053 update.** Own debugdump captured AV/context, notthepriornondebugCPPtype; knownGL_EXTENSIONS spanreaches writableboundary. Evidence-based explicit childMesa year2005 profile leaves GL4.6/requiredchecks active and permits normaloriginal rendererInit/shadersfinish; nextMiles waveOutOpen failure with0outputdevices andWTSDisconnected. Noaudio/display/OSbypass, nooriginalmenu/gamegrant. Production0fe unchanged. [Evidence](evidence/iteration-0053/README.md).

**E0054 /0052 update.** Пара app-local PE32MesaDLL проверена поarchive/PE/imports и фактическимloadedhashes. Bothoriginal/port reached llvmpipeOpenGL4.6; original thenE06D7363 beforemenu, throwingcallerunknown. Portmainmenu capturedafterforegroundactivation; Down/clicks didnottransition, no reliableinput/gameplay grant. WTSActive/capture succeeded thistrial. Production0fe unchanged, no systemdriver/source/Steam/GSC changes. [Results](evidence/iteration-0052/README.md).

**E0053 /0051 update.** Child-only Steam directory PATH снял Failed to find Steam; actual Steam.dll hash+unchanged inputs подтверждены. Retail system GDI Generic1.1 rejected required graphics features доmenu. Current display session WTSDisconnected, screenshots CreateForMonitor0x80070057; новых визуальных/input checkpoints нет. Source0fe unchanged. [Evidence](evidence/iteration-0051/README.md).

E0052 /итерация0050, production src-tree `0fe962e5eb7495f8727f177ddc42b0a228895658` неизменён. E0051 подтвердил существующий программный путь: Microsoft GDI Generic/OpenGL1.1, системный x86 opengl32.dll,640×480, главное меню и меняющаяся Training3D. [Driver/module hashes и +set](evidence/iteration-0049/README.md). Software renderer не потребовал production изменений или Mesa. Это функциональный smoke, не visual parity всей игры и не аппаратный benchmark.

Renderer production changes вести в отдельной собственной branch/worktree с base SHA и интеграционным контрактом; не менять параллельную клиентскую ветку. DObj/CGAME/ENGINE общие интерфейсы требуют отдельного интеграционного этапа. Существующие LOD/culling/skinning исследования и кандидаты в [NATIVE_CLIENT_RUNTIME](../NATIVE_CLIENT_RUNTIME.md) / [renderer evidence](../evidence/native-client-runtime/renderer/README.md) сохраняются. В частности статические bounds уже имели pose counterexamples; не возвращаться к этой замене без новых оснований.

| Подсистема | Существующая точка | Состояние / требуемое доказательство |
|---|---|---|
| Frontend/backend | `src/renderer/tr_cmds.c` RE_BeginFrame/RE_EndFrame, tr_backend.c | PARTIAL: есть тракт, original order/ownership не принят полностью |
| XModel/XSurface | `tr_cod1_native.h`, cod1_native_source14.h | PARTIAL: loaders/renderers есть; весь campaign set и exact format parity открыты |
| DObj rendering | `tr_main.c` R_AddCod1ActorSurfaces, cod1_actor_assembly14.h | PARTIAL: общие pose/owner контракты сохранять; current owner и complete models проверить |
| CPU-skinning | cod1_native_anim_eval.h, existing renderer evidence | PARTIAL: архивные component результаты не равны campaign acceptance |
| LOD | существующий original selector audit | PARTIAL: per-part selection, thresholds и shadows требуют integration |
| Visibility/culling | existing pose/frustum counterexamples | PARTIAL: static box alone не достаточна; проверять крайние позы/составные модели |
| Materials/textures | tr_image.c, material loaders | UNVERIFIED полного сравнения оригинала |
| Lighting/lightmaps | существующий world renderer | UNVERIFIED matching checkpoints, gamma и lightmap modes |
| Shadows | existing frontend/backend | UNVERIFIED original behavior и LOD transitions |
| Particles/smoke/effects | существующие CoD EFX paths | PARTIAL: E0051 assets loaded; сообщения о неподдерживаемых flags не считать корректностью эффектов |
| Viewweapon | CG/render interface | UNVERIFIED model/pose/material/FOV behavior |
| Aspect ratios |640×480 smoke only | UNVERIFIED4:3 parity,16:9 и21:9 |
| Geometry copies/conversions | ранее сохранённые renderer experiments | OPEN: выбирать по actual total cost, не переносить component gain на всю игру |

- [ ] Одинаковые original/port checkpoints с camera/view/FOV/viewport/gamma/settings pins.
- [ ] Проверка движущихся актёров, clipping/culling/LOD и animation→world motion.
- [ ] Оружие первого лица, дым/частицы/освещение/тени.
- [ ]4:3,16:9,21:9; UI/world отдельно.
- [ ] Сборка/регрессии при source change; аппаратная производительность отдельно на устройстве пользователя.

Следующий P0 шаг — scan-preserving input и первые Training objectives с сопоставимыми camera/view checkpoints. Не требовать GPU для функциональных испытаний и не использовать software FPS как blocker всей серверной работы.
