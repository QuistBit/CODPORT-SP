"""Verify fog at submission of additive and alpha FX without a GL driver.

The renderer scanner, FinishShader stage policy, iterator, scene fog and stage
fog code are real. GL calls store their state in memory, including the fog
color in effect at each draw. Input names and pixels are synthetic.
"""
import argparse
from run_render_material_common import ROOT, run_probe
from run_render_material_files import PREFIX as scanner_stub
from run_render_material_hud_fog import GL
from run_render_material_cva import source as array_probe
from run_render_material_sort import function


def scanner(code, asan):
    start = code.index("#define MAX_SHADER_FILES ")
    end = code.index("\n}", code.index("static void ScanAndLoadShaderFiles(", start)) + 2
    body = code[start:end]
    prefix = scanner_stub.replace('"empty.shader", "one.shader"',
                                  '"empty.shader", "one.shader", "two.shader"')
    prefix = prefix.replace("emptyOnly?1:2", "emptyOnly?1:3")
    result = run_probe(prefix + r"""
#define COD1_NATIVE_STAGE_FOG_COLOR_WIP 1
#define COD1_BSP59_EXACT_VERTEX_ALPHA 1
static unsigned s_fxShaderTextOffset = ~0u;
""" + body + r"""
int main(void) {
    char *a,*b,*c;
    ScanAndLoadShaderFiles();
    if (!s_shaderText || !fx || lists || reads!=freed) return 4;
    a=strstr(s_shaderText,"first.shader");
    b=strstr(s_shaderText,"two.shader");
    c=strstr(s_shaderText,"one.shader");
    if (!a || !b || !c || a>=b || b>=c) return 5;
    printf("%u %u %u %u\n",s_fxShaderTextOffset,(unsigned)(a-s_shaderText),
           (unsigned)(b-s_shaderText),(unsigned)(c-s_shaderText));
    free(s_shaderText);
    emptyOnly=1;
    ScanAndLoadShaderFiles();
    if (s_shaderText || indexed!=1 || fx || lists || reads!=freed ||
        s_fxShaderTextOffset!=~0u) return 6;
    return 0;
}
""", "renderer", asan)
    return list(map(int, result[0].split()))


OBSERVE = r"""
static glstate_t glStateProbe;
#define glState glStateProbe
static float submitted[4];
static int srcKind, blendKind, samples, tinted, wrong, controls, restores;
static unsigned bits[2];
static void captureFog(int target,const float *v) {
    VERIFY(target==GL_FOG_COLOR);
    memcpy(submitted,v,sizeof(submitted));
}
#define qglFogfv(t,v) captureFog(t,v)
static void observe(int pass) {
    const float *scene=glfogsettings[FOG_CURRENT].color;
    int i,add=(drawBits&GLS_DSTBLEND_BITS)==GLS_DSTBLEND_ONE;
    int fx=srcKind==1 || srcKind==2;
    int black=(fx || srcKind==3) && add;
    if(fogGL!=!!fogIsOn || fogGL!=expectWorld || drawBits!=(backEnd.currentEntity->e.fadeStartTime ?
        (GLS_SRCBLEND_SRC_ALPHA|GLS_DSTBLEND_ONE_MINUS_SRC_ALPHA):bits[pass])) ++wrong;
    if(!expectWorld) { ++controls; return; }
    if(submitted[3]!=scene[3]) ++wrong;
    if(fx && add) {
        /* GL_ONE, GL_ONE: at a black texel and 50% visibility the source
         * contribution is exactly 0.5 * fogRGB. The destination survives. */
        ++samples;
        if(submitted[0] || submitted[1] || submitted[2]) ++tinted;
    } else ++controls;
    for(i=0;i<3;i++) {
        float wanted=black?0.0f:scene[i]*tr.identityLight;
        if(submitted[i]!=wanted && !(fx && add)) ++wrong;
    }
}
"""

