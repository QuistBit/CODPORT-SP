/* Existing native-thread GAME profile only. Earlier event constructors keep
 * their delivery protocol. No world reference, timer or damage-notify grant. */
static int GscTestTriggerQueueSelected(void){
 return gscTestEntityMode==43&&gscTestTurret.nativeThreads&&!gscVehicleFramesSelected;
}
typedef struct {
 GscSession *session;
 uint64_t id,epoch,generation;
 int now;
 int (*expired)(void);
 char *error;size_t capacity;
} GscTriggerContext;
static int GscTestTriggerCurrent(void *user){
 GscTriggerContext *c=user;
 return c->session&&c->session==gscTestSession&&c->id&&c->id==gscTestId&&
  c->epoch&&c->epoch==G_Cod1EntityMapEpoch()&&c->now==level.time&&
  !level.restarted&&!gscTestStopRequested&&!gscTestCompleted&&GscTestTriggerQueueSelected();
}
static int GscTestTriggerLive(void *user,const GscEntityRef *ref){
 (void)user;return G_Cod1EntitySameAllocation(ref);
}
static int GscTestTriggerNotify(void *user,const C1TQRecord *record){
 GscTriggerContext *c=user;GscSessionSnapshot s;GscEventValue value={0};int woken=-1;
 if(!GscTestTriggerCurrent(c)||!gsc_session_snapshot(c->session,&s)||s.session_id!=c->id||
    s.busy||s.error[0]||!s.has_runtime)return 0;
 /* COMPLETED has no READY/SLEEP/EVENT tasks (same invariant as combat's
  * completed notification lane). No script can receive this activation.
  * Do not reopen the Session or weaken the public RUNNING notify API. */
 if(s.state==GSC_SESSION_COMPLETED)
  return s.active_threads==0&&G_Cod1EntitySameAllocation(&record->receiver)&&
         G_Cod1EntitySameAllocation(&record->source)&&GscTestTriggerCurrent(c);
 if(s.state!=GSC_SESSION_RUNNING)return 0;
 value.kind=GSC_EVENT_ENTITY;value.entity=record->source;
 return gsc_session_notify_entity_with_payload(c->session,c->id,&record->receiver,
        "trigger",&value,1,&woken,c->error,c->capacity)&&woken>=0&&GscTestTriggerCurrent(c);
}
static int GscTestTriggerRunCurrent(void *user){
 GscTriggerContext *c=user;
 if(!GscTestTriggerCurrent(c)||!c->generation)return 0;
 return GscProfilePhase53(c->session,c->id,c->generation,0,c->expired,
                         c->error,c->capacity,GSC53_CURRENT);
}
static int GscTestTriggerExpired(void *user){
 GscTriggerContext *c=user;return c->expired&&c->expired();
}
static C1TQHost GscTestTriggerHost(GscTriggerContext *c){
 C1TQHost h={c,GscTestTriggerCurrent,GscTestTriggerLive,GscTestTriggerNotify,
             GscTestTriggerRunCurrent,GscTestTriggerExpired};return h;
}
static int GscTestTriggerQueueOffer(const GscEntityRef *receiver,const GscEntityRef *source,char *error,size_t cap){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),0,level.time,NULL,error,cap};
 C1TQHost h=GscTestTriggerHost(&c);
 /* This entry remains under the existing idle collision adapter guard.
  * In-flight VM host callbacks do not acquire a new notification authority. */
 if(!GscTestEarlyCurrent()||!GscTestTriggerCurrent(&c)||
    !C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
 return C1TQ_Offer(&gscTriggerQueue,receiver,source,&h);
}
int G_Cod1NativeTriggerQueueOffer(const GscEntityRef *receiver,const GscEntityRef *source) {
    char error[GSC_SESSION_ERROR_CAP]={0};

    if (!GscTestTriggerQueueSelected() || gscTestBusy || !G_Cod1EntitySameAllocation(receiver) ||
        !G_Cod1EntitySameAllocation(source))
        return 0;
    return GscTestTriggerQueueOffer(receiver,source,error,sizeof(error));
}

static int GscTestTriggerQueueFrame(int now,uint64_t generation,int (*expired)(void),char *error,size_t cap){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),generation,now,expired,error,cap};
 C1TQHost h=GscTestTriggerHost(&c);
 if(!GscTestTriggerCurrent(&c)||!C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
 return C1TQ_Drain(&gscTriggerQueue,generation,&h);
}
