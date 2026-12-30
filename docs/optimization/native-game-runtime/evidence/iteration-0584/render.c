/* Call the production CGAME submission gate with controlled snapshot and services. */
#undef GAMEDLL
#define CGAMEDLL 1
#include "../cgame/cg_local.h"
#include <assert.h>
#include "../cgame/cg_cod1_turret.inc"
cg_t cg;
cgs_t cgs;
static int submissions,reads;
static snapshot_t packet;
static centity_t cent;
const char *CG_ConfigString(int index){
    assert(index==CS_MODELS+7);reads++;return COD1_TURRET_MODEL_ALIAS;
}
int trap_R_AddCod1TurretToScene(const cod1TurretRenderState_t *q){
    assert(q->version==COD1_TURRET_RENDER_VERSION&&q->size==sizeof(*q));
    assert(q->hModel==17&&q->ownerNum==145&&q->epochLo==77&&!q->epochHi&&q->generation==3&&q->sampleTick==17050);
    submissions++;return 1;
}
int present(const void *src,size_t bytes,int now){
    assert(bytes==sizeof(cent.currentState));
    cgs.cod1MapEntities=1;cgs.gameModels[7]=17;
    packet.serverTime=now;cg.snap=&packet;
    memcpy(&cent.currentState,src,bytes);
    submissions=reads=0;
    assert(CG_Cod1TurretEntity(&cent)==1&&reads==submissions);
    assert(!memcmp(&cent.currentState,src,bytes));
    return submissions;
}