MAIN = r"""
int main(void) {
    glfog_t *scene=&glfogsettings[FOG_CURRENT];
    int units,cva,vis;
    enabled.integer=1; scene->registered=qtrue; scene->end=15000;
    scene->color[0]=0.10f;scene->color[1]=0.10f;scene->color[2]=0.13f;scene->color[3]=0.75f;
    for(cva=0;cva<2;cva++) for(units=1;units<=2;units++)
    for(srcKind=0;srcKind<8;srcKind++) for(blendKind=0;blendKind<5;blendKind++)
    for(vis=0;vis<(units==1?5:4);vis++) {
        int passes=blendKind==3||blendKind==4?2:1;
        int i;
        unsigned alpha=GLS_SRCBLEND_SRC_ALPHA|GLS_DSTBLEND_ONE_MINUS_SRC_ALPHA;
        unsigned add=GLS_SRCBLEND_ONE|GLS_DSTBLEND_ONE;
        unsigned addA=GLS_SRCBLEND_SRC_ALPHA|GLS_DSTBLEND_ONE;
        bits[0]=(blendKind==0||blendKind==3)?alpha:blendKind==2?addA:add;
        bits[1]=blendKind==4?alpha:addA;
        tr.identityLight=(vis==1||vis==3)?0.5f:1.0f;
        backEnd.refdef.rdflags=vis==2?RDF_NOWORLDMODEL:0;
        backEnd.projection2D=vis==3;
        expectWorld=vis<=1||vis==4;
        exercise("fx",cva,passes,units,vis==4,0);
        if(cod1StageFogBlack) ++wrong;
        if(expectWorld) {
            for(i=0;i<3;i++) if(submitted[i]!=scene->color[i]*tr.identityLight) ++wrong;
            ++restores;
        }
    }
    printf("fx=%d tinted=%d controls=%d restored=%d wrong=%d stale=%d\n",
           samples,tinted,controls,restores,wrong,failed);
    return 0;
}
"""


def source(code, offsets):
    renderer = ROOT / "src/renderer"
    main = (renderer / "tr_main.c").read_text("utf-8")
    shade = (renderer / "tr_shade.c").read_text("utf-8")
    marker = code.index("stages[i].cod1NativeFogColor=qtrue;")
    start = code.rindex("\n#if", 0, marker)
    policy = code[start:code.index("\n#endif", marker)+7]
    first, script, fx1, fx2 = offsets
    declarations = f"""
    static const unsigned offsets[] = {{ {script}u,{fx1}u,{fx2}u,{script}u,{fx1}u,{fx1}u,{fx1}u,{fx2}u }};
    const unsigned s_fxShaderTextOffset = {first}u;
    int stage = passes;
    shader_t shader = {{0}};
    shader.lightmapIndex=srcKind==6?LIGHTMAP_NONE:srcKind==7?LIGHTMAP_BY_VERTEX:
                         srcKind==3?0:LIGHTMAP_2D;
    shader.cod1StaticModelSource=srcKind==7;
    shader.cod1HasScriptSource=srcKind!=5;
    shader.cod1Bsp59WorldMaterialSource=srcKind==3;
    shader.cod1ScriptOffset=offsets[srcKind];
    shader.cod1MaterialRoute=srcKind==4?COD1_MATERIAL_SCRIPT_PARSE_FAILED:COD1_MATERIAL_SCRIPT_LEGACY;
    """
    fog = shade[shade.index("static vec4_t cod1StageFogSceneColor;"):]
    fog = fog[:fog.index("\n#endif", fog.index("static void Cod1StageFogForDraw("))]
    setup = "\n".join((GL.replace("#define qglFogfv(...) ((void)0)", OBSERVE),
                       function(main, "void R_FogOff( void ) {"),
                       function(main, "void R_FogOn( void ) {"),
                       function(main, "void R_Fog( glfog_t *curfog ) {"),
                       fog, function(shade, "void SetIteratorFog( void ) {")))
    c = array_probe().split("int main(void)")[0]
    for name in ("qglEnable(...)", "qglDisable(...)", "R_FogOn()", "R_FogOff()"):
        c = c.replace(f"#define {name} ((void)0)", "")
    c = c.replace("#define SetIteratorFog() ((void)0)", setup)
    c = c.replace("#define GL_State(bits) (drawBits=(bits))",
                  "#define GL_State(bits) (glState.glStateBits=drawBits=(bits))")
    a = c.index("    VERIFY((drawBits&~GLS_DEPTHFUNC_EQUAL)")
    c = c[:a]+"    observe(draws % tess.numPasses);\n"+c[c.index("    binds=0;", a):]
    a = c.index("        stages[i].stateBits=fade?")
    c = c[:a]+"        stages[i].stateBits=bits[i];\n"+c[c.index("        for(u=0;u<units;u++)",a):]
    a = c.index("    for(i=0;i<16;i++)")
    c = c[:a]+declarations+policy+"\n"+c[a:]
    c = c[:c.index('    printf("cva=%d ')]+"}\n"
    return ("#define COD1_NATIVE_STAGE_FOG_COLOR_WIP 1\n"
            "#define COD1_BSP59_EXACT_VERTEX_ALPHA 1\n"+c+MAIN)


def audit(code, asan):
    off = scanner(code, asan)
    row, = run_probe(source(code, off), "renderer", asan)
    print("scan", *off, row)
    return dict((key, int(value)) for key,value in
                (field.split("=") for field in row.split()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    result = audit((ROOT / "src/renderer/tr_shader.c").read_text("utf-8"), args.asan)
    if result != dict(fx=1024, tinted=0, controls=15104, restored=400, wrong=0, stale=0):
        raise SystemExit("Unexpected FX fog/iterator state")
