from pathlib import Path


root=Path(__file__).parent
repo=Path.cwd()
evidence=repo/"docs/optimization/native-game-runtime/evidence/iteration-0359"
src=root/"candidate-src/src"
base=(evidence/"extract_location_probe.py").read_text(encoding="utf-8")
exec(compile(base,str(evidence/"extract_location_probe.py"),"exec"))
text=(evidence/"location_probe.c").read_text(encoding="utf-8").replace("SV_COD1_LOCATION_","COD1_LOCATION_")
text=text.replace('#include "server.h"','#include "server.h"\n#include "../qcommon/vm_local.h"')
text=text.replace('#include "location_query.inc"','#include "location_query.inc"\n#include "candidate-src/src/server/sv_cod1_location_game.inc"')
text=text.replace('#include "resource_location_cases.inc"','#include "resource_location_cases.inc"\n#include "location_engine_cases.inc"')
text=text.replace('const int n=fullCases();','const int n=fullCases();\n        locationGameCases();')
(root/"location_engine_probe.c").write_text(text,encoding="utf-8",newline="\n")
(root/"resource_location_cases.inc").write_bytes((evidence/"resource_location_cases.inc").read_bytes())

def part(path,start,end,name,append=False):
    data=(src/path).read_bytes().replace(b"\r\n",b"\n")
    first=data.index(start.encode())
    with (root/name).open("ab" if append else "wb") as target:
        target.write(data[first:data.index(end.encode(),first)])

part("server/sv_game.c","    case G_COD1_LOCATION_TRACE:","    case G_COD1_DOBJ_PHYSICAL_POSE:","location_dispatch.inc")
part("game/g_syscalls.c","static int cod1LocationImportSupport;","int trap_Cod1DObjPhysicalPose(","location_import.inc")
part("game/bg_misc.c","static int BG_Cod1YawSample(","/*\n================\nBG_EvaluateTrajectoryDelta","location_trajectory.inc")
part("game/g_cod1_native_grenade.inc","enum { COD1_GRENADE_TRACE_MASK","typedef struct {","grenade_ray_support.inc")
part("game/g_cod1_native_grenade.inc","static int NativeGrenadeOverlap(","static int NativeGrenadeClientCurrent(",
     "grenade_ray_support.inc",True)
part("game/q_math.c","vec_t VectorNormalize2(","void _VectorMA(","location_vector.inc",True)
part("game/q_math.c","vec_t VectorLength(","vec_t VectorLengthSquared(","location_vector.inc",True)
