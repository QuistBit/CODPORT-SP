/* This receipt only keeps the existing tree clock attached. It cannot
 * select a MAIN source, supply a navigation lease or authorize GSC SET. */
static int ActorOrdinarySourceCurrent(const C1GARecord*);
static int ActorRecordClockMatches(const C1GARecord*r,const C1NormalRecord*n){
 const cod1ActorRecord_t*a;const cod1ActorScriptedController_t*m;
 if(!r||!n||!n->clockSelection||r->lease.actorIndex>=COD1_ACTOR_CAPACITY||
    !ActorOrdinarySourceCurrent(r)||memcmp(&n->lease,&r->lease,sizeof(r->lease))||
    n->runtime!=r->runtime||n->catalog!=r->catalog||n->resources!=cod1ScriptedResources.revision||
    n->clockResources!=cod1LocoResources.revision||n->clockIdentity!=r->notify->ownerIdentity)return 0;
 a=cod1Actors+r->lease.actorIndex;m=&a->scriptedController;
 return m->selectionSerial==n->clockSelection&&m->currentSource==n->clockSource&&
        a->scriptedAux.actorSerial==r->lease.serial;
}
static int ActorRecordClockState(const C1GARecord*r){
 const C1NormalRecord*n;unsigned i;
 if(!r||(i=r->lease.actorIndex)>=COD1_ACTOR_CAPACITY||
    !(n=cod1NormalRecords[i])||!n->clockSelection)return 0;
 return n->present&&n->revision&&cod1Actors[i].scriptedAux.record==FRESH_AUX_OWNED&&
        ActorRecordClockMatches(r,n)?1:-1;
}
static int ActorRecordClockCapture(C1NormalRecord*n,const C1GARecord*r){
 const cod1ActorScriptedController_t*m;
 if(!r||r->lease.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 if(!ActorOrdinaryClockOwner(r)){
  m=&cod1Actors[r->lease.actorIndex].scriptedController;
  return !(m->selectionSerial&&m->nativeClass268==1&&(m->currentSource==1||m->currentSource==2));
 }
 m=&cod1Actors[r->lease.actorIndex].scriptedController;
 n->clockSelection=m->selectionSerial;n->clockSource=m->currentSource;
 n->clockIdentity=r->notify->ownerIdentity;n->clockResources=cod1LocoResources.revision;
 return n->clockIdentity&&ActorRecordClockMatches(r,n);
}
