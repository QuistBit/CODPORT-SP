"""Replay render_test shader and compass clocks with x86 MSVC and no GL context."""
import argparse
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
CG = "src/cgame/"
TR = "src/renderer/"
OVER = "tools/source-revisions/campaign/src/cgame/"


def source(changes=None):
    def read(rel):
        return changes[rel] if changes and rel in changes else (ROOT / rel).read_text("utf-8")

    def function(text, signature):
        start = text.index(signature)
        return text[start:text.index("\n}", start)+2]

    def span(text, begin, end):
        start = text.index(begin)
        return text[start:text.index(end, start)]

    rtc = read(OVER + "cg_cod1_render_test.inc")
    hud = read(CG + "cg_cod1_hud.h")
    fx = read(CG + "cg_cod1_efx.h")
    front = read(TR + "tr_scene.c")
    back = read(TR + "tr_backend.c")
    calc = read(TR + "tr_shade_calc.c")
    render = read(TR + "tr_shade.c")
    drawing = span(back, "originalTime = backEnd.refdef.floatTime;", "oldShader = shader;")
    start = drawing.rindex("RB_EndSurface();") + len("RB_EndSurface();")
    stage = drawing[drawing.index("}", start)+1:]
    gl2d = function(back, "RB_SetGL2D( void )")
    types = read(CG + "tr_types.h")
    clock = next((s for s in types.splitlines() if s.startswith("#define RDF_COD1_RANGE_CLOCK ")), "")
    new_quad = "ceQuadShaderStart(" in fx
    def clear(signature):
        return "\n".join(s for s in function(back, signature).splitlines() if "RDF_COD1_RANGE_CLOCK" in s)

    return "\n".join((
        PREFIX,
        "#ifndef RDF_COD1_RANGE_CLOCK", clock, "#endif",
        span(rtc, "qboolean cg_renderTestActive;", '#include "cg_cod1_render_batch.inc"'),
        function(rtc, "qboolean CG_RenderTestClock(") if "qboolean CG_RenderTestClock(" in rtc else "",
        function(rtc, "void CG_RenderTestView("),
        function(rtc, "void CG_RenderTestCamera("),
        function(render, "void RB_BeginSurface("),
        function(calc, "void RB_CalcTransformTexCoords("),
        function(calc, "void RB_CalcRotateTexCoords("),
        "static void scene(refdef_t *fd) {",
        span(front, "tr.refdef.time = fd->time;", "tr.refdef.rdflags = fd->rdflags;") +
        "tr.refdef.rdflags = fd->rdflags;",
        span(front, "tr.refdef.floatTime = tr.refdef.time * 0.001f;", "tr.refdef.numDrawSurfs ="),
        "backEnd.refdef=tr.refdef; }",
        "static void flat(void) {", gl2d[gl2d.index("// set time for 2D shaders"):],
        "static void buffer(void) {", clear("RB_DrawBuffer( const void *data )"), "}",
        "static void swap(void) {", clear("RB_SwapBuffers( const void *data )"), "}",
        "static void begin(float originalTime,int entityNum,shader_t *shader) { int fogNum=0;",
        stage, "}",
        "static void trap_R_RenderScene(refdef_t *rd);",
        function(hud, "static void CodHud_CompassLayers("),
        function(hud, "static void CodHud_Compass(void)"),
        function(fx, "static float ceQuadShaderStart(") if new_quad else "",
        function(fx, "static void ceSubmitQuad("),
        TEST.replace("/* AGE */", ",age" if new_quad else ""),
    ))


