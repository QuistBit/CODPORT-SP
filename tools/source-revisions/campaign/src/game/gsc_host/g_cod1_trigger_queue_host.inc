#include "../cod1_gsc/gsc_world_event.h"
#include "../g_cod1_world_shot.h"
/* The ordinary campaign queue also accepts script shots from worldspawn.
 * Legacy native-thread producers keep their entity-only protocol. */
static int GscTestTriggerQueueSelected(void){
 return gscTestEntityMode==43&&gscTestTurret.nativeThreads&&!gscVehicleFramesSelected;
}
/* A map has its own frame clock. Its producers may enqueue only
 * while the ordinary BSP, VM, Actor bank and entity epoch still agree. */
static int GscMapTriggerSelected(void){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 return gscTestEntityMode==43&&gscVehicleFramesSelected&&gscOrdinaryBspSelected&&
        !level.spawning&&!level.restarted&&!gscTestCompleted&&
        gscVehicleBankEpoch==map.receipt&&GscMapReceiverScope(&gscMapClockBinding.bank,map);
}
typedef struct {
 GscSession *session;
 uint64_t id,epoch,generation;
 int now;
 int (*expired)(void);
 char *error;size_t capacity;
 int map;
} GscTriggerContext;
static int GscTestTriggerCurrent(void *user){
 GscTriggerContext *c=user;
 return c->session&&c->session==gscTestSession&&c->id&&c->id==gscTestId&&
  c->epoch&&c->epoch==G_Cod1EntityMapEpoch()&&c->now==level.time&&
  !level.restarted&&!gscTestStopRequested&&!gscTestCompleted&&
  (c->map?GscMapTriggerSelected():GscTestTriggerQueueSelected());
}
static int GscTestTriggerLive(void *user,const GscEntityRef *ref){
 (void)user;return G_Cod1EntitySameAllocation(ref);
}
typedef struct {
 GscTriggerContext *context;
 GscEntityRef receiver;
} GscTriggerWorld;
static int GscTriggerWorldCurrent(const void *opaque,GscWorldEvent e){
 const GscTriggerWorld *b=opaque;
 GscTriggerContext *c=b->context;
 cod1DamageSource_t world={0};
 world.kind=COD1_DAMAGE_SOURCE_WORLD;world.worldEpoch=e.epoch;
 return c->map&&c->epoch==e.epoch&&e.owner.epoch==e.epoch&&!e.take&&!e.damage&&
        !memcmp(&b->receiver,&e.owner,sizeof(e.owner))&&GscTestTriggerCurrent(c)&&
        G_Cod1DamageSourceCurrent(&world)&&G_Cod1EntitySameAllocation(&e.owner)&&GscTestTriggerCurrent(c);
}
static int GscTestTriggerNotify(void *user,const C1TQRecord *record){
 GscTriggerContext *c=user;GscSessionSnapshot s;GscEventValue value={0};int woken=-1;
 if(!GscTestTriggerCurrent(c)||!gsc_session_snapshot(c->session,&s)||s.session_id!=c->id||
    s.busy||s.error[0]||!s.has_runtime)return 0;
 if(record->worldEpoch){
  GscWorldEvent e={0};
  GscTriggerWorld b={c,record->receiver};
  e.owner=record->receiver;e.epoch=record->worldEpoch;
  if(!GscTriggerWorldCurrent(&b,e))return 0;
  if(s.state==GSC_SESSION_COMPLETED)return s.active_threads==0;
  return s.state==GSC_SESSION_RUNNING&&
         gsc_session_world_trigger(c->session,c->id,e,GscTriggerWorldCurrent,&b)>=0&&
         GscTriggerWorldCurrent(&b,e);
 }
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
/* Borrowed only inside the current VM bucket. No script may issue a
 * reservation through this read-only phase, or retain it on return. */
static GscTriggerContext *gscMapTriggerBucket;
static int GscTestTriggerRunCurrent(void *user){
 GscTriggerContext *c=user;
 int result;
 if(!GscTestTriggerCurrent(c)||!c->generation||gscMapTriggerBucket)return 0;
 if(c->map)gscMapTriggerBucket=c;
 result=GscProfilePhase53(c->session,c->id,c->generation,0,c->expired,
                         c->error,c->capacity,GSC53_CURRENT);
 gscMapTriggerBucket=NULL;
 return result;
}
static int GscTestTriggerExpired(void *user){
 GscTriggerContext *c=user;return c->expired&&c->expired();
}
static C1TQHost GscTestTriggerHost(GscTriggerContext *c){
 C1TQHost h={c,GscTestTriggerCurrent,GscTestTriggerLive,GscTestTriggerNotify,
             GscTestTriggerRunCurrent,GscTestTriggerExpired};return h;
}
static int GscTestTriggerQueueOffer(const GscEntityRef *receiver,const GscEntityRef *source,char *error,size_t cap){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),0,level.time,NULL,error,cap,0};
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
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),generation,now,expired,error,cap,0};
 C1TQHost h=GscTestTriggerHost(&c);
 if(!GscTestTriggerCurrent(&c)||!C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
 return C1TQ_Drain(&gscTriggerQueue,generation,&h);
}

