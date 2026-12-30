"""Build the E0366 movement witness from production GAME bodies."""
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
repo=Path.cwd()
evidence=repo/"docs/optimization/native-game-runtime/evidence"
previous=evidence/"iteration-0363"
extract=previous/"extract_contents_retrace_probe.py"
exec(compile(extract.read_text(encoding="utf-8"),str(extract),"exec"),{"__file__":str(__file__)})

for name in ("contents_retrace_engine.inc","contents_retrace_game.inc"):
    shutil.copyfile(previous/name,stage/name)

game=stage/"candidate-src/src/game"
math=(game/"q_math.c").read_text(encoding="utf-8")
directions=math[math.index("vec3_t bytedirs[NUMVERTEXNORMALS] ="):]
directions=directions[:directions.index("};")+2]+"\n"
directions+=math[math.index("int DirToByte( vec3_t dir )"):math.index("void ByteToDir( int b, vec3_t dir )")]
(stage/"move_direction.inc").write_text(directions,encoding="utf-8",newline="\n")

probe=stage/"location_game_probe.c"
text=probe.read_text(encoding="utf-8")
def splice(old,new):
    global text
    assert text.count(old)==1,old
    text=text.replace(old,new,1)

splice('#include "g_cod1_native_grenade.h"',
       '#include "g_cod1_native_grenade.h"\n#include "bg_cod1_impact.h"\n#include "move_direction.inc"')
splice('#include "candidate-src/src/game/g_cod1_native_grenade_forecast.inc"',
       '#include "candidate-src/src/game/g_cod1_native_grenade_forecast.inc"\n'
       '#include "candidate-src/src/game/g_cod1_native_grenade_move.inc"')
splice("static int water,mode;","static int water,mode,moveWitness;\n"
       "static void MoveObserveMedium(void);\n"
       "static int MoveReply(const cod1LocationTraceRequest_t *,cod1LocationTraceResult_t *);")
splice("    ++worldCalls;","    ++worldCalls;\n    if (moveWitness) MoveObserveMedium();")
splice("    if (forecastFixture) ForecastReply(request,out);",
       "    if (moveWitness) return MoveReply(request,out);\n    if (forecastFixture) ForecastReply(request,out);")
splice('#include "contents_retrace_game.inc"','#include "contents_retrace_game.inc"\n#include "native_grenade_move_cases.inc"')
splice("    syscall=observe;","    syscall=observe;\n    if (argc==2 && !strcmp(argv[1],\"--move\")) {\n"
       "        MoveTest();\n        return 0;\n    }")
probe.write_text(text,encoding="utf-8",newline="\n")
