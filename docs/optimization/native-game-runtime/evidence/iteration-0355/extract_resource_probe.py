from pathlib import Path
base=Path(__file__).parent
server=base/"candidate-src/src/server"
segments=(
    ("sv_cod1_dobj.inc","#define CD_BLOB_MAX","static uint64_t cod1DObjEpoch","dobj_resource_production.inc",False),
    ("sv_cod1_dobj.inc","static int CD_String","static int CD_OwnedHull","dobj_resource_production.inc",True),
    ("sv_cod1_dobj.inc","static int CD_AcquireResource","static void SV_Cod1DObjClearScene","dobj_resource_production.inc",True),
    ("sv_cod1_actor_model_apply.inc","static int CAM_Reference","static int CAM_Registration","registered_resource_production.inc",False),
    ("sv_cod1_actor_model_apply.inc","static int CAM_AcquireRegistered","/* A rebuilt/freed topology","registered_resource_production.inc",True),
)
for name,start,end,out,append in segments:
    source=(server/name).read_bytes()
    begin=source.index(start.encode())
    finish=source.index(end.encode(),begin)
    with (base/out).open("ab" if append else "wb") as file:
        file.write(source[begin:finish])
