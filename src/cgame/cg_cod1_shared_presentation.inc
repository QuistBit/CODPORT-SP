/* CGAME 30016340 / 300163C0 evaluates two world trajectories. The current
 * DObj supplies model-local bones independently of these two snapshots. */
typedef struct {
    unsigned poses, blends, comparisons, worldDifferences, boneDifferences;
    float originError, angleError, bonePositionError, boneQuaternionError;
} cgspPresentationStats_t;
static cgspPresentationStats_t cgspPresentation;

static int CGSP_PlaceClient(const entityState_t *a,const centity_t *cent,
                            cod1TurretActorRenderState_t *pose) {
    const entityState_t *b=&cent->nextState;
    float f=cg.frameInterpolation;
    vec3_t nextOrigin,nextAngles;
    int j;
    BG_EvaluateTrajectory(&a->pos,cg.snap->serverTime,pose->origin);
    BG_EvaluateTrajectory(&a->apos,cg.snap->serverTime,pose->baseAngles);
    /* The actor transports stationary endpoint samples for these trajectories.
     * A pose-profile or model change does not invalidate world interpolation. */
    if(!cent->interpolate || !cg.nextSnap || cg.nextSnap->serverTime<=cg.snap->serverTime ||
       !(f>0) || !C1ATL14_Finite(f) || b->number!=a->number || b->eType!=a->eType || !b->cod1TurretActorVersion ||
       b->cod1TurretActorGeneration!=a->cod1TurretActorGeneration ||
       b->cod1TurretEpochLo!=a->cod1TurretEpochLo || b->cod1TurretEpochHi!=a->cod1TurretEpochHi ||
       ((b->eFlags^a->eFlags)&EF_TELEPORT_BIT) || (b->eFlags&EF_NODRAW))return 0;
    BG_EvaluateTrajectory(&b->pos,cg.nextSnap->serverTime,nextOrigin);
    BG_EvaluateTrajectory(&b->apos,cg.nextSnap->serverTime,nextAngles);
    for(j=0;j<3;++j){
        pose->origin[j]+=f*(nextOrigin[j]-pose->origin[j]);
        pose->baseAngles[j]=LerpAngle(pose->baseAngles[j],nextAngles[j],f);
    }
    return 1;
}

static void CGSP_PresentClient(const entityState_t *actor,cgspClockOwner_t *owner,
                               const cod1TurretActorRenderState_t *submitted) {
    cod1TurretActorRenderState_t *p=&owner->visual;
    unsigned i;
    int different=0;
    cgspPresentation.blends+=CGSP_PlaceClient(actor,&cg_entities[actor->number],p);
    owner->visualStep=cgspStep;
    ++cgspPresentation.poses;
    if(!cg_sharedDObjCompare.integer || !submitted)return;
    ++cgspPresentation.comparisons;
    for(i=0;i<3;++i){
        float xyz=fabsf(p->origin[i]-submitted->origin[i]);
        float angle=fabsf(AngleSubtract(p->baseAngles[i],submitted->baseAngles[i]));
        if(xyz>cgspPresentation.originError)cgspPresentation.originError=xyz;
        if(angle>cgspPresentation.angleError)cgspPresentation.angleError=angle;
        if(xyz||angle)different=1;
    }
    if(different)++cgspPresentation.worldDifferences;
    if(!CGSP_CompareBones(p,submitted,&cgspPresentation.bonePositionError,
                          &cgspPresentation.boneQuaternionError))++cgspPresentation.boneDifferences;
}

static void CGSP_LogPresentation(const char *reason) {
    const cgspPresentationStats_t *p=&cgspPresentation;
    CG_Printf("[shared presentation] map=%s reason=%s poses=%u blendedWorld=%u render=%d renderFallback=%u renderRefused=%u compared=%u worldDifferences=%u maxOrigin=%.8g maxAngle=%.8g boneDifferences=%u maxLocalPos=%.8g maxLocalQuat=%.8g\n",
              cgs.mapname,reason,p->poses,p->blends,cg_sharedDObjRender.integer,cgspStats.renderFallback,cgspStats.renderRefused,p->comparisons,p->worldDifferences,
              p->originError,p->angleError,p->boneDifferences,p->bonePositionError,p->boneQuaternionError);
}
