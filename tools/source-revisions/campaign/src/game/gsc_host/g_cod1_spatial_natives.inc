/* isTouching tests the current body against the transformed inline model.
 * GAME 32630 selects the shape independently of automatic trigger delivery.
 * getEye is the server's unsnapped activation/aim eye, including stance/lean. */
#include "../bg_cod1_lean.h"
static int cod1SpatialNativeBusy,cod1SpatialNativeCancelled;
static int SpatialNativeOverlap(const void *a,size_t na,const void *b,size_t nb) {
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    return a&&b&&na&&nb&&(x<=y?y-x<na:x-y<nb);
}
static int SpatialNativeFinite3(const float value[3]) {
    return isfinite(value[0])&&isfinite(value[1])&&isfinite(value[2]);
}
enum { C1_TOUCH_PLAYER=1, C1_TOUCH_POINT, C1_TOUCH_ACTOR, C1_TOUCH_SPAWNER, C1_TOUCH_VEHICLE };
static int SpatialNativeBrushOwner(const GscEntityRef *ref,int kind) {
    const gentity_t *ent;int i;
    if(!ref||!EntityValidate(NULL,ref)||!ActorOwnerAllowed(ref,0))return 0;
    ent=&g_entities[ref->slot];
    if(!ent->r.linked||!ent->r.bmodel||
       !SpatialNativeFinite3(ent->r.currentOrigin)||!SpatialNativeFinite3(ent->r.currentAngles)||
       !SpatialNativeFinite3(ent->r.mins)||!SpatialNativeFinite3(ent->r.maxs)||
       (kind!=C1_TOUCH_PLAYER&&(ent->r.currentAngles[PITCH]!=0||ent->r.currentAngles[ROLL]!=0)))return 0;
    for(i=0;i<3;++i)if(ent->r.maxs[i]<ent->r.mins[i])return 0;
    /* Body reads use the current BSP constructor record. Trigger channels
     * govern automatic delivery, even a zero channel mask can own a brush. */
    if((kind==C1_TOUCH_ACTOR||kind==C1_TOUCH_SPAWNER||kind==C1_TOUCH_VEHICLE)&&
       EntityControlInlineModel(ent)&&G_Cod1PathTriggerRole(ref))return 1;
    if(!ent->r.contents)return 0;
    if(ent->classname&&!strcmp(ent->classname,"script_brushmodel"))return EntityVisibilityEligible(ent);
    return (kind==C1_TOUCH_PLAYER||kind==C1_TOUCH_POINT)&&(EntityTriggerOriginEligible(ent)||
        (kind==C1_TOUCH_POINT&&EntityControlInlineModel(ent)&&
         G_Cod1DamageTriggerThreadCurrent(ref,ref->generation)));
}
static int SpatialNativeBrush(const GscEntityRef *ref) {
    return SpatialNativeBrushOwner(ref,C1_TOUCH_PLAYER);
}
static int SpatialNativeBounds(const gentity_t *ent,const playerState_t *ps,
    float mins[3],float maxs[3]) {
    int i;volatile float extent[3];
    if(!ent->r.linked||!SpatialNativeFinite3(ps->origin)||
       !SpatialNativeFinite3(ent->r.mins)||!SpatialNativeFinite3(ent->r.maxs))return 0;
    for(i=0;i<3;++i) {
        if(ent->r.maxs[i]<=ent->r.mins[i])return 0;
        extent[i]=ent->r.maxs[i]-ent->r.mins[i];if(!isfinite(extent[i]))return 0;
        mins[i]=ps->origin[i]+ent->r.mins[i];maxs[i]=ps->origin[i]+ent->r.maxs[i];
    }
    /* Native v59 vertical-capsule admission; other shapes would silently
     * select the retained legacy collision fallback in CM_TraceV59Internal. */
    return extent[0]==extent[1]&&
        SpatialNativeFinite3(mins)&&SpatialNativeFinite3(maxs);
}
static int SpatialNativeEyeValid(const gentity_t *ent,const playerState_t *ps) {
    return SpatialNativeFinite3(ent->s.pos.trBase)&&SpatialNativeFinite3(ps->origin)&&
        SpatialNativeFinite3(ps->viewangles)&&isfinite(ps->mins[2])&&
        isfinite(ps->cod1EyeHeight)&&isfinite(ps->leanf)&&
        (BG_Cod1LeanActive(ps)?(ps->leanf>=-1&&ps->leanf<=1):ps->leanf==0);
}
static int SpatialNativeLease(uint64_t epoch,int hostTime,
    int (*current)(void *),void *lease) {
    return !cod1SpatialNativeCancelled&&current&&current(lease)&&
        !cod1SpatialNativeCancelled&&epoch&&G_Cod1EntityMapEpoch()==epoch&&
        cod1EntityReady&&!level.spawning&&!level.restarted&&level.time==hostTime&&
        G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER;
}
static int SpatialNativeSnapshots(const GscEntityRef *player,const gentity_t *playerBefore,
    const playerState_t *psBefore,const GscEntityRef *brush,const gentity_t *brushBefore) {
    if(!PlayerNativePlayer(player)||g_entities[player->slot].client!=playerBefore->client||
       memcmp(playerBefore,&g_entities[player->slot],sizeof(*playerBefore))||
       memcmp(psBefore,&g_entities[player->slot].client->ps,sizeof(*psBefore)))return 0;
    return !brush||(SpatialNativeBrush(brush)&&
        !memcmp(brushBefore,&g_entities[brush->slot],sizeof(*brushBefore)));
}
/* GAME 32630 swaps a brush receiver to the model side. Script origins
 * initialized by 39850 carry neither the capsule flag nor local extents.
 * Even a zero-volume point must go through the transformed inline model. */
