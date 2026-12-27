"""Exercise renderer-range brush placement and allocation checks in isolation."""
import argparse
from run_render_material_common import ROOT, run_probe

PROBE = r"""
/* Synthetic GAME brush admission, transformations and trap ownership. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#define MAX_QPATH 64
#define MAX_INLINE_MODELS 510
#define YAW 1
#define ET_MOVER 4
#define ENTITYNUM_NONE 2047
#define SVF_USE_CURRENT_ORIGIN 1
#define MOVER_POS1 1
#define SOLID_BMODEL 56
#define MASK_SOLID 1
#define Com_sprintf snprintf
#define G_Printf(...) ((void)0)
typedef float vec3_t[3];
#define VectorSet(a,x,y,z) do {(a)[0]=(x);(a)[1]=(y);(a)[2]=(z);} while(0)
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
#define VectorMA(a,b,c,d) do {int jj;for(jj=0;jj<3;jj++)(d)[jj]=(a)[jj]+(b)*(c)[jj];} while(0)
#define VectorLength(a) sqrtf((a)[0]*(a)[0]+(a)[1]*(a)[1]+(a)[2]*(a)[2])
typedef struct { int source; vec3_t origin,angles; char classname[32]; } RT_BspPose;
typedef struct { char map[64]; int models; RT_BspPose brush[MAX_INLINE_MODELS]; } State;
static State rtBsp;
static struct { int now; } rt;
typedef struct { int zone,page,slot; char name[64],kind[20],mode[24]; } RT_Row;
typedef struct { int slot,generation; } Ref;
typedef struct { RT_Row spec; int active; Ref owner; char model[160]; vec3_t origin; } RT_Object;
typedef struct { float fraction; int startsolid,allsolid; } trace_t;
typedef struct {
    char *model,*classname;
    int moverState;
    struct { int number,eType,groundEntityNum,modelindex,solid; } s;
    struct { int svFlags,contents,linked,bmodel; vec3_t mins,maxs; } r;
    vec3_t xyz,angles;
} gentity_t;
static gentity_t ge;
static int generation,trapMutation,links,traceCalls;
static gentity_t *G_Spawn(void){memset(&ge,0,sizeof(ge));generation++;ge.s.number=51;return &ge;}
static int G_Cod1EntityCapture(gentity_t *e,Ref *out){out->slot=e->s.number;out->generation=generation;return 1;}
static int G_Cod1EntitySameAllocation(const Ref *r){return r->slot==51&&r->generation==generation;}
static void G_SetOrigin(gentity_t *e,const vec3_t xyz){VectorCopy(xyz,e->xyz);}
static void G_SetAngle(gentity_t *e,const vec3_t angles){VectorCopy(angles,e->angles);}
static void trap_SetBrushModel(gentity_t *e,const char *model){
    assert(!strcmp(model,"*4"));
    e->r.bmodel=1;e->s.modelindex=4;
    VectorSet(e->r.mins,4,6,0);VectorSet(e->r.maxs,8,10,20);
    if(trapMutation==1)generation++;
}
static void trap_LinkEntity(gentity_t *e){
    links++;e->r.linked=1;e->s.solid=SOLID_BMODEL;
    if(trapMutation==2)generation++;
}
static void trap_Trace(trace_t *t,const vec3_t a,const float*b,const float*c,const vec3_t end,int ent,int contents){
    (void)a;(void)b;(void)c;(void)end;
    assert(ent==51&&contents==MASK_SOLID);
    if(trapMutation==3)generation++;
    t->startsolid=t->allsolid=0;
    t->fraction=traceCalls++==0?.5f:1;
}
static void AngleVectors(const vec3_t a,vec3_t f,float*right,float*up){
    float yaw=a[1]*.01745329252f;
    (void)right;(void)up;
    VectorSet(f,cosf(yaw),sinf(yaw),0);
}
static void AnglesToAxis(const vec3_t a,vec3_t *basis){
    AngleVectors(a,basis[0],NULL,NULL);
    VectorSet(basis[1],-basis[0][1],basis[0][0],0);
    VectorSet(basis[2],0,0,1);
}
/* CURRENT_INDEX */
#include "g_cod1_render_inline.inc"
int main(void){
    RT_Object o={0};
    RT_BspPose *p=rtBsp.brush+4;
    vec3_t center,view,eye;
    int distance;
    rtBsp.models=6;strcpy(rtBsp.map,"maps/example.bsp");
    p->source=93;strcpy(p->classname,"script_brushmodel");
    VectorSet(p->origin,1,2,3);VectorSet(p->angles,0,90,0);
    strcpy(o.spec.kind,"inline");strcpy(o.spec.mode,"inline");
    strcpy(o.spec.name,"maps/another.bsp#*4");assert(!RT_BspBrushSource(&o.spec));
    strcpy(o.spec.name,"maps/example.bsp#*4");assert(RT_BspBrushSource(&o.spec)==4);
    assert(RT_BspBrush(&o,4,center,view,&distance));
    assert(fabsf(center[0]+7)<.001f&&fabsf(center[1]-8)<.001f&&fabsf(center[2]-13)<.001f);
    assert(ge.angles[1]==90&&ge.xyz[0]==1&&distance==64);
    assert(RT_BspBrushEye(&o,center,distance,1,view,eye)==1);
    assert(traceCalls==2&&fabsf(view[1]-270)<.01f);
    traceCalls=0;assert(RT_BspBrushEye(&o,center,distance,0,view,eye)==0);
    o.spec.zone=1;strcpy(o.spec.mode,"script_brushmodel");
    rt.now=1000;assert(RT_BspBrush(&o,4,center,view,&distance));
    assert(fabsf(ge.xyz[0]-(1+90*sinf(1)))<.001f&&fabsf(ge.angles[1]-115)<.001f);
    assert(p->angles[1]==90&&p->origin[0]==1);
    strcpy(p->classname,"trigger_use");assert(!RT_BspBrushSource(&o.spec));
    strcpy(p->classname,"func_door_rotating");assert(!RT_BspBrushSource(&o.spec));
    o.spec.zone=0;strcpy(o.spec.mode,"inline");assert(RT_BspBrushSource(&o.spec)==4);
    trapMutation=3;assert(RT_BspBrushEye(&o,center,distance,1,view,eye)<0);
    links=0;trapMutation=1;assert(!RT_BspBrush(&o,4,center,view,&distance)&&links==0);
    trapMutation=2;assert(!RT_BspBrush(&o,4,center,view,&distance)&&links==1);
    puts("PASS pivot, controlled motion, source/class identity, eye obstruction and trap mutation");
    return 0;
}
"""


def source():
    game = ROOT / "tools/source-revisions/campaign/src/game"
    spawn = (game / "g_cod1_render_bsp_spawn.inc").read_text("utf-8")
    start = spawn.index("int G_RenderBspIndex(")
    end = spawn.index("\n}", start) + 2
    return PROBE.replace("/* CURRENT_INDEX */", spawn[start:end])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    result, = run_probe(source(), "game", parser.parse_args().asan)
    if not result.startswith("PASS "):
        raise AssertionError(result)
    print(result)
