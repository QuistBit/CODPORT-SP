"""Extract production spatial queries and lifetime checks for the engine fixture."""
from pathlib import Path

work=Path(__file__).parent
source=work/"candidate-src/src"
parts=[
    ("server/sv_world.c","/* World mutations during","static void SV_Cod1SpatialClearScene(","location_owner.inc"),
    ("server/sv_world.c","typedef struct worldSector_s", "\n\n/*\n===============\nSV_SectorList_f","location_sector.inc"),
    ("server/sv_cod1_spatial.inc","typedef struct {","\nint SV_Cod1SpatialArea(","location_area.inc"),
    ("server/sv_cod1_spatial.inc","/* Exact native two-pass","static int CS_TargetTrace(","location_filter.inc"),
    ("server/sv_cod1_spatial.inc","static int CS_QueryTrace(","int SV_Cod1SpatialSight(","location_query.inc"),
    ("server/sv_cod1_dobj_query.inc","static int CD_QueryResourcesValid(","int SV_Cod1DObjQuery(","location_resources.inc"),
    ("server/sv_cod1_actor_model_apply.inc","static int CS_ModelLaneCurrent(","/* Pure current-model bounds","location_model.inc"),
    ("game/q_math.c","int VectorCompare(","vec_t VectorNormalize(","location_vector.inc"),
    ("game/q_math.c","void AngleVectors( const vec3_t angles","void PerpendicularVector(","location_angles.inc"),
    ("game/q_math.c","void AnglesToAxis( const vec3_t angles","void AxisClear(","location_axis.inc"),
]
for path,start,end,name in parts:
    data=(source/path).read_bytes().replace(b"\r\n",b"\n")
    first=data.index(start.encode())
    (work/name).write_bytes(data[first:data.index(end.encode(),first)])
