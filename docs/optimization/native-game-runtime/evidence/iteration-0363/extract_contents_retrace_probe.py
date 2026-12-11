"""Exercise the actual GAME and ENGINE ends of the exact-slot retrace."""
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
repo=Path.cwd()
evidence=repo/"docs/optimization/native-game-runtime/evidence"
previous=evidence/"iteration-0362"
extract=previous/"extract_forecast_cache_probe.py"
exec(compile(extract.read_text(encoding="utf-8"),str(extract),"exec"),{"__file__":str(__file__)})

def rewrite(name,replacements,source=None):
    to=stage/name
    text=(source or to).read_text(encoding="utf-8")
    for old,new,count in replacements:
        assert text.count(old)==count,(name,old,text.count(old))
        text=text.replace(old,new)
    to.write_text(text,encoding="utf-8",newline="\n")

shutil.copyfile(previous/"forecast_cache_cases.inc",stage/"forecast_cache_cases.inc")
rewrite("location_engine_cases.inc",[
    ("3,3,0,0}};","3,3,0,0},ENTITYNUM_NONE};",1),
])
rewrite("location_engine_probe.c",[
    ("sizeof(priorities),out)","sizeof(priorities),ENTITYNUM_NONE,out)",1),
    ('#include "location_medium_cases.inc"','#include "location_medium_cases.inc"\n#include "contents_retrace_engine.inc"',1),
    ("        pointMediumCases();","        pointMediumCases();\n        suppressEngineCases();",1),
])

candidate=stage/"candidate-src/src/game/g_missile.c"
real=candidate.read_text(encoding="utf-8")
support=real[real.index("static GscEntityRef noGrenadeBounce"):real.index("/* GAME 24B98")]
(stage/"grenade_suppress_support.inc").write_text(support,encoding="utf-8",newline="\n")

rewrite("location_game_probe.c",[
    ('#include "candidate-src/src/game/g_cod1_native_grenade_ray.inc"',
     '#include "grenade_suppress_support.inc"\nstatic int NativeGrenadeRegistered(const GscEntityRef *);\n'
     '#include "candidate-src/src/game/g_cod1_native_grenade_ray.inc"',1),
    ("CACHE_REENTER, CACHE_REPLACE };","CACHE_REENTER, CACHE_REPLACE, CONTENTS_RETRY, CONTENTS_REFUSE, "
     "CONTENTS_REPLACE, CONTENTS_CHANGED, CONTENTS_OWNER_CHANGED };",1),
    ("static GscEntityRef live;","static GscEntityRef live,targetRef;",1),
    ("    return ref && ref->epoch==live.epoch && ref->slot==live.slot && ref->generation==live.generation;",
     """    const GscEntityRef *current;
    if (!ref || !ref->epoch || (ref->slot!=live.slot && ref->slot!=targetRef.slot))
        return 0;
    current=ref->slot==live.slot ? &live : &targetRef;
    return ref->epoch==current->epoch && ref->generation==current->generation;
}
int G_Cod1EntityCapture(const gentity_t *entity,GscEntityRef *out) {
    if (entity==g_entities+targetRef.slot && targetRef.epoch) {
        *out=targetRef;
        return 1;
    }
    return 0;""",1),
    ("request->bytes==60 && request->version==1","request->bytes==64 && request->version==COD1_LOCATION_TRACE_VERSION",1),
    ("    return mode==REFUSE_TRACE ? COD1_SPATIAL_UNAVAILABLE : COD1_SPATIAL_OK;",
     """    if (mode>=CONTENTS_RETRY) {
        assert(request->suppressedEntity==SLOT+1 && !g_entities[SLOT+1].r.contents);
        if (mode==CONTENTS_REPLACE) ++targetRef.generation;
        if (mode==CONTENTS_REPLACE || mode==CONTENTS_CHANGED)
            g_entities[SLOT+1].r.contents=0x8000;
        if (mode==CONTENTS_OWNER_CHANGED) ++live.generation;
    } else {
        assert(request->suppressedEntity==ENTITYNUM_NONE);
    }
    return mode==REFUSE_TRACE || mode==CONTENTS_REFUSE ? COD1_SPATIAL_UNAVAILABLE : COD1_SPATIAL_OK;""",1),
    ('#include "forecast_cache_cases.inc"','#include "forecast_cache_cases.inc"\n#include "contents_retrace_game.inc"',1),
    ("    if (argc==2) {","    if (argc==2 && !strcmp(argv[1],\"--contents\")) {\n"
     "        contentsRetryCases();\n        return 0;\n    }\n    if (argc==2) {",1),
])
abi=(stage/"location_abi_probe.c").read_text(encoding="utf-8")
abi=abi.replace("==60","==64").replace("location request=60","location request=64")
abi=abi.replace("COD1_LOCATION_API,60,","COD1_LOCATION_API,64,").replace("COD1_LOCATION_API,59,","COD1_LOCATION_API,63,")
abi=abi.replace("0x4c540101,60,112,0","0x4c540102,60,112,28")
(stage/"location_abi_probe.c").write_text(abi,encoding="utf-8",newline="\n")
