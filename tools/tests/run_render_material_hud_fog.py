"""Trace GL_FOG at actual stage submission across world, HUD and menu views."""
import argparse
from run_render_material_common import ROOT, run_probe
from run_render_material_cva import source as array_probe
from run_render_material_sort import function


GL = r"""
static int fogGL, world, hud, menu, flat, first, bad, expectWorld, expectMenu;
static float endGL;
glfog_t glfogsettings[NUM_FOGS];
glfogType_t glfogNum=FOG_CURRENT;
qboolean fogIsOn=qfalse, cod1Bsp59MapActive=qtrue;
int skyboxportal;
static cvar_t enabled;
cvar_t *r_wolffog=&enabled, *r_zfar=&off;
#define COD1_DIRECT_FOG_WIP 1
#define Cod1FogStateProbeDraw(...) ((void)0)
#define Cod1FogSnapshotDraw(...) ((void)0)
#define qglEnable(x) do{if((x)==GL_FOG)fogGL=1;}while(0)
#define qglDisable(x) do{if((x)==GL_FOG)fogGL=0;}while(0)
#define qglFogf(x,v) do{if((x)==GL_FOG_END)endGL=(v);}while(0)
#define qglFogfv(...) ((void)0)
#define qglFogi(...) ((void)0)
#define qglClearColor(...) ((void)0)
#define qglHint(...) ((void)0)
"""

CHECK = r"""
    if(!draws)++first;
    if(fogGL!=!!fogIsOn || fogGL!=expectWorld ||
       (expectWorld && endGL!=glfogsettings[FOG_CURRENT].end))++bad;
    if(backEnd.projection2D)flat+=fogGL;
    else if(expectMenu)menu+=fogGL;
    else if(backEnd.refdef.rdflags&RDF_NOWORLDMODEL)hud+=fogGL;
    else world+=fogGL;
    draws++;"""

SUBMIT = r"""
static int useCVA, units;
#define RB_EndSurface() ((void)0)
void RB_RenderDrawSurfList(drawSurf_t *list,int count) {
    /* RB_BeginDrawingView switches to a 3D projection for every render command. */
    backEnd.projection2D=qfalse;
    exercise("scene",useCVA,1,vertexLit?1:units,0,0);
}
"""

MAIN = r"""
static void scene(int flags,int model) {
    static drawSurfsCommand_t cmd;
    cmd.refdef.rdflags=flags;
    expectWorld=!flags;
    expectMenu=model;
    vertexLit=model==1;
    if(expectWorld)glfogsettings[FOG_CURRENT].end+=100.0f;
    RB_DrawSurfs(&cmd);
}
int main(void) {
    enabled.integer=1;
    glfogsettings[FOG_CURRENT].registered=qtrue;
    glfogsettings[FOG_CURRENT].end=15000;
    for(useCVA=0;useCVA<2;useCVA++)for(units=1;units<=2;units++) {
        scene(0,0);
        scene(RDF_NOWORLDMODEL,0);
        scene(0,0);
        scene(RDF_NOWORLDMODEL,2); /* menu model, generic material */
        scene(0,0);
        scene(RDF_NOWORLDMODEL,1); /* menu model, vertex-lit material */
        scene(0,0);
        /* RB_SetGL2D disables fog and switches to orthographic projection. */
        R_FogOff();
        backEnd.projection2D=qtrue;
        expectWorld=0;
        exercise("2D",useCVA,1,units,0,0);
        scene(0,0);
    }
    printf("worldOn=%d hudOn=%d menuOn=%d 2dOn=%d firstDraws=%d bad=%d\n",
           world,hud,menu,flat,first,bad);
    return 0;
}
"""


def source():
    renderer = ROOT / "src/renderer"
    main = (renderer / "tr_main.c").read_text("utf-8")
    shade = (renderer / "tr_shade.c").read_text("utf-8")
    backend = (renderer / "tr_backend.c").read_text("utf-8")
    setup = "\n".join((
        GL,
        function(main, "void R_FogOff( void ) {"),
        function(main, "void R_FogOn( void ) {"),
        function(main, "void R_Fog( glfog_t *curfog ) {"),
        function(shade, "void SetIteratorFog( void ) {"),
    ))
    code = array_probe().split("int main(void)")[0]
    for name in ("qglEnable(...)", "qglDisable(...)", "R_FogOn()", "R_FogOff()"):
        code = code.replace(f"#define {name} ((void)0)", "")
    code = code.replace("#define SetIteratorFog() ((void)0)", setup)
    code = code.replace("    draws++;", CHECK)
    return "\n".join((code, SUBMIT, function(backend, "const void  *RB_DrawSurfs( const void *data ) {"), MAIN))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    row = run_probe(source(), "renderer", parser.parse_args().asan)[-1]
    print(row)
    if row != "worldOn=320 hudOn=0 menuOn=0 2dOn=0 firstDraws=36 bad=0":
        raise SystemExit(1)
