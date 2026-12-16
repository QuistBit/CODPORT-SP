/* A clock that was suppressed in pass three was never completed. Do not
 * present it as a valid state transition, even if its flag has since changed. */
extern int FoleyPrivateQueuedController(const GscEntityRef*,int,uint64_t,uint64_t*);
int G_Cod1MapControllerReady(const C1MCPrepared*row,int now,uint64_t generation){
 cod1ActorLease_t actual;
 uint64_t serial=0;
 const C1FaceFrame*f;
 unsigned i;
 int ready;
 if(!row||!generation||now!=level.time||!row->identity||
    (i=row->lease.actorIndex)>=COD1_ACTOR_CAPACITY||
    row->lease.entity.epoch!=cod1EntityEpoch)return -1;
 f=cod1FaceFrames+i;
 if(!G_Cod1EntitySameAllocation(&row->lease.entity))
  return !ActorLeaseRecordsValid(&row->lease)&&f->identity!=row->identity?0:-1;
 if(!ActorGoalLease(&row->lease.entity,&actual)||memcmp(&actual,&row->lease,sizeof(actual))||
    f->identity!=row->identity||!ActorScriptedClockSelected(i)||f->gameFrame!=level.framenum||
    f->tick!=now||f->frame!=generation||f->open||f->count||f->nextNote||f->poisoned||
    memcmp(&f->lease,&row->lease,sizeof(f->lease)))return -1;
 if(!f->done)return 0;
 ready=FoleyPrivateQueuedController(&row->lease.entity,now,generation,&serial);
 return ready==1&&serial!=row->lease.serial?-1:ready;
}
