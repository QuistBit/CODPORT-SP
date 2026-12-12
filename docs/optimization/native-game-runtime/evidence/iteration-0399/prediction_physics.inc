/* GAME 51352..516D9. Synchronous private stage only. No script admission,
 * animation step, graph acquisition, Actor write, notify or DObj dispatch. */
#include "../bg_cod1_actor_move_api.h"
#include "../g_cod1_navigation_world.h"
#include "../g_cod1_actor_read_phase.h"

typedef int (*C1PredictionFind)(void *,const float *,C1PredictionNodes *);
typedef struct {
    C1PredictionMotion motion;
    C1APMovement move;
    unsigned flags,ground;
    int changed;
} C1PredictionStep;

static int ActorPredictionRecover(unsigned char *p,const float *origin,C1PredictionFind find,void *ctx) {
    C1PredictionNodes nodes={0};
    float center[3],best=0,dz=0;
    unsigned i;
    memcpy(center,origin,12);
    if(!find || !find(ctx,center,&nodes) || nodes.count>64 || memcmp(center,origin,12))return 0;
    if(!nodes.count)return 1;
    for(i=0;i<nodes.count;++i) {
        const float *point=nodes.xyz[i];
        volatile float x,y,z,d;
        if(!C1APVec(point))return 0;
        x=point[0]-center[0];y=point[1]-center[1];z=point[2]-center[2];
        d=(float)(((double)z*z+(double)y*y)+(double)x*x);
        /* GAME replaces the incumbent on equality, including the tail. */
        if(!i || d<=best){best=d;dz=z;}
    }
    if(dz>8)dz=8;
    else if(dz<0)dz=dz < -18 ? -8.f : 0.f;
    memcpy(p,center,8);
    C1APSetF(p,8,(float)((double)center[2]+dz));
    C1APSetU(p,0x14,0);
    return 1;
}
static int ActorPredictionSolve(C1PredictionStep *stage,const unsigned char *life,const float *origin,
                                 unsigned flags,float gravity,unsigned counter,C1APQuery query,void *ctx,
                                 C1PredictionFind find,void *graph) {
    unsigned char input[C1AP_BYTES],local[C1AP_LOCAL_BYTES]={0};
    unsigned old=C1APS(life,0x18);
    memcpy(input,life,sizeof(input));
    memcpy(input,origin,12);
    memcpy(input+0x2c,stage->motion.world,12);
    C1APSetU(input,0x40,stage->motion.physics);
    C1APSetF(input,0x44,gravity);
    stage->flags=flags&~UINT32_C(12);
    if(!C1APMove(&stage->move,input,local,counter,query,ctx))return 0;
    if(!stage->move.result) {
#if defined(_MSC_VER) && defined(_M_IX86)
        unsigned char fp[108],discard[108];
        unsigned mx,nearMx=0x1f80;
        unsigned short cw=0x027f;
        int ok;
        __asm fnsave fp
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearMx
        ok=ActorPredictionRecover(stage->move.physics,origin,find,graph);
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor fp
        if(!ok)return 0;
#else
        return 0;
#endif
    }
    C1APSetU(stage->move.physics,0x40,0);
    stage->ground=C1APS(stage->move.physics,0x18);
    stage->changed=stage->ground!=old;
    return 1;
}

