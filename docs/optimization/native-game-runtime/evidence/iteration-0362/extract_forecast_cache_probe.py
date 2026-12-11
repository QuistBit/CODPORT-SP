"""Exercise the native forecast owner in the E0363 GAME component."""
from pathlib import Path
import shutil

stage = Path(__file__).resolve().parent
repo = Path.cwd()
previous = repo/"docs/optimization/native-game-runtime/evidence/iteration-0361"
extract = previous/"extract_masked_forecast_probe.py"
script = extract.read_text(encoding="utf-8")
exec(compile(script, str(extract), "exec"), {"__file__":str(__file__)})

name="location_forecast_cases.inc"
cases=(previous/name).read_text(encoding="utf-8").replace("G_Cod1NativeGrenadeForecast(", "NativeGrenadePredict(")
(stage/name).write_text(cases,encoding="utf-8",newline="\n")
shutil.copyfile(previous/"location_medium_cases.inc",stage/"location_medium_cases.inc")

probe = stage/"location_game_probe.c"
text = probe.read_text(encoding="utf-8")

def splice(old, new):
    global text
    assert text.count(old)==1, old
    text=text.replace(old,new,1)

splice("RETIRE_ON_MEDIUM, CHANGE_ON_TRACE, REFUSE_TRACE, SIGNED_WITHOUT_PART };",
       "RETIRE_ON_MEDIUM, CHANGE_ON_TRACE, REFUSE_TRACE, SIGNED_WITHOUT_PART, CACHE_REENTER, CACHE_REPLACE };")
splice("gentity_t g_entities[MAX_GENTITIES];",
       "gentity_t g_entities[MAX_GENTITIES];\ngclient_t g_clients[MAX_CLIENTS];")
splice("void QDECL Com_Error(", """int G_Cod1EntityStorageProtected(const void *p,size_t n) {
    return G_Cod1NativeGrenadeStorageProtected(p,n);
}
void QDECL Com_Error(""")
splice("    if (mode==CHANGE_ON_TRACE) ++g_entities[SLOT].nextthink;",
       """    if (mode==CHANGE_ON_TRACE) ++g_entities[SLOT].nextthink;
    if (traceCalls==1 && mode==CACHE_REENTER) {
        cod1NativeGrenadeForecast_t nested;
        assert(!G_Cod1NativeGrenadeCachedForecast(&live,&nested));
    }
    if (traceCalls==1 && mode==CACHE_REPLACE) {
        cod1NativeGrenadeForecast_t nested;
        ++live.generation;
        g_entities[SLOT].nextthink=level.time+100;
        g_entities[SLOT].s.pos.trBase[0]=62;
        NativeGrenadeRegister(&live);
        assert(G_Cod1NativeGrenadeCachedForecast(&live,&nested) && nested.origin[0]==62);
    }""")
splice('#include "location_forecast_cases.inc"',
       '#include "location_forecast_cases.inc"\n#include "forecast_cache_cases.inc"')
splice("    if (argc==2) { ForecastTestFile(argv[1]); return 0; }",
       """    if (argc==2) {
        if (!strcmp(argv[1],"--cache")) {
            CacheOriginalCases();
            CacheLifecycle();
        } else {
            ForecastTestFile(argv[1]);
        }
        return 0;
    }""")
probe.write_text(text,encoding="utf-8",newline="\n")
