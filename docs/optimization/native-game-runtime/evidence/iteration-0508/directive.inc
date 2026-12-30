/* 69AC0 / 69DB0. Only an active invocation owns the scalar or callable.
 * Never issue an animation here. A successful admission changes the planned
 * stack. Actual entry and MAIN selection belong to the controller. */
const char*G_Cod1ActorDirective(GscSession*s,uint64_t id,const GscActorMethodRequest*q,void*context){
    cod1ActorLease_t lease;
    cod1ActorRecord_t*a;
    cod1ActorCriticalState_t plan;
    int accepted;
    if(!q || (q->method!=GSC_ACTOR_ANIM_CUSTOM && q->method!=GSC_ACTOR_PUSH_PLAYER) ||
       !G_Cod1GameSentientTake(s,id,q,context) || !ActorCriticalCapture(&q->entity,&lease) ||
       !G_Cod1GameSentientCurrent(s,id,q,context,1) || !ActorCriticalReady(&lease))
        return "directive requires a current Actor";
    a=cod1Actors+lease.actorIndex;
    if(!a->scriptedController.initialized || a->scriptedController.invalid ||
       a->scriptedController.actorSerial!=lease.serial ||
       (a->scriptedController.runtime && a->scriptedController.runtime!=q->runtime_identity) ||
       cod1ActorCriticalBusy || !ActorControllerAnimationMutationAllowed() ||
       !ActorControllerForeignMutationAllowed())return "Actor directive owner unavailable";
    if(q->invalid_operands)
        return q->method==GSC_ACTOR_ANIM_CUSTOM?"animcustom requires a current script function":
            "pushPlayer requires a boolean argument";
    if(q->method==GSC_ACTOR_PUSH_PLAYER){
        uint32_t*mask=a->defaults.lifeWords+(0x2d0-0x26c)/4;
        if(!a->dataInitialized || a->pathPlanning || (unsigned)q->operand.push_player>1)
            return "Actor movement mask unavailable";
        if(q->operand.push_player)*mask&=~UINT32_C(0x02000000);
        else *mask|=UINT32_C(0x02000000);
        return NULL;
    }
    if(!q->operand.callable.program || q->operand.callable.runtime!=q->runtime_identity ||
       q->operand.callable.module<0 || q->operand.callable.function<0)
        return "Actor function belongs to a different script instance";
    plan=ActorStateQueueKernel(a);
    accepted=Cod1ActorPlanPush(&plan,10);
    if(accepted<0)return "Actor planned stack or command capacity unavailable";
    if(accepted){
        ActorStateQueueCommit(a,&plan);
        a->custom244=q->operand.callable;
        memcpy(a->customLabel248,"<custom>",sizeof(a->customLabel248));
    }
    return NULL;
}
