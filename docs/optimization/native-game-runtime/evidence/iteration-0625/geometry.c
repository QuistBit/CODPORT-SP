/* Controlled two-leaf BSP. Both cached and fresh tests use production v59. */
#undef GAMEDLL
#include <assert.h>
#include "v59/v59_internal.h"
#include "q_shared.h"
#define CAPSULE_MODEL_HANDLE 510
#define BOX_MODEL_HANDLE 511
static v59_world *codWorld;
static v59_context *codContext;
#include "cm_cod1_path_world_sight.inc"
void PointScene(int which){
    static v59_world w;
    static float planes[][4]={{1,0,0,32}};
    static node nodes[]={{{0,-1,-2}}};
    static node leaves[]={{{0,0,0,0,0,2}},{{0,0,0,0,0,2}}};
    static uint32_t refs[]={0,1},empty;
    static brush pieces[]={
        {8,{180,-200,-100},{200,200,200},6,NULL},
        {0,{220,-200,-100},{224,200,200},6,NULL}};
    assert(!codWorld&&!codContext&&which);
    pieces[1].contents=(which==3||which==5||which==9)?1:0;
    w.planes=planes;w.np=1;w.nodes=nodes;w.nn=1;w.leaves=leaves;w.nl=2;
    w.brushes=pieces;w.nb=2;w.brushrefs=refs;w.nbr=2;w.surfacerefs=&empty;w.nmodels=1;
    codWorld=&w;
    codContext=v59_context_create(codWorld);assert(codContext);
}
void PointDestroy(void){
    assert(codWorld&&codContext);
    v59_context_free(codContext);codWorld=NULL;codContext=NULL;
}
