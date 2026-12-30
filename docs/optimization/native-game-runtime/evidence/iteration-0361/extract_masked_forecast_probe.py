from pathlib import Path

root=Path(__file__).parent
repo=Path.cwd()
evidence=repo/"docs/optimization/native-game-runtime/evidence"
previous=evidence/"iteration-0360"
src=root/"candidate-src/src"

def write(name,text):
    (root/name).write_text(text,encoding="utf-8",newline="\n")

def splice(data,old,new):
    assert data.count(old)==1,old
    return data.replace(old,new,1)

script=(previous/"extract_paired_location_probe.py").read_text(encoding="utf-8")
exec(compile(script,str(previous/"extract_paired_location_probe.py"),"exec"))
text=(root/"location_engine_probe.c").read_text(encoding="utf-8")
text=splice(text,'#include "location_engine_cases.inc"',
    '#include "location_engine_cases.inc"\n#include "location_medium_cases.inc"')
text=splice(text,'        locationGameCases();','        locationGameCases();\n        pointMediumCases();')
write("location_engine_probe.c",text)
write("location_engine_cases.inc",(previous/"location_engine_cases.inc").read_text(encoding="utf-8"))

text=(previous/"location_game_probe.c").read_text(encoding="utf-8")
text=splice(text,'#include "candidate-src/src/game/g_cod1_native_grenade_ray.inc"',
    '#include "candidate-src/src/game/g_cod1_native_grenade_ray.inc"\n'
    '#include "candidate-src/src/game/g_cod1_native_grenade_forecast.inc"')
text=splice(text,'int trap_PointContents(const vec3_t at,int pass) {',
    'static int ObservePointContents(const vec3_t at,int pass) {')
text=splice(text,'static int QDECL observe(int op,...) {',
    '''static int forecastFixture;
static void ForecastReply(const cod1LocationTraceRequest_t *,cod1LocationTraceResult_t *);

static int QDECL observe(int op,...) {''')
text=splice(text,'    assert(op==G_COD1_LOCATION_TRACE);\n    va_start(args,op);',
    '''    va_start(args,op);
    if (op==G_COD1_LOCATION_POINT) {
        const cod1LocationPointRequest_t *point=va_arg(args,const cod1LocationPointRequest_t *);
        uint32_t *contents=va_arg(args,uint32_t *);
        va_end(args);
        assert(point->version==1 && point->bytes==28 && point->mask==CONTENTS_WATER);
        *contents=(uint32_t)ObservePointContents(point->point,point->passEntity);
        return COD1_SPATIAL_OK;
    }
    assert(op==G_COD1_LOCATION_TRACE);''')
text=splice(text,'    if (mode==SIGNED_PART || mode==MALFORMED_PART) {',
    '    if (forecastFixture) ForecastReply(request,out);\n    if (mode==SIGNED_PART || mode==MALFORMED_PART) {')
text=splice(text,'int main(void) {',
    '#include "location_forecast_cases.inc"\n\nint main(int argc,char **argv) {')
text=splice(text,'    syscall=observe;',
    '    syscall=observe;\n    if (argc==2) { ForecastTestFile(argv[1]); return 0; }')
text=splice(text,'    puts("PASS GAME flight and forecast producer cases=14',
    '    ForecastFailure();\n    puts("PASS GAME forecast owner late refusal cases=1");\n'
    '    puts("PASS GAME flight and forecast producer cases=14')
write("location_game_probe.c",text)
part("game/bg_misc.c","void BG_EvaluateTrajectoryDelta(","/*\n============\nBG_GetMarkDir",
    "location_trajectory.inc",True)
abi=(previous/"location_abi_probe.c").read_text(encoding="utf-8")
abi=abi.replace("COD1_LOCATION_API,60,112,0","COD1_LOCATION_API,60,112,28")
abi=abi.replace("COD1_LOCATION_API,59,112,0","COD1_LOCATION_API,59,112,28")
abi=abi.replace("COD1_LOCATION_API,60,111,0","COD1_LOCATION_API,60,111,28")
abi=splice(abi,"    assert(!systemCalls && FreeLibrary(dll));",
    "    assert(vm(GAME_COD1_LOCATION_TRACE_API,COD1_LOCATION_API,60,112,27,0,0)==-1);\n"
    "    assert(vm(GAME_COD1_LOCATION_TRACE_API,0x4c540101,60,112,0,0,0)==-1);\n"
    "    assert(!systemCalls && FreeLibrary(dll));")
abi=abi.replace("result=112 calls=%u","result=112 point=28 calls=%u")
write("location_abi_probe.c",abi)