PREFIX = r"""
#ifndef _M_IX86
#error MSVC x86 only
#endif
#include "tr_local.h"
#include "cg_cod1_render_test.h"
#include "cg_cod1_compass.h"
#include "bg_cod1_render_range.h"

refimport_t ri;
trGlobals_t tr;
backEndState_t backEnd;
shaderCommands_t tess;
static struct { int time; void *snap; vec3_t refdefViewAngles; refdef_t refdef; } cg;
static struct { int integer; } cg_hudCompassSpringyPointers;
static struct { int state,serial; } rtcBatch;
static struct {
    int compassBack,compassFace,compassHighlight,compassArrow,compassShot,compassFixed;
    codCompass_t compassMotion,compassPointerMotion;
} codHud;
static int serial,seek,paused,angle,wall,reads;
static cvar_t serverClock;
static char timer[24];
static int phase,hand,offset,flatErrors,controls,checks;
static float pointer;
static polyVert_t face[4];
static trRefEntity_t fxEntity;
static int polys,scenes,hud2d;
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,n);}
static int millis(void){return wall;}
static cvar_t *cv(const char *name,const char *def,int flags){
    if(strcmp(name,"rt_clock")||*def||flags)exit(5);
    ++reads;
    return &serverClock;
}
static void trap_Cvar_VariableStringBuffer(const char *name,char *out,int n){
    if(!strcmp(name,"rt_clock"))snprintf(out,n,"%s",timer);
    else if(!strcmp(name,"rt_zone"))snprintf(out,n,"G");
    else if(!strcmp(name,"rt_serial"))snprintf(out,n,"%d",serial);
    else if(!strcmp(name,"rt_time"))snprintf(out,n,"%d",seek);
    else if(!strcmp(name,"rt_pause"))snprintf(out,n,"%d",paused);
    else if(!strcmp(name,"rt_cam"))snprintf(out,n,"1");
    else if(!strcmp(name,"rt_angle"))snprintf(out,n,"%d",angle);
    else out[0]=0;
}
static void RTC_Plan(int);
static void RTC_SelectView(void){}
static float CodHud_CompassSize(void){return 1;}
static float CodHud_Scale(void){return 1;}
static void CodHud_Allies(float yaw,float s,float x,float y){pointer=yaw;}
static void CodHud_Tanks(float yaw,float s,float x,float y){}
static void CodHud_ObjectiveMarkers(float yaw,float s,float x,float y){}
static void CodHud_Pic(float x,float y,float w,float h,int handle){++hud2d;}
static void trap_R_ClearScene(void){}
static void trap_R_SetColor(const float *rgba){}
static void trap_R_AddPolyToScene(int shader,int n,polyVert_t *v){
    if(n!=4)exit(6);
    memcpy(face,v,sizeof face);
    ++polys;
}
enum { CE_DEPTHHACK=1, CE_SHADER_TIME=2 };
typedef struct {
    int script,scriptCacheGeneration,scriptSceneGeneration,scriptSerial;
    int shader,relative,muzzle,flags;
    double start;
} ceLive;
static int ceScriptLiveCurrent(const ceLive *l,int a,int b,int c){return 1;}
static void trap_R_AddRefEntityToScene(const refEntity_t *e){fxEntity.e=*e;}
"""


