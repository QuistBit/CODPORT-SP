"""Run the renderer FX draw observer against instrumented GL reads."""
import argparse
from run_render_material_common import run_probe

SOURCE = r"""
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#ifndef _WIN32
#include <strings.h>
#define _strnicmp strncasecmp
#endif
#include "tr_local.h"

refimport_t ri;
trGlobals_t tr;
glstate_t glState;
backEndState_t backEnd;
shaderCommands_t tess;
static cvar_t control;
static int reads,records;
static char last[1024];

static cvar_t *getvar(const char *name,const char *initial,int flags) {
    return !strcmp(name,"r_cod1FxTrace") && !strcmp(initial,"0") && !flags?&control:NULL;
}
static void QDECL logdraw(int level,const char *format,...) {
    va_list ap;
    va_start(ap,format);
    vsnprintf(last,sizeof(last),format,ap);
    va_end(ap);
    records++;
}
int Q_stricmpn(const char *a,const char *b,int n) { return _strnicmp(a,b,n); }
static GLboolean APIENTRY enabled(GLenum cap) {
    reads++;
    return cap==GL_BLEND||cap==GL_TEXTURE_2D;
}
static void APIENTRY flag(GLenum k,GLboolean *v) { reads++; *v=0; }
static void APIENTRY value(GLenum k,GLfloat *v) { reads++; *v=0.5f; }
static void APIENTRY integer(GLenum k,GLint *v) {
    reads++;
    if(k==GL_TEXTURE_BINDING_2D)*v=73;
    else if(k==GL_BLEND_SRC)*v=GL_SRC_ALPHA;
    else if(k==GL_BLEND_DST)*v=GL_ONE_MINUS_SRC_ALPHA;
    else *v=GL_GEQUAL;
}
static void APIENTRY parameter(GLenum target,GLenum k,GLint *v) {
    reads++;
    *v=k==GL_TEXTURE_ENV_MODE?GL_MODULATE:GL_LINEAR;
}
static void APIENTRY imagelevel(GLenum target,GLint level,GLenum k,GLint *v) {
    reads++;
    *v=k==GL_TEXTURE_ALPHA_SIZE?8:GL_RGBA8;
}
GLboolean (APIENTRY *qglIsEnabled)(GLenum)=enabled;
void (APIENTRY *qglGetBooleanv)(GLenum,GLboolean *)=flag;
void (APIENTRY *qglGetFloatv)(GLenum,GLfloat *)=value;
void (APIENTRY *qglGetIntegerv)(GLenum,GLint *)=integer;
void (APIENTRY *qglGetTexParameteriv)(GLenum,GLenum,GLint *)=parameter;
void (APIENTRY *qglGetTexEnviv)(GLenum,GLenum,GLint *)=parameter;
void (APIENTRY *qglGetTexLevelParameteriv)(GLenum,GLint,GLenum,GLint *)=imagelevel;

#include "tr_cod1_fx_trace.inc"
#define CHECK(c) do { if(!(c)){ fprintf(stderr,"line %d %s: %s\n",__LINE__,#c,last); return 1; } } while(0)
int main(void) {
    static shader_t material;
    static shaderStage_t stage;
    static image_t atlas,alternate;
    static trRefEntity_t owner;
    int seen,i;
    ri.Cvar_Get=getvar;
    ri.Printf=logdraw;
    R_Cod1FxTraceInit();
    CHECK(cod1FxTrace==&control);
    tess.shader=&material;
    tess.numVertexes=4;
    tess.numIndexes=6;
    tess.svars.colors[0][0]=200;
    tess.svars.colors[1][3]=128;
    strcpy(material.name,"GFX/Effects/probe");
    strcpy(atlas.imgName,"alpha.tga");
    atlas.texnum=41;
    strcpy(alternate.imgName,"second.tga");
    alternate.texnum=42;
    stage.bundle[0].image[0]=&atlas;
    stage.bundle[0].image[1]=&alternate;
    stage.bundle[0].numImageAnimations=2;
    glState.currenttextures[0]=41;
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(!reads && !records);
    control.integer=1;
    COD1_FX_TRACE_DRAW(NULL,0,0);
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(!reads && !records);
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(records==1 && reads>0);
    CHECK(strstr(last,"alphaBits=8") && strstr(last,"name/cache/gl=41/41/73"));
    CHECK(strstr(last,"blend=1,0x302,0x303") && strstr(last,"vertexAlpha=0..128"));
    CHECK(strstr(last,"image=alpha.tga") && strstr(last,"alphaTest=0,0x206,0.5000"));
    seen=reads;
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(records==1 && reads==seen);
    glState.currenttextures[0]=42;
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(records==2 && strstr(last,"image=second.tga frame=1"));
    R_Cod1FxTraceInit();
    strcpy(material.name,"textures/common/other");
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(records==2);
    tr.defaultShader=&material;
    owner.e.reType=RT_SPRITE;
    backEnd.currentEntity=&owner;
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(records==3 && strstr(last,"default=1") && strstr(last,"handle=0"));
    backEnd.projection2D=qtrue;
    tr.defaultShader=NULL;
    strcpy(material.name,"gfx/hud/hud@probe");
    COD1_FX_TRACE_DRAW(&stage,0,0);
    CHECK(records==4 && strstr(last,"kind=-1"));
    glState.currenttmu=1;
    stage.bundle[1].image[0]=&atlas;
    for(i=0;i<1000;i++) {
        glState.currenttextures[1]=i;
        COD1_FX_TRACE_DRAW(&stage,0,1);
    }
    CHECK(records==2+COD1_FX_TRACE_LIMIT && glState.currenttmu==1);
    CHECK(glState.currenttextures[0]==42 && glState.currenttextures[1]==999);
    /* The menu may see a material before the selected live particle.
     * Verify the original key, then opt in to distinct colour ranges. */
    R_Cod1FxTraceInit();
    records=0;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    seen=reads;
    tess.svars.colors[1][3]=231;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(records==1 && reads==seen);
    control.integer=2;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(records==2 && reads>seen && strstr(last,"vertexAlpha=0..231"));
    seen=reads;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(records==2 && seen==reads);
    tess.svars.colors[0][1]=61;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(records==3 && strstr(last,"rgb=200,61,0"));
    tess.svars.colors[0][1]=0;
    tess.svars.colors[1][3]=128;
    seen=reads;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(records==3 && seen==reads);
    for(i=0;i<1024;i++){
        tess.svars.colors[0][0]=(byte)(i>>8);
        tess.svars.colors[1][3]=(byte)i;
        COD1_FX_TRACE_DRAW(&stage,0,1);
    }
    CHECK(records==COD1_FX_TRACE_LIMIT && glState.currenttmu==1 && glState.currenttextures[1]==999);
    control.integer=1;
    R_Cod1FxTraceInit();
    qglGetTexLevelParameteriv=NULL;
    seen=reads;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(reads>seen && strstr(last,"format=0x0 alphaBits=-1"));
    R_Cod1FxTraceInit();
    qglGetTexEnviv=NULL;
    seen=reads;
    COD1_FX_TRACE_DRAW(&stage,0,1);
    CHECK(reads==seen);
    puts("PASS FX draw trace: disabled, blend/alpha, sampler binding, animation, HUD, default sprite, cap");
    return 0;
}
"""


def check(asan):
    for line in run_probe(SOURCE, "renderer", asan):
        print(line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    check(parser.parse_args().asan)