typedef struct {
    const GscActorMethodRequest *request;
    void *context;
    C1PredictionStamp stamp;
    const C1GARecord *r;
    C1ActorReserveFields fields;
    uint64_t frame,world,resources,identity,receipt,tree,topology;
    cod1ActorLease_t lease;
    int now;
    float gravity,look[2];
    unsigned flags,turn[3];
} C1PredictionRead;
static int ActorPredictionReadCurrent(const C1PredictionRead *c) {
    C1ActorReserveFields f={0};
    const cod1ActorRecord_t *a;
    const gentity_t *ent;
    const C1EntityLink *link;
    if(!ActorReserveCurrent(c->r,c->frame) || cod1GenericOperation.busy ||
       c->now!=level.time || c->gravity!=g_gravity.value || cod1EntityLinkBusy ||
       !c->resources || c->resources!=ActorPredictionResources() ||
       c->identity!=cod1ActorReserve.identity || c->receipt!=cod1ActorReserve.receipt ||
       c->tree!=cod1ActorReserve.treeRevision || c->topology!=cod1ActorReserve.topology ||
       memcmp(&c->lease,&c->r->lease,sizeof(c->lease)))return 0;
    a=cod1Actors+c->lease.actorIndex;
    ent=g_entities+c->lease.entity.slot;
    link=cod1EntityLinks+c->lease.entity.slot;
    /* Structural attachment is independent of r.linked (spatial registration).
     * Actor attachment ownership is not yet supported in this host. */
    if(link->owner.epoch || link->parent.epoch || ent->tagParent || ent->tagName ||
       a->turretMount.mounted || c->r->detachedMG || !a->dataInitialized ||
       /* Death keeps its allocation. The two projections must agree and
        * the reserved life image must remain stable through every query. */
       (unsigned)a->alive>1 || (unsigned)a->alive!=a->defaults.lifeWords[0x38/4] ||
       c->flags!=a->nativeData.entity.nativeEntityFlags ||
       c->look[0]!=a->nativeData.orientation.lookPitch || c->look[1]!=a->nativeData.orientation.lookYaw ||
       memcmp(c->turn,a->nativeData.actor.zeroCells+3,sizeof(c->turn)))return 0;
    ActorReserveTransfer(&f,c->r,0);
    return !memcmp(&c->fields,&f,sizeof(f));
}
static int ActorPredictionBoundNodes(void *ctx,const float *center,C1PredictionNodes *out) {
    C1PredictionRead *c=ctx;
    if(!c->world || c->stamp.receipt || !ActorPredictionReadCurrent(c))return 0;
    *out=G_Cod1GamePredictionNodes(c->request,c->frame,c->context,center);
    if(!out->stamp.receipt || !ActorPredictionReadCurrent(c))return 0;
    c->stamp=out->stamp;
    return 1;
}
static int ActorPredictionTrace(void *ctx,const float *start,const float *end,const float *lo,
                                 const float *hi,int pass,unsigned mask,C1APTrace *out) {
    C1PredictionRead *c=ctx;
    cod1SpatialTraceQuery_t q={0},sent;
    trace_t tr={0};
    if(pass!=(int)c->lease.entity.slot || (mask!=0x2820011 && mask!=0x820011))return 0;
    /* Acquire lazily. Stationary and direct movement need no world scan. */
    if(!c->world && (!G_Cod1NavigationWorldBegin(0x2820011,&c->world) ||
       !c->world || !ActorPredictionReadCurrent(c)))return 0;
    q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
    q.passEntity[0]=pass;q.passEntity[1]=ENTITYNUM_NONE;q.contentsMask=mask;
    memcpy(q.start,start,12);memcpy(q.end,end,12);memcpy(q.mins,lo,12);memcpy(q.maxs,hi,12);
    sent=q;
    if(trap_Cod1SpatialCapsuleTrace(&sent,&tr)!=COD1_SPATIAL_OK || memcmp(&sent,&q,sizeof(q)) ||
       !G_Cod1NavigationWorldCurrent(c->world) || !ActorPredictionReadCurrent(c) ||
       tr.entityNum<0 || tr.entityNum>ENTITYNUM_NONE ||
       (unsigned)tr.allsolid>1 || (unsigned)tr.startsolid>1)return 0;
    out->fraction=tr.fraction;memcpy(out->end,tr.endpos,12);memcpy(out->normal,tr.plane.normal,12);
    out->allsolid=(uint8_t)tr.allsolid;out->startsolid=(uint8_t)tr.startsolid;
    out->surface=tr.surfaceFlags;out->contents=tr.contents;
    out->entity=tr.entityNum==ENTITYNUM_WORLD?2046:tr.entityNum==ENTITYNUM_NONE?2047:(uint16_t)tr.entityNum;
    return 1;
}
/* Private stack output only. No script success before publication. */
static int ActorPredictionPhysics(const C1GARecord *r,uint64_t frame,unsigned counter,
                                  const GscActorMethodRequest *q,void *context,C1PredictionStep *out) {
    C1PredictionRead c={0};
    C1PredictionStep next={0};
    const cod1ActorRecord_t *a;
    const unsigned char *life=c.fields.image+0x10;
    float origin[3];
    int ok;
    if(!out || !q || !context || !r || q->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES ||
       q->runtime_identity!=r->runtime || !ActorRefEqual(&q->entity,&r->lease.entity) ||
       q->now_ms!=level.time || !ActorPredictionPrepareMotion(r,frame,&next.motion))return 0;
    c.request=q;c.context=context;
    c.r=r;c.frame=frame;c.lease=r->lease;c.now=level.time;c.gravity=g_gravity.value;
    c.resources=ActorPredictionResources();c.identity=cod1ActorReserve.identity;
    c.receipt=cod1ActorReserve.receipt;c.tree=cod1ActorReserve.treeRevision;c.topology=cod1ActorReserve.topology;
    a=cod1Actors+c.lease.actorIndex;
    c.flags=a->nativeData.entity.nativeEntityFlags;
    c.look[0]=a->nativeData.orientation.lookPitch;c.look[1]=a->nativeData.orientation.lookYaw;
    memcpy(c.turn,a->nativeData.actor.zeroCells+3,sizeof(c.turn));
    ActorReserveTransfer(&c.fields,r,0);
    memcpy(origin,c.fields.image+0x144,12);
    if(!G_Cod1GamePredictionCurrent(q,frame,context) || !ActorPredictionReadCurrent(&c) || C1APU(life,0x3c)!=c.lease.entity.slot ||
       C1APU(life,0x48)!=50 || C1APU(life,0x64)!=0x2820011)return 0;
    ok=ActorPredictionSolve(&next,life,origin,c.flags,c.gravity,counter,ActorPredictionTrace,&c,ActorPredictionBoundNodes,&c);
    if(c.world) {
        if(ok && !next.move.result)ok=G_Cod1NavigationWorldCurrent(c.world);
        G_Cod1NavigationWorldEnd(c.world);
    }
    if(!ok || !G_Cod1GamePredictionLive(q,frame,context,next.move.result?NULL:&c.stamp) ||
       !ActorPredictionReadCurrent(&c))return 0;
    *out=next;
    return 1;
}
