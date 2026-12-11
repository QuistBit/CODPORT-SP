"""Build the live-bounce witness with actual GAME math and spatial imports."""
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
game=stage/"candidate-src/src/game"
evidence=Path.cwd()/"docs/optimization/native-game-runtime/evidence/iteration-0364"
extract=evidence/"extract_grenade_move_probe.py"
exec(compile(extract.read_text(encoding="utf-8"),str(extract),"exec"),{"__file__":str(__file__)})
shutil.copyfile(evidence/"native_grenade_move_cases.inc",stage/"native_grenade_move_cases.inc")


def function(text,name):
    start=text.index(name)
    end=text.index("\n}\n",start)+3
    return text[start:end]


math=(game/"q_math.c").read_text(encoding="utf-8")
utils=(game/"g_utils.c").read_text(encoding="utf-8")
bodies=[function(math,name) for name in (
    "void vectoangles(", "void ProjectPointOnPlane(", "float   AngleSubtract(", "void AngleVectors(")]
bodies+=[function(utils,name) for name in ("void G_SetOrigin(", "void G_SetAngle(")]
(stage/"bounce_dependencies.inc").write_text("\n".join(bodies),encoding="utf-8",newline="\n")
p=stage/"location_game_probe.c"
text=p.read_text(encoding="utf-8")


def replace(old,new):
    global text
    assert text.count(old)==1,old
    text=text.replace(old,new,1)


replace('#include "candidate-src/src/game/g_cod1_native_grenade_move.inc"',
        '#include "candidate-src/src/game/g_cod1_native_grenade_move.inc"\n'
        '#include "bg_cod1_grenade_math.h"\n#include "bounce_dependencies.inc"\n'
        '#include "candidate-src/src/game/g_cod1_native_grenade_bounce.inc"')
replace('static int water,mode,moveWitness;', 'static int water,mode,moveWitness,bounceControl;\n'
        'static unsigned bounceDraws;\nstatic const GscEntityRef *nestedTarget;\n'
        'static const cod1LocationTraceResult_t *nestedHit;')
replace('    if (mode==RETIRE_ON_MEDIUM) ++live.generation;',
        '''    if (mode==RETIRE_ON_MEDIUM) ++live.generation;
    if (bounceControl==3) ++level.previousTime;
    if (bounceControl==4) {
        cod1NativeGrenadeBounce_t nested;
        cod1NativeGrenadeMove_t move;
        cod1NativeGrenadeForecast_t forecast;
        assert(G_Cod1NativeGrenadeMove(&live,G_Cod1NativeGrenadePublishWater,NULL,&move)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
        assert(!G_Cod1NativeGrenadeCachedForecast(&live,&forecast));
        assert(!G_Cod1NativeGrenadeBounce(&live,nestedHit,nestedTarget,&nested));
    }''')
replace('#include "native_grenade_move_cases.inc"',
        '#include "native_grenade_move_cases.inc"\n#include "native_bounce_cases.inc"')
replace('    syscall=observe;',
        '    syscall=observe;\n    if (argc==2 && !strcmp(argv[1],"--bounce")) {\n'
        '        BounceTest();\n        return 0;\n    }')
p.write_text(text,encoding="utf-8",newline="\n")
