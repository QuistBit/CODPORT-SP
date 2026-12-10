/* Original registered animation commands precede the dedicated clock step.
 * Only a live native-frame VM context may borrow that closed committed owner
 * for a synchronous command. The generic transaction still owns staging,
 * pure mutation, actual provider closure and final publication. */
static void ActorPhaseCommandResources(uint64_t out[5]){
 out[0]=cod1GenericLookRevision;out[1]=cod1FaceResources.revision;
 out[2]=cod1ScriptedResources.revision;out[3]=cod1JumperResources.revision;
 out[4]=cod1LocoResources.revision;
}
static int ActorPhaseCommandCurrent(const C1GARecord*r,int now,const C1ActorPhaseCommand*command){
 cod1ActorReadPhase_t phase;cod1ActorLease_t lease;const C1FaceFrame*f;uint64_t resources[5];
 if(!r||!command||now!=level.time||!G_Cod1GscActorReadPhase(&phase)||
    memcmp(&phase,&command->phase,sizeof(phase))||phase.now!=now||phase.epoch!=cod1EntityEpoch||
    !ActorGoalLease(&r->lease.entity,&lease)||lease.actorIndex>=COD1_ACTOR_CAPACITY||
    r!=cod1GenericActors+lease.actorIndex||memcmp(&lease,&command->header.lease,sizeof(lease))||
    !ActorGenericReadOwnerCurrent(r,&command->header,command->identity)||
    r->detachedMG||cod1Actors[lease.actorIndex].turretMount.mounted||
    r->tick!=phase.previousTime||r->tick>=now)return 0;
 f=cod1FaceFrames+lease.actorIndex;
 if(!f->selected||f->open||f->poisoned||f->count||f->done!=command->done||f->tick!=r->tick||
    memcmp(&f->lease,&lease,sizeof(lease))||f->runtime!=r->runtime||f->catalog!=r->catalog||
    f->identity!=command->identity||f->frame!=command->frame||f->gameFrame!=command->gameFrame||f->scripted!=command->scripted||
    (f->frame&&(f->frame==UINT64_MAX||phase.generation!=f->frame+1)))return 0;
 if(f->scripted){
  if(f->gameFrame<0||f->gameFrame==INT_MAX||phase.gameFrame!=f->gameFrame+1||
     ((int64_t)now-r->tick!=50&&(int64_t)now-r->tick!=100&&(int64_t)now-r->tick!=150))return 0;
 }else if((int64_t)now-r->tick!=50)return 0;
 ActorPhaseCommandResources(resources);return !memcmp(resources,command->resources,sizeof(resources));
}
static int ActorPhaseCommandBegin(const C1GARecord*r,int now,C1ActorPhaseCommand*out){
 C1ActorPhaseCommand command;const C1FaceFrame*f;
 if(!r||!out||!r->used||!r->nodes||!r->notify||!r->names||r->lease.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 f=cod1FaceFrames+r->lease.actorIndex;memset(&command,0,sizeof(command));
 if(!G_Cod1GscActorReadPhase(&command.phase))return 0;
 command.header=*r;command.identity=r->notify->ownerIdentity;command.frame=f->frame;
 command.gameFrame=f->gameFrame;command.scripted=f->scripted;command.done=f->done;
 ActorPhaseCommandResources(command.resources);
 if(!ActorPhaseCommandCurrent(r,now,&command))return 0;
 *out=command;return 1;
}
