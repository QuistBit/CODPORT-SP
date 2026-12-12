/* GAME 31F30. This statement creates a fresh game entity. It can run
 * during the death script and does not consume the Actor's held reference,
 * cached preparation or count. The common factory owns publication. */
static cod1ActorGrenadeResult_t ActorGrenadeManual(const cod1ActorLease_t *receiver,
    const GscActorMethodRequest *q,int (*current)(void *),void *context) {
    cod1ActorGrenadeCall_t call={0};
    cod1NativeGrenadeRequest_t create={0};
    cod1ActorRecord_t *actor;
    GscEntityRef created={0};
    const cwDef_t *definition;
    double ticks;
    int index;
    cod1ActorGrenadeResult_t result=COD1_ACTOR_GRENADE_UNAVAILABLE;
    if(!ActorLeaseValid(receiver) || receiver->kind!=COD1_ACTOR_LEASE_ACTOR ||
        !cod1EntityReady || level.spawning || level.restarted || !current ||
        q->now_ms!=level.time || cod1ActorEngineSceneBusyEpoch==receiver->entity.epoch ||
        !C1AG_FiniteVector(q->operand.manual.origin) || !C1AG_FiniteVector(q->operand.manual.motion) ||
        (unsigned)q->operand.manual.has_time>1)return result;
    /* Binary32 VM scalar, extended product, then truncation toward zero. */
    ticks=q->operand.manual.has_time?(double)q->operand.manual.seconds*1000.0:5000.0;
    if(!isfinite(ticks) || ticks>=2147483648.0 || ticks<=-2147483649.0)return result;
    actor=cod1Actors+receiver->actorIndex;
    if(!actor->nativeDataInitialized || actor->grenadePreparation.busy)return result;
    call.actor=*receiver;
    call.now=level.time;
    call.manual=1;
    call.current=current;
    call.context=context;
    call.weaponIndex=actor->trainingFields.grenadeWeaponIndex;
    create.owner=receiver->entity;
    create.fuseMsec=(int)ticks;
    memcpy(create.origin,q->operand.manual.origin,sizeof(create.origin));
    memcpy(create.velocity,q->operand.manual.motion,sizeof(create.velocity));
    actor->grenadePreparation.busy=1;
    index=ActorGrenadeWeapon(&call);
    if(index>=0 && (definition=CW_Get(index))!=NULL){
        create.definition=index;
        create.revision=call.weaponRevision;
        create.resourceHash=definition->hash;
        if(G_Cod1NativeGrenadeCreate(&create,&created,ActorGrenadeCurrent,&call))
            result=COD1_ACTOR_GRENADE_READY;
    }
    ActorGrenadeEnd(&call);
    return result;
}
