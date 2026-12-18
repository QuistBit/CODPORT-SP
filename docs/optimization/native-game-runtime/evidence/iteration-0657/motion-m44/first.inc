/* Include privately after g_cod1_actor_orientation.inc. No publication.
 * Caller holds the first fresh entity visitor throughout. This returns
 * a conditional 5/7 value only and cannot establish the choice. */
enum { M44_OWNER=1, M44_PHASE, M44_CLOCK, M44_POSE, M44_TARGET, M44_AIM, M44_OK };
typedef struct {
    int status;
    uint32_t movementMode, request[3], primary[3], desired;
    c1abt14Result_t body;
    c1ao14Result_t aim;
} M44Projection;

static M44Projection M44FirstHeld(const cod1ActorLease_t *held,int now,int frame) {
    M44Projection p={0};
    cod1ActorLease_t live;
    const cod1ActorRecord_t *a;
    const cod1ActorOrientationDefaults_t *o;
    const C1AOClock *clock;
    const gentity_t *e;
    uint32_t bits,q[5];
    float target[2],look[2];
    p.status=M44_OWNER;
    if(!held || now<=0 || now!=level.time || frame!=level.framenum ||
       !G_Cod1ActorReserveSettled() || cod1OrientationCall || cod1OrientationSerial==UINT64_MAX ||
       !ActorGoalLease(&held->entity,&live) || memcmp(&live,held,sizeof(live)))return p;
    a=cod1Actors+live.actorIndex;
    o=&a->nativeData.orientation;
    clock=cod1OrientationClocks+live.actorIndex;
    e=g_entities+live.entity.slot;
    p.status=M44_PHASE;
    if(!a->dataInitialized || !a->placedInitAttempted || !a->placedTargetApplied ||
       !a->positionPostinit || !a->scriptedController.entered ||
       !a->scriptedController.initialized || a->scriptedController.invalid ||
       a->scriptedController.selectionSerial || a->critical.command_count ||
       a->critical.top || a->critical.stack[0]!=4 || a->turretMount.mounted ||
       a->defaults.allocation.cell0120!=1 || a->defaults.allocation.cell0134 ||
       a->defaults.allocation.cell025c || a->defaults.pathWords[(0x6f4-0x374)/4] ||
       a->motion.busy || a->motion.active || a->motion.moving ||
       a->nativeData.actor.zeroCells[3] || a->nativeData.actor.zeroCells[4] ||
       a->nativeData.actor.zeroCells[5])return p;
    p.status=M44_CLOCK;
    if(a->orientBodyTick || clock->active || clock->tick || clock->runtime || clock->catalog ||
       clock->lease.serial || clock->lease.kind || clock->lease.entity.epoch ||
       clock->lease.entity.generation || clock->lease.entity.slot ||
       clock->lease.actorIndex || clock->lease.sentientIndex)return p;
    p.status=M44_POSE;
    if(!e->r.linked || e->r.bmodel || e->r.currentAngles[0]!=0 || e->r.currentAngles[2]!=0 ||
       memcmp(e->r.currentAngles,a->nativeData.entity.angles,12) ||
       memcmp(e->s.apos.trBase,a->nativeData.entity.angleTrajectory,12) ||
       memcmp(e->r.currentAngles,e->s.apos.trBase,12))return p;
    p.status=M44_TARGET;
    memcpy(&bits,&cod1Sentients[live.sentientIndex].defaults.cell0020,4);
    if(!C1AI14_OrientAngle(bits,q))return p;
    /* +120 remains 5 in the projected selection. Use only +124/+128/+12C. */
    memcpy(target,q+1,8);
    if(!C1ABT14_Apply(e->r.currentAngles[1],target[1],0,0,0,now,&p.body))return p;
    p.status=M44_AIM;
    look[0]=o->lookPitch;look[1]=o->lookYaw;
    if(!C1AO14_Apply(look,target,1,&p.aim))return p;
    p.movementMode=1; /* +2AC. +298..+2A0 all zero in the initialized result. */
    memcpy(p.primary,q+1,12);
    p.desired=q[3];
    p.status=M44_OK;
    return p;
}
