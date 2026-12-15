static int ActorCriticalCallCurrent(const cod1ActorLease_t*l,int now,const GscActorCriticalCall*q){
 return q->current(q->context)==1&&level.time==now&&cod1EntityReady&&!level.spawning&&!level.restarted&&
     ActorLeaseValid(l)&&cod1Actors[l->actorIndex].criticalBusy;
}
