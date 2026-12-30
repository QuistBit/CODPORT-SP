from pathlib import Path
base=Path(__file__).parent
server=base/"candidate-src/src/server"
segments=(
    ("sv_cod1_dobj_query.inc","static int CD_QueryResourcesValid","int SV_Cod1DObjQuery"),
    ("sv_cod1_actor_model_apply.inc","static int CS_ModelLaneCurrent","/* Pure current-model bounds"),
)
with (base/"pose_engine_production.inc").open("wb") as target:
    for source,start,end in segments:
        raw=(server/source).read_bytes()
        first=raw.index(start.encode())
        last=raw.index(end.encode(),first)
        target.write(raw[first:last])