TEST = r"""
static shader_t material;
static float expected;
static void RTC_Plan(int s){rtc.serial=s;}
static void trap_R_RenderScene(refdef_t *rd){
    ++scenes;
    scene(rd);
    if(rd->time!=cg.time || backEnd.refdef.time!=cg.time)++controls;
    if(backEnd.refdef.floatTime!=expected)++phase;
}
static void view(int tick,int elapsed,int request,int pause,int yaw,int fixed){
    int before=reads;
    cg.time=tick;
    wall=tick+1900;
    seek=request;paused=pause;angle=yaw;
    serverClock.integer=elapsed;
    serverClock.string=timer;
    snprintf(timer,sizeof timer,"%d",elapsed);
    memset(&cg.refdef,0,sizeof cg.refdef);
    if(cg_renderTestActive){
        CG_RenderTestView();
        CG_RenderTestCamera();
    }
    cg.refdef.time=cg.time;
    scene(&cg.refdef);
    expected=(fixed?elapsed:tick)*.001f;
    if(backEnd.refdef.time!=tick || cg.time!=tick || (!fixed && before!=reads))++controls;
    if(backEnd.refdef.floatTime!=expected)++phase;
    ++checks;
}
static void rotate(float st[8]){
    static const float uv[8]={0,0,1,0,1,1,0,1};
    begin(tr.refdef.floatTime,ENTITYNUM_WORLD,&material);
    tess.numVertexes=4;
    memcpy(st,uv,sizeof uv);
    RB_CalcRotateTexCoords(130.0f,st);
}
static void quad(int age,int muzzle){
    ceLive l={0};
    vec3_t axis={1,0,0};
    byte color[4]={255,255,255,255};
    l.flags=CE_SHADER_TIME;
    l.muzzle=muzzle;
    l.start=(double)cg.time-age+125;
    ceSubmitQuad(&l,axis,axis,axis,color /* AGE */);
    if(fxEntity.e.reType!=RT_POLY || l.start!=(double)cg.time-age+125)++controls;
    if(fxEntity.e.shaderTime!=.125f)++offset;
    backEnd.refdef.entities=&fxEntity;
    begin(tr.refdef.floatTime,0,&material);
    if(tess.shaderTime!=expected-.125f)++offset;
    /* Account for the previous entity's post-BeginSurface update. */
    backEnd.refdef.floatTime=tr.refdef.floatTime-fxEntity.e.shaderTime;
    begin(tr.refdef.floatTime,ENTITYNUM_WORLD,&material);
    if(tess.shaderTime!=expected)++offset;
}
int main(void){
    int i,frame,spring;
    float first[8],second[8];
    polyVert_t a[4];
    codCompass_t old;
    cg.snap=&serial;
    ri.Cvar_Get=cv;
    ri.Milliseconds=millis;
    codHud.compassBack=codHud.compassFace=codHud.compassHighlight=codHud.compassArrow=1;
    for(i=0;i<FUNCTABLE_SIZE;i++)tr.sinTable[i]=(float)sin(2.0*M_PI*i/FUNCTABLE_SIZE);
    serial=10;
    for(spring=0;spring<=1;++spring){
        cg_hudCompassSpringyPointers.integer=spring;
        for(frame=0;frame<2;++frame){
            /* Different live histories, then two independent shots at 850 ms. */
            cg_renderTestActive=qtrue;
            rtcBatch.state=0;
            ++serial;
            view(6800+100*frame,6500,-1,0,frame?-60:110,0);
            CodHud_Compass();
            rtcBatch.state=2;
            rtcBatch.serial=serial;
            view(6850+100*frame,850,850,0,0,0);
            ++serial;
            view(6900+100*frame,850,850,0,0,1);
            rotate(frame?second:first);
            quad(850,frame);
            polys=scenes=hud2d=0;
            CodHud_Compass();
            if(scenes!=2||polys!=2||hud2d!=2)++controls;
            if(pointer!=0 || codHud.compassMotion.yaw!=0)++hand;
            if(!frame)memcpy(a,face,sizeof a);
            else if(memcmp(a,face,sizeof a))++hand;
            for(i=0;i<8;i++){
                view(6950+100*frame+i*17,850,850,0,0,1);
                CodHud_Compass();
                if(memcmp(a,face,sizeof a))++hand;
            }
            flat();
            if(backEnd.refdef.floatTime!=expected)++flatErrors;
            if(backEnd.refdef.time!=wall)++controls;
            swap();flat();
            if(backEnd.refdef.floatTime!=wall*.001f)++controls;
            scene(&cg.refdef);buffer();flat();
            if(backEnd.refdef.floatTime!=wall*.001f)++controls;
        }
        if(memcmp(first,second,sizeof first))++phase;
    }
    rtcBatch.state=0;
    ++serial;
    view(7800,0,0,0,40,1);
    rotate(second);
    if(!memcmp(first,second,sizeof first))++controls;
    view(7900,86400000,86400000,0,0,1);
    view(8000,101,102,0,0,0);
    view(8100,99,-1,0,30,0);CodHud_Compass();
    view(8150,149,-1,0,70,0);CodHud_Compass();
    old=codHud.compassMotion;
    view(8200,149,-1,1,70,1);CodHud_Compass();
    view(8890,149,-1,1,70,1);CodHud_Compass();
    if(old.velocity!=codHud.compassMotion.velocity || old.yaw!=codHud.compassMotion.yaw)++hand;
    view(8910,169,-1,0,70,0);CodHud_Compass();
    if(old.velocity!=codHud.compassMotion.velocity || old.yaw!=codHud.compassMotion.yaw)++hand;
    view(8960,219,-1,0,70,0);CodHud_Compass();
    if(old.velocity==codHud.compassMotion.velocity)++hand;
    /* Invalid handoffs, missing snapshots and gameplay must never enable a range clock. */
    view(9000,-1,-1,1,0,0);
    rtc.installedBsp=1;view(9020,850,850,0,0,0);rtc.installedBsp=0;
    serial=0;view(9050,850,850,0,0,0);
    serial=99;cg.snap=NULL;view(9100,850,850,0,0,0);
    cg.snap=&serial;cg_renderTestActive=qfalse;
    view(9200,850,850,1,0,0);
    flat();
    if(backEnd.refdef.floatTime!=wall*.001f)++controls;
    printf("views=%d stage=%d compass=%d fx=%d hud2d=%d controls=%d\n",checks,phase,hand,offset,flatErrors,controls);
    return phase||hand||offset||flatErrors||controls;
}
"""


def run(asan=False, changes=None, directory=None):
    flags = ["/Od", "/fsanitize=address", "/Zi"] if asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="range_clock_", dir=directory) as work:
        path = Path(work)
        (path / "clock.c").write_text(source(changes), encoding="utf-8")
        includes = (SRC / "renderer", SRC / "game", SRC / "cgame", SRC, ROOT / OVER, ROOT / OVER / "../game")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/DWIN32", "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS",
                        *["/I" + str(p) for p in includes], "/Gy", "clock.c",
                        str(SRC / "game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], check=True, cwd=path)
        subprocess.run([path / "clock.exe"], cwd=path, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    run(parser.parse_args().asan)
