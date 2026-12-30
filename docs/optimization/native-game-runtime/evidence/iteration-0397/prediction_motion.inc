/* Private preparation only. No spatial link, world call, clock advancement,
 * Actor write or script result. The request owner must still validate the
 * attachment and path state before using a prepared movement. */
#include "../bg_cod1_actor_immediate14.h"
#include "../bg_cod1_actor_orientation14.h"
#include "../bg_cod1_actor_body_turn14.h"

typedef struct {
    float base[3],alternate[3],look[2],body;
    int useAlternate,disabled,start,duration,now;
} C1PredictionFacing;
typedef struct {
    c1ari14Result_t root;
    float offset,base[3],alternate[3],desired;
    c1abt14Result_t body;
    c1ao14Result_t look;
    int category,physics;
    float local[3],world[3];
} C1PredictionMotion;

static int ActorPredictionOffset(float *angles,float offset) {
    float yaw=angles[2]+offset;
    if(!ActorQuantizeAngle(angles[0],angles) || !ActorQuantizeAngle(yaw,angles+1))return 0;
    angles[2]=angles[1];
    return 1;
}

/* GAME 10360 rounds z*z, norm and reciprocal independently, then
 * converts atan2 with the retail double constant. Do not normalize q2. */
static int ActorPredictionTurn(const C1PredictionFacing *in,C1PredictionMotion *p) {
    unsigned i;
    float body=in->body,current[2]={in->look[0],in->look[1]},*target;
    c1ao14Result_t shifted;
    memcpy(p->base,in->base,12);
    memcpy(p->alternate,in->alternate,12);
    if(p->category!=2 && p->category!=7) {
        float z=p->root.q2[0],w=p->root.q2[1];
        volatile float zz=z*z,norm=(float)((double)w*w+zz);
        float k;
        if(!isfinite(norm) || norm<=0)return 0;
        k=2.f/norm;
        if(!isfinite(k))return 0;
        p->offset=(float)(atan2((double)w*z*k,1.0-(double)k*zz)*57.2957763671875);
        if(!isfinite(p->offset))return 0;
    }
    if(p->offset!=0) {
        if(!ActorPredictionOffset(p->base,p->offset) ||
           !ActorPredictionOffset(p->alternate,p->offset) ||
           !ActorQuantizeAngle(body+p->offset,&body))return 0;
        current[1]+=p->offset;
        if(!C1AO14_Apply(current,NULL,0,&shifted))return 0;
        memcpy(current,shifted.look,8);
    }
    /* GAME 55840 mode 1 does not request another target producer. */
    target=in->useAlternate?p->alternate:p->base;
    p->desired=target[2];
    if(!C1ABT14_Apply(body,p->desired,in->disabled,in->start,in->duration,in->now,&p->body) ||
       !C1AO14_Apply(current,target,1,&p->look))return 0;
    p->physics=p->category==3||p->category==7?1:p->category==5?3:p->category==6?4:2;
    if(p->physics!=1) {
        float x=p->root.translation[0],y=p->root.translation[1];
        float radians=p->desired*ActorFloatFromBits(UINT32_C(0x3c8efa35));
        float sine,cosine;
#if defined(_MSC_VER) && defined(_M_IX86)
        __asm fld radians
        __asm fsincos
        __asm fstp cosine
        __asm fstp sine
#else
        return 0;
#endif
        p->local[0]=x;p->local[1]=y;
        if(p->physics>=3)p->local[2]=p->root.translation[2];
        p->world[0]=(float)((double)x*cosine-(double)y*sine);
        p->world[1]=(float)((double)x*sine+(double)y*cosine);
        p->world[2]=p->local[2];
    }
    for(i=0;i<3;i++)if(!isfinite(p->world[i]))return 0;
    return 1;
}
static int ActorPredictionCompute(const C1PredictionFacing *in,int mode,
                                  const c1ari14Result_t *root,C1PredictionMotion *out) {
#if defined(_MSC_VER) && defined(_M_IX86)
    unsigned char fp[108],discard[108];
    uint32_t mx,nearMx=0x1f80u;
    unsigned short cw=0x027f;
    C1PredictionMotion next={0};
    int ok;
    if(!in || !out || mode<0 || mode==1 || mode>7 || (mode!=7 && !root))return 0;
    next.category=mode?mode:4;
    if(mode!=7)next.root=*root;
    __asm fnsave fp
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearMx
    ok=ActorPredictionTurn(in,&next);
    __asm fnsave discard
    __asm ldmxcsr mx
    __asm frstor fp
    if(!ok)return 0;
    *out=next;
    return 1;
#else
    (void)in;(void)mode;(void)root;(void)out;return 0;
#endif
}

/* The prediction class at +268 is 1, so ENGINE 112 selects goal
 * weights. Use the live sparse rows, including their retained oldPhase.
 * No acquisition, dense mirror import or ordinary motion tick is needed.
 * This is a synchronous calculation for the caller's private output. */
static int ActorPredictionPrepareMotion(const C1GARecord *r,uint64_t frame,
                                        C1PredictionMotion *out) {
    const cod1ActorRecord_t *a;
    const cod1ActorOrientationDefaults_t *o;
    const C1ActorXAnim *owner;
    const C1AIRecord *immediate;
    C1PredictionFacing f={0};
    c1agr14Projection_t active;
    c1ari14Result_t delta;
    unsigned index;
    if(!r || !out || !frame || !cod1NativeAnimEnabled || cod1GenericOperation.busy ||
       !ActorReserveCurrent(r,frame) || !cod1ActorReserve.topology ||
       !ActorPredictionResources())return 0;
    index=r->lease.actorIndex;
    owner=cod1ActorReserve.owner;
    a=cod1Actors+index;
    o=&a->nativeData.orientation;
    /* Paths 1 and 7 need a separate route owner. Mode 8 is LerpPosition. */
    if(a->nativeMode264==1 || a->nativeMode264>=7 || a->turretMount.mounted ||
       r->detachedMG || a->defaults.allocation.cell0134>1 ||
       (!a->defaults.allocation.cell0134 && a->defaults.allocation.cell0120!=1))return 0;
    immediate=cod1ActorImmediate+index;
    f.useAlternate=a->defaults.allocation.cell0134!=0;
    if(f.useAlternate && (!immediate->knownAngle || !immediate->runtime ||
       immediate->cell0138!=a->orientAngles138[0] || immediate->cell013c!=a->orientAngles138[1] ||
       immediate->cell0140!=a->orientAngles138[2]))return 0;
    f.base[0]=o->pitch;f.base[1]=o->yaw;f.base[2]=o->yawCopy;
    memcpy(f.alternate,a->orientAngles138,12);
    f.look[0]=o->lookPitch;f.look[1]=o->lookYaw;
    f.body=g_entities[r->lease.entity.slot].r.currentAngles[1];
    f.disabled=a->nativeData.actor.zeroCells[3];
    f.start=(int)a->nativeData.actor.zeroCells[4];
    f.duration=(int)a->nativeData.actor.zeroCells[5];
    f.now=level.time;
    active.count=active.leaves=0;
    if(!MotionActiveRootNodes(r->nodes,&owner->tree,0,-1,0,1,&active) ||
       !C1ARI14_Interval(active.roots,active.leaves,active.nodes,active.count,1,&delta))return 0;
    return ActorPredictionCompute(&f,(int)a->nativeMode264,&delta,out);
}
