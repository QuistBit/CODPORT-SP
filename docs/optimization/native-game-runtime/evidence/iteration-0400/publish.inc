/* GAME 696E0 -> 52DC0, 51180 and ENGINE 449D50. Only the reserved
 * non-route path is admitted here. Prepare the sparse edits privately,
 * make movement visible before notifying and commit the new clock base
 * only after the current DObj and Actor pair have been revalidated. */
static void ActorPredictionWrite(C1GARecord *r,const C1PredictionStep *s,int ground) {
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    cod1ActorOrientationDefaults_t *o=&a->nativeData.orientation;
    C1AIRecord *p=cod1ActorImmediate+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
    const C1PredictionMotion *m=&s->motion;
    a->defaults.allocation.cell025c=m->category;
    a->scriptedController.nativeClass268=1;
    o->pitch=m->base[0];o->yaw=m->base[1];o->yawCopy=m->base[2];
    memcpy(a->orientAngles138,m->alternate,12);
    if(p->knownAngle){
        p->cell0138=a->orientAngles138[0];p->cell013c=a->orientAngles138[1];p->cell0140=a->orientAngles138[2];
    }
    memcpy(&a->desiredAngle148,&m->desired,4);a->desiredAngleUnavailable=0;
    a->nativeData.actor.zeroCells[4]=(uint32_t)m->body.start;
    a->nativeData.actor.zeroCells[5]=(uint32_t)m->body.duration;
    ent->r.currentAngles[0]=ent->r.currentAngles[2]=0;
    ent->r.currentAngles[1]=m->body.yaw;
    memcpy(a->nativeData.entity.angles,ent->r.currentAngles,12);
    o->lookPitch=m->look.look[0];o->lookYaw=m->look.look[1];
    memcpy(o->lookforward,m->look.forward,12);
    memcpy(o->lookright,m->look.right,12);
    memcpy(o->lookup,m->look.up,12);
    a->nativeData.entity.nativeEntityFlags=s->flags;
    memcpy(a->defaults.lifeWords,s->move.physics,C1AP_BYTES);
    memcpy(ent->r.currentOrigin,s->move.physics,12);
    memcpy(a->nativeData.entity.origin,s->move.physics,12);
    /* Entity +0A survives End. Actor +284 is inside the rollback image. */
    ent->s.groundEntityNum=ground;
}
static int ActorPredictionPublish(C1GARecord *r,const GscActorMethodRequest *q,uint64_t frame,void *context) {
    C1PredictionStep s;
    c1XAnimTxn_t tx;
    const cod1DObjSummary_t *model;
    C1ActorReserveFields committed={0},current={0};
    uint64_t identity,resources,revision;
    int ground,ok=0;
    /* The numerical counter is a per-call increment here, never a clock. */
    if(!ActorPredictionPhysics(r,frame,0,q,context,&s))return 0;
    if(s.ground==2046)ground=ENTITYNUM_WORLD;
    else if(s.ground==2047)ground=ENTITYNUM_NONE;
    else if(s.ground<ENTITYNUM_WORLD)ground=(int)s.ground;
    else return 0;
    model=&cod1Actors[r->lease.actorIndex].dobj.summary;
    if(!model->topologySerial || model->modelCount>COD1_DOBJ_MODELS_MAX ||
       model->skippedCount>COD1_DOBJ_MODELS_MAX-model->modelCount ||
       !ActorDObjSummaryValid(model,model->modelCount+model->skippedCount) ||
       !ActorPredictionLeaves(r) || (s.changed && !G_Cod1GamePredictionGround(q,frame,context,0)) ||
       !C1XAnimStart(&tx,&cod1ActorReserve.owner->tree))return 0;
    identity=cod1ActorReserve.identity;
    revision=cod1ActorReserve.revision;
    resources=ActorPredictionResources();
    if(!resources || !C1XAnimBegin(&tx,.05f) || revision>=UINT64_MAX-1 ||
       tx.revision>=UINT64_MAX-1 || tx.tree->serverPoseRevision>=UINT64_MAX-1 ||
       tx.tree->serial>UINT64_MAX-2*C1GA_COUNT)goto done;
    for(unsigned i=0;i<tx.count;i++) {
        const c1XAnimChange_t *e=tx.changes+i;
        unsigned n=e->ordinal;
        if(n>=C1GA_COUNT || r->notify->pending[n] || e->created ||
           (e->present && (e->row.flag.token!=r->notify->flags[n].token ||
            e->row.registrationGeneration!=r->notify->generation[n])) ||
           !ActorReserveRemember(r,n,C1XAnimGet(tx.tree,n)))goto done;
    }
    ActorPredictionWrite(r,&s,ground);
    if(s.changed) {
        ActorReserveTransfer(&committed,r,0);
        if(!G_Cod1GamePredictionGround(q,frame,context,1) ||
           !G_Cod1GamePredictionLive(q,frame,context,NULL) ||
           !ActorReserveCurrent(r,frame) || cod1GenericOperation.busy ||
           identity!=cod1ActorReserve.identity || revision!=cod1ActorReserve.revision ||
           resources!=ActorPredictionResources() || !ActorRefEqual(&q->entity,&r->lease.entity) ||
           g_entities[q->entity.slot].s.groundEntityNum!=ground)goto done;
        ActorReserveTransfer(&current,r,0);
        if(memcmp(&current,&committed,sizeof(current)))goto done;
    }
    ok=ActorReserveClock(r,frame,&tx);
done:
    C1XAnimDiscard(&tx);
    return ok;
}
