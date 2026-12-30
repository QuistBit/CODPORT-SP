"""Replay the generic renderer iterators against a snapshot-at-lock GL driver.

The production stage loop and single / multitexture submission order run
unchanged. Generated colour and UV values change for every pass. A captured
client array must keep the same contents while the driver can reuse it.
"""
import argparse
from run_render_material_common import ROOT, run_probe

PREFIX = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define COD1_STAGE_BACKEND_INFRA 1
#include "tr_local.h"

shaderCommands_t tess;
trGlobals_t tr;
glconfig_t glConfig;
backEndState_t backEnd;
refimport_t ri;
static cvar_t off;
cvar_t *r_vertexLight=&off,*r_lightmap=&off,*r_uiFullScreen=&off;
cvar_t *r_offsetUnits=&off,*r_offsetFactor=&off,*r_logFile=&off;
static qboolean setArraysOnce;
static int selected,locked,binds,serial,draws,locks,unlocks,failed;
static int colorOn,uvOn[3],hasColor,hasUv[3],staleColor,staleUv[3];
static const void *colorPtr,*uvPtr[3],*xyzPtr,*lockedUv[3];
static int vertexLit;
static byte colorCopy[4*4],uvCopy[3][4*8],xyzCopy[4*16];
static unsigned long drawBits;
#define VERIFY(x) do { if(!(x)) { fprintf(stderr,"line %d %s\n",__LINE__,#x); exit(2); } } while(0)
static void client(int array,int on) {
    if(array==GL_COLOR_ARRAY)colorOn=on;
    if(array==GL_TEXTURE_COORD_ARRAY)uvOn[selected]=on;
}
static void APIENTRY lockArrays(GLint first,GLint count) {
    int u;
    VERIFY(!locked && first==0 && count==4 && selected==0 && xyzPtr==tess.xyz);
    locked=1;
    locks++;
    memcpy(xyzCopy,xyzPtr,sizeof(xyzCopy));
    hasColor=colorOn;
    if(hasColor)memcpy(colorCopy,colorPtr,sizeof(colorCopy));
    for(u=0;u<3;u++) {
        hasUv[u]=uvOn[u];
        lockedUv[u]=uvPtr[u];
        if(hasUv[u])memcpy(uvCopy[u],uvPtr[u],sizeof(uvCopy[u]));
    }
}
static void APIENTRY unlockArrays(void) {
    VERIFY(locked && selected==0 && !memcmp(xyzPtr,xyzCopy,sizeof(xyzCopy)));
    locked=0;
    unlocks++;
}
void (APIENTRY *qglLockArraysEXT)(GLint,GLint);
void (APIENTRY *qglUnlockArraysEXT)(void);
#define qglPNTrianglesiATI 0
#define qglActiveTextureARB 1
static void selectClient(int unit) { selected=unit-GL_TEXTURE0_ARB; VERIFY(selected>=0 && selected<3); }
#define qglClientActiveTextureARB selectClient
#define GL_SelectTexture(unit) selectClient(GL_TEXTURE0_ARB+(unit))
#define qglEnableClientState(x) client(x,1)
#define qglDisableClientState(x) client(x,0)
#define qglVertexPointer(n,t,s,p) (xyzPtr=(p))
#define qglColorPointer(n,t,s,p) (colorPtr=(p))
#define qglTexCoordPointer(n,t,s,p) (uvPtr[selected]=(p))
#define qglNormalPointer(...) ((void)0)
#define qglEnable(...) ((void)0)
#define qglDisable(...) ((void)0)
#define qglPolygonMode(...) ((void)0)
#define qglPolygonOffset(...) ((void)0)
#define GL_TexEnv(...) ((void)0)
#define GL_Cull(...) ((void)0)
#define GL_State(bits) (drawBits=(bits))
#define GLimp_LogComment(...) ((void)0)
#define SetIteratorFog() ((void)0)
#define R_FogOn() ((void)0)
#define R_FogOff() ((void)0)
#define RB_DeformTessGeometry() ((void)0)
#define RB_Cod1PerlightDynamic() 0
#define ProjectDlightTexture() exit(3)
#define GL_Bind(image) (binds++)
#define R_BindAnimatedImage(bundle) (binds++)
#define COD1_FX_TRACE_DRAW(...) ((void)0)
static void ComputeColors(shaderStage_t *stage) {
    serial++;
    memset(tess.svars.colors,serial,sizeof(colorCopy));
}
static void ComputeTexCoords(shaderStage_t *stage) {
    int u;
    for(u=0;u<3;u++)memset(tess.svars.texcoords[u],serial+u,sizeof(uvCopy[u]));
}
static void R_DrawElements(int count,const glIndex_t *indices) {
    int u;
    VERIFY(count==6 && binds>0 && binds<=3 && selected==binds-1);
    VERIFY(colorOn && colorPtr==tess.svars.colors);
    if(locked && hasColor && memcmp(colorCopy,colorPtr,sizeof(colorCopy)))staleColor++;
    for(u=0;u<binds;u++) {
        VERIFY(uvOn[u] && (uvPtr[u]==tess.svars.texcoords[u] ||
               (vertexLit && uvPtr[u]==tess.texCoords[0][0])));
        if(locked && hasUv[u] && uvPtr[u]==lockedUv[u] && memcmp(uvCopy[u],uvPtr[u],sizeof(uvCopy[u])))staleUv[u]++;
    }
    VERIFY((drawBits&~GLS_DEPTHFUNC_EQUAL)==(GLS_SRCBLEND_SRC_ALPHA|GLS_DSTBLEND_ONE_MINUS_SRC_ALPHA));
    if(backEnd.currentEntity->e.fadeStartTime)
        VERIFY(tess.svars.colors[0][3]==serial/2);
    binds=0;
    draws++;
}
#define RB_CalcDiffuseColor(p) ComputeColors(NULL)
#define RB_CalcFogTexCoords(p) memset(p,201,sizeof(uvCopy[0]))
"""
MAIN = r"""
static void exercise(const char *label,int cva,int passes,int units,int fade,int fog) {
    static trRefEntity_t entity;
    static world_t world;
    static fog_t fogs[2];
    static shader_t material;
    static shaderStage_t stages[2],*list[3];
    static image_t atlas;
    int i,u;
    memset(&tess,0,sizeof(tess));
    memset(stages,0,sizeof(stages));
    memset(list,0,sizeof(list));
    memset(uvOn,0,sizeof(uvOn));
    memset(staleUv,0,sizeof(staleUv));
    serial=selected=colorOn=binds=draws=locks=unlocks=staleColor=0;
    qglLockArraysEXT=cva?lockArrays:NULL;
    qglUnlockArraysEXT=cva?unlockArrays:NULL;
    tr.world=&world;
    world.fogs=fogs;
    fogs[1].colorInt=0x5a5a5a5a;
    backEnd.currentEntity=&entity;
    entity.e.fadeStartTime=fade?100:0;
    entity.e.fadeEndTime=300;
    tr.refdef.time=200;
    glConfig.maxActiveTextures=3;
    material.multitextureEnv=units>1?GL_MODULATE:0;
    material.fogPass=fog?FP_EQUAL:0;
    tess.shader=&material;
    tess.fogNum=fog;
    tess.numPasses=passes;
    tess.numVertexes=4;
    tess.numIndexes=6;
    tess.xstages=list;
    for(i=0;i<passes;i++) {
        list[i]=&stages[i];
        stages[i].stateBits=fade?GLS_DEPTHMASK_TRUE:
            GLS_SRCBLEND_SRC_ALPHA|GLS_DSTBLEND_ONE_MINUS_SRC_ALPHA;
        for(u=0;u<units;u++)stages[i].bundle[u].image[0]=&atlas;
    }
    for(i=0;i<16;i++) {
        if(vertexLit)RB_StageIteratorVertexLitTexture();
        else RB_StageIteratorGeneric();
    }
    VERIFY(!locked && selected==0 && locks==16*cva && unlocks==locks);
    VERIFY(draws==16*(passes+fog));
    failed+=staleColor+staleUv[0]+staleUv[1]+staleUv[2];
    printf("cva=%d %s draws=%d lock=%d unlock=%d stale RGBA=%d UV=%d,%d,%d\n",
           cva,label,draws,locks,unlocks,staleColor,staleUv[0],staleUv[1],staleUv[2]);
}
int main(void) {
    int cva;
    for(cva=0;cva<2;cva++) {
        vertexLit=0;
        exercise("single",cva,1,1,0,0);
        exercise("fade",cva,1,1,1,0);
        exercise("fog",cva,1,1,0,1);
        exercise("multipass",cva,2,1,0,0);
        exercise("twoTMU",cva,1,2,0,0);
        exercise("threeTMU",cva,1,3,0,0);
        vertexLit=1;
        exercise("vertexLit",cva,1,1,0,0);
        exercise("vertexLitFog",cva,1,1,0,1);
    }
    printf("stale attributes=%d\n",failed);
    return 0;
}
"""


def source():
    code = (ROOT / "src/renderer/tr_shade.c").read_text("utf-8", errors="replace")

    def function(signature):
        start = code.index(signature)
        return code[start:code.index("\n}", start) + 2] + "\n"

    return "".join((PREFIX,
                    function("static void RB_FogPass( void ) {"),
                    function("static void DrawMultitextured( shaderCommands_t *input, int stage ) {"),
                    function("static void RB_IterateStagesGeneric( shaderCommands_t *input ) {"),
                    function("void RB_StageIteratorGeneric( void ) {"),
                    function("void RB_StageIteratorVertexLitTexture( void ) {"),
                    MAIN))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    lines = run_probe(source(), "renderer", parser.parse_args().asan)
    print("\n".join(lines))
    if not lines or lines[-1] != "stale attributes=0":
        raise SystemExit("Stale array contents at draw time")
