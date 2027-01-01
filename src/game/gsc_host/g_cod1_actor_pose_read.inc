/* The preceding committed tree is current for the original pre-Actor query
 * phase. Keep its tick distinct from physical GAME now; do not step it here. */
enum { C1_POSE_DEATH_SIGHT=2, C1_POSE_DEATH_BLEND=3, C1_POSE_DEATH_HIT=4,
       C1_POSE_DEATH_SELF=5 };
#ifdef C1_ACTOR_MAP_MUZZLE
static int ActorMapFallingLease(const GscEntityRef*,cod1ActorLease_t*,int);
static int ActorMapDeathSightLease(const GscEntityRef*,cod1ActorLease_t*);
static int ActorMapDeathSelfLease(const GscEntityRef*,cod1ActorLease_t*);
static int ActorMapDeathBlendLease(const GscEntityRef*,cod1ActorLease_t*);
#endif
/* A pending fire query is a read of the outgoing MAIN only. Recheck
 * that same transition even if the Actor becomes live again in a callback. */
static int ActorPoseReadLease(const GscEntityRef*ref,cod1ActorLease_t*lease,int pendingMuzzle){
 if(!pendingMuzzle)return ActorGoalLease(ref,lease);
#ifdef C1_ACTOR_MAP_MUZZLE
 if(pendingMuzzle==C1_POSE_DEATH_BLEND)return ActorMapDeathBlendLease(ref,lease);
 if(pendingMuzzle==C1_POSE_DEATH_HIT)return ActorMapFallingLease(ref,lease,1);
 if(pendingMuzzle==C1_POSE_DEATH_SIGHT)return ActorMapDeathSightLease(ref,lease);
 if(pendingMuzzle==C1_POSE_DEATH_SELF)return ActorMapDeathSelfLease(ref,lease);
 return pendingMuzzle==1&&ActorMapPendingTagLease(ref,lease);
#else
 return 0;
#endif
}
/* A previous human pose may be read before the next Actor clock.
 * For a map gunner also bind the physical gun across that interval. */
static int ActorPoseReadMount(const cod1ActorLease_t*l,int pending,GscEntityRef*gun){
 memset(gun,0,sizeof(*gun));
 if(!cod1Actors[l->actorIndex].turretMount.mounted)return 1;
#ifdef C1_ACTOR_MAP_MUZZLE
 if((!pending||!cod1Actors[l->actorIndex].alive)&&ActorMapMountedPhysical(l)){
  *gun=cod1Actors[l->actorIndex].turretMount.occupiedGun;
  return gun->epoch!=0;
 }
#endif
 return 0;
}
static int ActorPoseReadAllowed(const C1GARecord*r,int now,const C1ActorPoseRead*read){
 cod1ActorReadPhase_t phase;const C1FaceFrame*f;cod1ActorLease_t lease;GscEntityRef gun;
 if(!r||now!=level.time)return 0;
 if(!read)return r->tick==now;
 if(!G_Cod1GscActorReadPhase(&phase)||memcmp(&phase,&read->phase,sizeof(phase))||
    phase.now!=now||phase.epoch!=cod1EntityEpoch||
    !ActorPoseReadLease(&r->lease.entity,&lease,read->pendingMuzzle)||
    memcmp(&lease,&read->header.lease,sizeof(lease))||
    !ActorPoseReadMount(&lease,read->pendingMuzzle,&gun)||memcmp(&gun,&read->occupiedGun,sizeof(gun))||
    !ActorGenericReadOwnerCurrent(r,&read->header,read->identity)||
    r->tick!=phase.previousTime||r->tick>=now)return 0;
 f=cod1FaceFrames+lease.actorIndex;
 if(!f->selected||f->open||f->poisoned||f->count||f->tick!=r->tick||
    memcmp(&f->lease,&lease,sizeof(lease))||f->runtime!=r->runtime||f->catalog!=r->catalog||
    f->identity!=read->identity||f->frame!=read->frame||f->gameFrame!=read->gameFrame||f->scripted!=read->scripted||
    (f->frame&&(f->frame==UINT64_MAX||phase.generation!=f->frame+1)))return 0;
 if(f->scripted)return f->gameFrame>=0&&f->gameFrame<INT_MAX&&phase.gameFrame==f->gameFrame+1&&
    ((int64_t)now-r->tick==50||(int64_t)now-r->tick==100||(int64_t)now-r->tick==150);
 return (int64_t)now-r->tick==50;
}
static int ActorPoseReadBeginMode(const GscEntityRef*entity,int now,C1ActorPoseRead*out,int pendingMuzzle){
 C1ActorPoseRead read;cod1ActorLease_t lease;const C1GARecord*r;const C1FaceFrame*f;
 if(!entity||!out||!ActorPoseReadLease(entity,&lease,pendingMuzzle))return 0;
 r=cod1GenericActors+lease.actorIndex;f=cod1FaceFrames+lease.actorIndex;
 if(!r->used||!r->nodes||!r->notify||!r->names)return 0;
 memset(&read,0,sizeof(read));read.pendingMuzzle=pendingMuzzle;
 if(!ActorPoseReadMount(&lease,pendingMuzzle,&read.occupiedGun)||!G_Cod1GscActorReadPhase(&read.phase))return 0;
 read.header=*r;read.identity=r->notify->ownerIdentity;read.frame=f->frame;read.gameFrame=f->gameFrame;read.scripted=f->scripted;
 if(!ActorPoseReadAllowed(r,now,&read))return 0;
 *out=read;return 1;
}
static int ActorPoseReadBegin(const GscEntityRef*entity,int now,C1ActorPoseRead*out){
 return ActorPoseReadBeginMode(entity,now,out,0);
}