/* Stage 1 precedes Actor preparation. Complete a nonempty trigger wave
 * on the new frame without suspending before the map cursor exists. */
static int GscMapTriggerFrame(const GscVehicleSessionFrame*f,char*error,size_t cap){
 GscTriggerContext c={f->session,f->id,f->epoch,f->generation,f->now,NULL,error,cap,1};
 C1TQHost h=GscTestTriggerHost(&c);
 return GscTestTriggerCurrent(&c)&&C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id)&&
        C1TQ_Drain(&gscTriggerQueue,c.generation,&h)==1;
}

/* A melee command already runs inside the VM. Deliver its fixed damage
 * payload there, then enqueue activation for the normal trigger drain. */
extern int MapSessionMeleeDamage(GscSession*,uint64_t,int(*)(void*),void*,const GscActorLookRequest*,
                              const GscEntityRef*,int);
extern int G_Cod1MeleeTriggerActivate(const GscEntityRef*,const GscEntityRef*,int,
                                      int(*)(const GscEntityRef*,const GscEntityRef*));
static int GscMapTriggerOffer(const GscEntityRef*receiver,const GscEntityRef*source,int fromVm){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),0,level.time,NULL,NULL,0,1};
 C1TQHost h=GscTestTriggerHost(&c);
 /* A full queue normally notifies synchronously. A running VM may
  * never recursively enter the public Session notification adapter. */
 return GscTestTriggerCurrent(&c)&&C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id)&&
        (!fromVm||gscTriggerQueue.count<C1TQ_CAPACITY)&&C1TQ_Offer(&gscTriggerQueue,receiver,source,&h);
}
extern int MapSessionShotBrush(GscSession*,uint64_t,int(*)(void*),void*,const GscActorLookRequest*,
 const GscEntityRef*,int,int);

/* 44170 is synchronous, 43810 normally queues. A full ring delivers
 * trigger on the same invocation, without re-entering the scheduler. */
int G_Cod1MapShotBrush(const cod1ActorShot_t*s,const GscEntityRef*receiver,int action,int amount){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),0,level.time,NULL,NULL,0,1};
 GscEntityRef target,source;
 const GscActorLookRequest*q;
 int ok;
 if(!s||!gscTestBusy||!s->current||!s->context||s->now!=c.now||!s->seed||!s->draw||
    !s->source.slot||s->source.epoch!=c.epoch||!GscTestTriggerCurrent(&c))return 0;
 source=s->source;q=s->look;
 if(!G_Cod1EntitySameAllocation(&source)||
    (q&&(q->method!=GSC_ACTOR_LOOK_SHOOT||q->now_ms!=c.now||
         memcmp(&q->entity,&source,sizeof(source))))||
    s->current(s->context)!=1||!GscTestTriggerCurrent(&c)||!gscTestBusy||
    !G_Cod1EntitySameAllocation(&source)||memcmp(&s->source,&source,sizeof(source)))return 0;
 if(action==SH_CHECK)return !receiver&&!amount;
 if(!receiver||!receiver->slot||receiver->slot==source.slot||receiver->epoch!=c.epoch||
    !G_Cod1EntitySameAllocation(receiver)||
    (action==SH_DAMAGE?amount<=0:action!=SH_TRIGGER||amount!=0))return 0;
 target=*receiver;
 if(action==SH_TRIGGER){
  if(!C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
  if(gscTriggerQueue.count<C1TQ_CAPACITY)return GscMapTriggerOffer(&target,&source,1);
  if(gscTriggerQueue.count!=C1TQ_CAPACITY)return 0;
 }
 ok=q ? MapSessionShotBrush(c.session,c.id,s->current,s->context,q,&target,action,amount) :
     G_Cod1NativeTurretBrush(&source,&target,action,amount);
 return ok==1&&GscTestTriggerCurrent(&c)&&gscTestBusy&&s->now==c.now&&
    G_Cod1EntitySameAllocation(&target)&&G_Cod1EntitySameAllocation(&source)&&
    !memcmp(receiver,&target,sizeof(target))&&!memcmp(&s->source,&source,sizeof(source))&&
    s->look==q&&s->current(s->context)==1&&GscTestTriggerCurrent(&c);
}