static int SpatialNativeOriginPoint(const GscEntityRef *ref) {
    const gentity_t *o;
    int i;
    if(!ref || ref->slot<MAX_CLIENTS || !EntityValidate(NULL,ref) ||
       !ActorOwnerAllowed(ref,0) || !EntityLinkCapable(ref) || ScriptMotionParent(ref))return 0;
    o=g_entities+ref->slot;
    if(!o->classname || strcmp(o->classname,"script_origin") ||
       !o->r.linked || o->s.modelindex || (o->r.svFlags&SVF_CAPSULE) ||
       !SpatialNativeFinite3(o->r.currentOrigin))return 0;
    for(i=0;i<3;i++)if(o->r.mins[i]!=0.0f || o->r.maxs[i]!=0.0f)return 0;
    return 1;
}
typedef struct {
    cod1ActorLease_t lease;
    uint64_t spawner;
    GscTreeModel vehicle;
    uint32_t serverFlags,contents,team;
    int alive;
    float standingTop;
} C1TouchOwner;
static int SpatialNativeBodyOwner(const GscEntityRef *ref,C1TouchOwner *owner) {
    const cod1ActorRecord_t *a;
    const cod1ActorNativeEntityDefaults_t *body;
    const gentity_t *e;
    memset(owner,0,sizeof(*owner));
    if(SpatialNativeOriginPoint(ref))return C1_TOUCH_POINT;
    /* axis_dead checks unspawned reinforcements as well as living actors.
     * The BSP registry owns an unlinked, zero-volume point. Read the
     * current position after setorigin and keep the intake across CM. */
    if((owner->spawner=G_Cod1SpawnerIntakeIdentity(ref))!=0){
        cod1SpawnerSnapshot_t spawner;
        if(!EntityValidate(NULL,ref)||!ActorOwnerAllowed(ref,0)||
           !G_Cod1SpawnerRead(ref,&spawner,NULL,0))return 0;
        e=g_entities+ref->slot;
        if((e->r.svFlags&SVF_CAPSULE)||!SpatialNativeFinite3(e->r.currentOrigin)||
           memcmp(e->r.currentOrigin,spawner.origin,sizeof(spawner.origin)))return 0;
        for(int i=0;i<3;i++)if(e->r.mins[i]!=0.0f||e->r.maxs[i]!=0.0f)return 0;
        owner->team=spawner.team;
        return C1_TOUCH_SPAWNER;
    }
    if(!EntityValidate(NULL,ref)||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL)return 0;
    e=g_entities+ref->slot;
    /* A delayed trigger check uses the live hull at its current origin.
     * Pin the controller and model across CM, even if the slot is reused. */
    if(e->classname&&!strcmp(e->classname,"script_vehicle")){
        if(!ActorOwnerAllowed(ref,0)||!e->r.linked||e->r.bmodel||(e->r.svFlags&SVF_CAPSULE)||
           !G_Cod1VehicleScriptSnapshot(ref,&owner->vehicle,NULL))return 0;
        return C1_TOUCH_VEHICLE;
    }
    /* A pending SET 6 can still belong to getaiarray. ActorClockLease checks
     * both reverse indices and requires a real death lifetime in that case. */
    if(!ActorClockLease(ref,&owner->lease))return 0;
    a=cod1Actors+owner->lease.actorIndex;body=&a->nativeData.entity;
    if(!a->spatial.linked||!e->r.linked||e->r.bmodel||e->client||body->nativeKind!=11||
       e->health!=body->health||!!a->alive!=(e->health>0)||
       !VectorCompare(body->origin,e->r.currentOrigin)||!VectorCompare(body->mins,e->r.mins)||
       body->maxs[0]!=e->r.maxs[0]||body->maxs[1]!=e->r.maxs[1])return 0;
    /* MotionCourseHull can relink a shorter hull while retaining its
     * standing maximum. The linked shape is authoritative for contact. */
    owner->standingTop=a->motion.standingTop;
    if(owner->standingTop){
        if(!a->motion.active||!isfinite(owner->standingTop)||body->maxs[2]!=owner->standingTop||
           !(e->r.maxs[2]<owner->standingTop))return 0;
    }else if(body->maxs[2]!=e->r.maxs[2])return 0;
    owner->serverFlags=body->nativeServerFlags;owner->contents=body->nativeContents;
    owner->alive=a->alive;
    owner->team=cod1Sentients[owner->lease.sentientIndex].defaults.team;
    return C1_TOUCH_ACTOR;
}
static int SpatialNativeBodyContact(const GscSpatialNativeRequest *input,
    const GscSpatialNativeRequest *captured,GscSpatialNativeResult *output,
    int (*current)(void *),void *lease) {
    const GscEntityRef *body=&captured->receiver,*brush=&captured->other;
    C1TouchOwner owner,check;
    gentity_t before,model;
    GscSpatialNativeResult result;
    vec3_t mins,maxs,expectedMin,expectedMax;
    int i,hit,kind,capsule,now=level.time;
    uint64_t epoch=G_Cod1EntityMapEpoch();
    kind=SpatialNativeBodyOwner(body,&owner);
    if(!kind){
        body=&captured->other;brush=&captured->receiver;
        kind=SpatialNativeBodyOwner(body,&owner);
    }
    if(!kind||!SpatialNativeBrushOwner(brush,kind))return 0;
    before=g_entities[body->slot];model=g_entities[brush->slot];
    capsule=(owner.serverFlags&COD1_SPATIAL_NATIVE_CAPSULE_FLAG)!=0;
    for(i=0;i<3;i++){
        mins[i]=expectedMin[i]=before.r.currentOrigin[i]+before.r.mins[i];
        maxs[i]=expectedMax[i]=before.r.currentOrigin[i]+before.r.maxs[i];
        if(!isfinite(mins[i])||!isfinite(maxs[i])||
           ((kind==C1_TOUCH_ACTOR||kind==C1_TOUCH_VEHICLE)&&(!(mins[i]<maxs[i])||!isfinite(mins[i]+maxs[i])||
            !isfinite(before.r.maxs[i]-before.r.mins[i]))))return 0;
    }
    if(capsule&&before.r.maxs[0]-before.r.mins[0]!=before.r.maxs[1]-before.r.mins[1])return 0;
    cod1SpatialNativeBusy=1;cod1SpatialNativeCancelled=0;
    for(i=0;i<2;++i){
        if(!SpatialNativeLease(epoch,now,current,lease)||memcmp(input,captured,sizeof(*input))||
           SpatialNativeBodyOwner(body,&check)!=kind||memcmp(&owner,&check,sizeof(owner))||
           !SpatialNativeBrushOwner(brush,kind)||memcmp(&before,g_entities+body->slot,sizeof(before))||
           memcmp(&model,g_entities+brush->slot,sizeof(model))||
           memcmp(expectedMin,mins,sizeof(mins))||memcmp(expectedMax,maxs,sizeof(maxs)))goto refused;
        if(i==0){
            hit=capsule?(int)trap_EntityContactCapsule(mins,maxs,g_entities+brush->slot):
                        (int)trap_EntityContact(mins,maxs,g_entities+brush->slot);
            if(hit!=0&&hit!=1)goto refused;
            memset(&result,0,sizeof(result));
            result.kind=GSC_SPATIAL_RESULT_INT;result.value=hit;
        }
    }
    *output=result;cod1SpatialNativeBusy=0;return 1;
refused:
    cod1SpatialNativeBusy=0;return 0;
}
static int SpatialNativeInvoke(void *user,const GscSpatialNativeRequest *input,
    GscSpatialNativeResult *output,char *error,size_t size,
    int (*current)(void *),void *lease) {
    GscSpatialNativeRequest request;GscSpatialNativeResult result;
    GscEntityRef player,brush;gentity_t playerBefore,brushBefore;playerState_t psBefore;
    vec3_t mins,maxs,zero={0,0,0};uint64_t epoch;int hostTime,contact,hasBrush=0;
    (void)user;
    if(cod1SpatialNativeBusy) {
        cod1SpatialNativeCancelled=1;
        EntityError(error,size,"spatial native callback reentry refused");return 0;
    }
    if(!input||!output||!current||
       SpatialNativeOverlap(input,sizeof(*input),output,sizeof(*output))||
       SpatialNativeOverlap(input,sizeof(*input),error,size)||
       SpatialNativeOverlap(output,sizeof(*output),error,size))return 0;
    request=*input;memset(&result,0,sizeof(result));memset(&brush,0,sizeof(brush));
    if(request.now_ms<0)goto refuse;
    if(request.kind==GSC_SPATIAL_GET_EYE) {
        if(request.other.epoch||request.other.slot||request.other.generation||
           !PlayerNativePlayer(&request.receiver))goto refuse;
        player=request.receiver;
    } else if(request.kind==GSC_SPATIAL_IS_TOUCHING) {
        if(PlayerNativePlayer(&request.receiver)&&SpatialNativeBrush(&request.other)) {
            player=request.receiver;brush=request.other;
        } else if(PlayerNativePlayer(&request.other)&&SpatialNativeBrush(&request.receiver)) {
            player=request.other;brush=request.receiver;
        } else {
            if(SpatialNativeBodyContact(input,&request,output,current,lease))return 1;
            EntityError(error,size,"isTouching requires a current actor, vehicle, spawner, point or player and a linked inline brush");return 0;
        }
        hasBrush=1;brushBefore=g_entities[brush.slot];
    } else goto refuse;
    playerBefore=g_entities[player.slot];psBefore=playerBefore.client->ps;
    if(hasBrush?!SpatialNativeBounds(&playerBefore,&psBefore,mins,maxs):
        !SpatialNativeEyeValid(&playerBefore,&psBefore))goto refuse;
    epoch=G_Cod1EntityMapEpoch();hostTime=level.time;
    cod1SpatialNativeBusy=1;cod1SpatialNativeCancelled=0;
    if(!SpatialNativeLease(epoch,hostTime,current,lease)||
       memcmp(input,&request,sizeof(request))||
       !SpatialNativeSnapshots(&player,&playerBefore,&psBefore,
            hasBrush?&brush:NULL,hasBrush?&brushBefore:NULL))goto busyRefuse;
    if(hasBrush) {
        /* Linked damage triggers follow the vehicle's full transform.
         * Only a brush-only model has a native tilted capsule solver.
         * The extra import cannot authorize a different brush or body. */
        if(brushBefore.r.currentAngles[PITCH]!=0||brushBefore.r.currentAngles[ROLL]!=0) {
            if(!(maxs[0]>mins[0])||!(maxs[1]>mins[1])||!(maxs[2]>mins[2])||
               trap_Cod1InlineBrushModel(brushBefore.s.modelindex)!=1||
               !SpatialNativeLease(epoch,hostTime,current,lease)||
               memcmp(input,&request,sizeof(request))||
               !SpatialNativeSnapshots(&player,&playerBefore,&psBefore,&brush,&brushBefore))goto busyRefuse;
        }
        contact=(int)trap_EntityContactCapsule(mins,maxs,&g_entities[brush.slot]);
        if(contact!=0&&contact!=1)goto busyRefuse;
        result.kind=GSC_SPATIAL_RESULT_INT;result.value=contact;
    } else {
        CalcMuzzlePointForActivate(&g_entities[player.slot],zero,zero,zero,result.vector);
        if(!SpatialNativeFinite3(result.vector))goto busyRefuse;
        result.kind=GSC_SPATIAL_RESULT_VECTOR;
    }
    if(!SpatialNativeLease(epoch,hostTime,current,lease)||
       memcmp(input,&request,sizeof(request))||
       !SpatialNativeSnapshots(&player,&playerBefore,&psBefore,
            hasBrush?&brush:NULL,hasBrush?&brushBefore:NULL))goto busyRefuse;
    *output=result;cod1SpatialNativeBusy=0;return 1;
busyRefuse:
    cod1SpatialNativeBusy=0;
refuse:
    EntityError(error,size,"spatial read requires current player eye or linked native vertical-capsule/player versus CoD brush/trigger geometry");return 0;
}
const GscSpatialNativeHost *G_Cod1SpatialNativeHost(void) {
    static const GscSpatialNativeHost host={NULL,SpatialNativeInvoke};return &host;
}
