/* Typed R200 service; no entity-slot cast, visibility or synthetic success. */
#include "../g_cod1_r200_collision.h"
static int R200CollisionNotSolid(void *user,const GscEntityRef *owner,int now,
    char *error,size_t cap,int (*current)(void *),void *lease) {
    (void)user;
#ifdef GSC_MODEL_FLAGS_METHOD
    return G_Cod1ScriptSolidity(0,owner,now,error,cap,current,lease);
#else
    return G_Cod1ScriptBrushNotSolid(owner,now,error,cap,current,lease);
#endif
}
static int R200CollisionSolid(void *user,const GscEntityRef *owner,int now,
    char *error,size_t cap,int (*current)(void *),void *lease) {
    (void)user;
#ifdef GSC_MODEL_FLAGS_METHOD
    return G_Cod1ScriptSolidity(1,owner,now,error,cap,current,lease);
#else
    return G_Cod1ScriptBrushSolid(owner,now,error,cap,current,lease);
#endif
}
static int EnableGrenadeTouch(void *user,const GscEntityRef *input,int now,
    char *error,size_t cap,int (*current)(void *),void *lease){
    GscEntityRef ref;
    (void)user;
    if(!input||!current||now<0)return 0;
    ref=*input;
    if(current(lease)!=1||memcmp(&ref,input,sizeof(ref))||
       !G_Cod1EnableGrenadeTouchDamage(&ref)){
        if(error&&cap)snprintf(error,cap,"enableGrenadeTouchDamage requires a current damage trigger");
        return 0;
    }
    return 1;
}
static int DisableGrenadeBounce(void *user,const GscEntityRef *input,int now,
    char *error,size_t cap,int (*current)(void *),void *lease){
    GscEntityRef ref;
    (void)user;
    if(!input||!current||now<0)return 0;
    ref=*input;
    if(current(lease)!=1||memcmp(&ref,input,sizeof(ref))||
       !G_Cod1DisableGrenadeBounce(&ref)){
        if(error&&cap)snprintf(error,cap,"disableGrenadeBounce requires a current entity");
        return 0;
    }
    return 1;
}
#ifdef GSC_MODEL_FLAGS_METHOD
static int R200MakeFakeAI(void *user,const GscEntityRef *ref,int now,char *error,size_t cap,
     int (*current)(void *),void *ctx){
    (void)user;
    return G_Cod1ModelWorldAction(GSC_MAKE_FAKE_AI_METHOD,ref,now,error,cap,current,ctx);
}
static int R200LockLightVis(void *user,const GscEntityRef *ref,int now,char *error,size_t cap,
     int (*current)(void *),void *ctx){
    (void)user;
    return G_Cod1ModelWorldAction(GSC_LOCK_LIGHT_VIS_METHOD,ref,now,error,cap,current,ctx);
}
static int R200UnlockLightVis(void *user,const GscEntityRef *ref,int now,char *error,size_t cap,
     int (*current)(void *),void *ctx){
    (void)user;
    return G_Cod1ModelWorldAction(GSC_UNLOCK_LIGHT_VIS_METHOD,ref,now,error,cap,current,ctx);
}
#endif
const GscEntityCollisionHost *G_Cod1R200CollisionHost(void) {
    static const GscEntityCollisionHost host={NULL,R200CollisionNotSolid,R200CollisionSolid,EnableGrenadeTouch,DisableGrenadeBounce
#ifdef GSC_MODEL_FLAGS_METHOD
        ,R200MakeFakeAI,R200LockLightVis,R200UnlockLightVis
#endif
    };
    return &host;
}

static int GscTestConnectPaths(void *user,const GscEntityRef *entity,int now,char *error,size_t capacity,int (*current)(void *),void *lease){
    (void)user;(void)now;
    return G_Cod1NodeGraphConnectPaths(gscTestSession,gscTestId,entity,error,capacity,current,lease);
}

static int GscTestDisconnectPaths(void*user,const GscEntityRef*entity,int now,char*error,size_t cap,int(*current)(void*),void*lease){
 /* VM time is Session-relative; native owner.time is GAME level.time. */
 (void)user;(void)now;return G_Cod1NodeGraphDisconnectPaths(gscTestSession,gscTestId,entity,level.time,error,cap,current,lease);
}