/* WORLD reaches the same waves as a player. At capacity GAME 43810
 * sends trigger immediately. Use the existing statement, not an idle
 * Session entry. No nested bucket execution or source allocation. */
int G_Cod1MapWorldTriggerOffer(const cod1WorldShot_t*shot,const GscEntityRef*receiver){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),0,level.time,NULL,NULL,0,1};
 C1TQHost h=GscTestTriggerHost(&c);
 GscWorldEvent e={0};
 if(!gscTestBusy||!receiver||!C1WSPost(shot,SH_CHECK,NULL,0)||
    shot->request->session!=c.id||shot->request->epoch!=c.epoch||
    shot->request->now_ms!=c.now||!GscTestTriggerCurrent(&c))return 0;
 if(shot->request->vehicle.epoch){
  const GscEntityRef *v=&shot->request->vehicle;
  if(!shot->request->program||v->epoch!=c.epoch||receiver->epoch!=c.epoch||
     !G_Cod1EntitySameAllocation(receiver)||!G_Cod1EntitySameAllocation(v)||
     !C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
  if(gscTriggerQueue.count==C1TQ_CAPACITY)
   return C1WSPost(shot,SH_TRIGGER,receiver,0)&&GscTestTriggerCurrent(&c)&&
          G_Cod1EntitySameAllocation(receiver)&&G_Cod1EntitySameAllocation(v);
  return C1TQ_Offer(&gscTriggerQueue,receiver,v,&h);
 }
 e.epoch=c.epoch;e.owner=*receiver;
 {
  GscTriggerWorld b={&c,e.owner};
  if(!GscTriggerWorldCurrent(&b,e)||!C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
  if(gscTriggerQueue.count==C1TQ_CAPACITY)
   return C1WSPost(shot,SH_TRIGGER,&e.owner,0)&&GscTriggerWorldCurrent(&b,e);
 }
 return C1TQ_OfferWorld(&gscTriggerQueue,&e.owner,c.epoch,&h);
}
int G_Cod1MapBlastTriggerOffer(const GscEntityRef*receiver){
 GscTriggerContext c={gscTestSession,gscTestId,G_Cod1EntityMapEpoch(),0,level.time,NULL,NULL,0,1};
 C1TQHost h=GscTestTriggerHost(&c);
 GscWorldEvent e={0};
 GscTriggerWorld b;
 if(!receiver||!G_Cod1GscBlastTriggerCurrent())return 0;
 e.epoch=c.epoch;e.owner=*receiver;b.context=&c;b.receiver=e.owner;
 if(!GscTriggerWorldCurrent(&b,e)||!C1TQ_Bind(&gscTriggerQueue,c.epoch,c.id))return 0;
 if(gscTriggerQueue.count==C1TQ_CAPACITY)
  return G_Cod1GscBlastTriggerInline(receiver)&&GscTriggerWorldCurrent(&b,e);
 return C1TQ_OfferWorld(&gscTriggerQueue,receiver,c.epoch,&h);
}
/* Player shots run outside the VM. Leave non-Actor sessions on their own
 * delivery path and report a stale selected map before notifying anyone. */
int G_Cod1MapPlayerTriggerMode(void){
 if(!gscVehicleFramesSelected||!gscOrdinaryBspSelected)return 0;
 return !gscTestBusy&&GscMapTriggerSelected()?1:-1;
}
int G_Cod1MapPlayerTriggerOffer(const GscEntityRef*trigger,const GscEntityRef*player){
 return G_Cod1MapPlayerTriggerMode()==1&&GscMapTriggerOffer(trigger,player,0);
}
static int GscTestMeleeOffer(const GscEntityRef*receiver,const GscEntityRef*source){
 return GscMapTriggerOffer(receiver,source,1);
}
int G_Cod1MeleeBrushHit(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                        const GscEntityRef*trigger,int damage){
 GscEntityRef source,ref;
 if(!q||!trigger||damage<0||!GscMapTriggerSelected()||
    q->now_ms!=level.time||q->method!=GSC_ACTOR_LOOK_MELEE||
    !G_Cod1EntitySameAllocation(&q->entity)||!G_Cod1EntitySameAllocation(trigger))return 0;
 source=q->entity;ref=*trigger;
 return MapSessionMeleeDamage(gscTestSession,gscTestId,current,ctx,q,&ref,damage)&&
        q->now_ms==level.time&&!memcmp(&q->entity,&source,sizeof(source))&&
        G_Cod1EntitySameAllocation(&ref)&&G_Cod1EntitySameAllocation(&source)&&
        G_Cod1MeleeTriggerActivate(&ref,&source,damage,GscTestMeleeOffer);
}
