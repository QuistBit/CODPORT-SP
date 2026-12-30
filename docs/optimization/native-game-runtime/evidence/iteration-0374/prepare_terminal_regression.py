from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
prior=stage.parent/"iteration-0371"
candidate=stage/"candidate-src"
evidence=Path.cwd()/"docs/optimization/native-game-runtime/evidence"
earlier=evidence/"iteration-0371"
copy=("location_game_probe.c","move_direction.inc","location_import.inc","location_vector.inc",
      "location_trajectory.inc","grenade_ray_support.inc","grenade_suppress_support.inc","bounce_dependencies.inc",
      "location_forecast_cases.inc","forecast_cache_cases.inc","contents_retrace_game.inc","native_grenade_move_cases.inc",
      "native_bounce_cases.inc","native_terminal_cases.inc","terminal_game_event.inc","terminal_client_receive.inc")
for p in copy:
    shutil.copyfile(prior/p,stage/p)
if not (stage/"wire-engine").exists():
    shutil.copytree(prior/"wire-engine",stage/"wire-engine")

probe=stage/"location_game_probe.c"
text=probe.read_text(encoding="utf-8")
text=text.replace('#include "g_cod1_native_grenade.h"',
                  '#include "g_cod1_native_grenade.h"\n#include "g_cod1_actor_grenade.h"')
text=text.replace("static int NativeGrenadeRegistered(const GscEntityRef *);",
                  """int G_Cod1ActorGrenadeBroadcast(const GscEntityRef *ref,int frameTime) {
    (void)ref;(void)frameTime;assert(0);return 0;
}
static int NativeGrenadeRegistered(const GscEntityRef *);""")
probe.write_text(text,encoding="utf-8",newline="\n")

actor=(candidate/"src/game/gsc_host/g_cod1_actor_grenade.inc").read_text(encoding="utf-8")
bodies=actor[actor.index("static int ActorGrenadeObserverCurrent("):]
for name in ("G_Cod1ActorGrenadeClearObserved","G_Cod1ActorGrenadeHasBounceObservers"):
    bodies=bodies.replace(name,"Test"+name)
(stage/"terminal_actor_observer.inc").write_text(bodies,encoding="utf-8",newline="\n")
