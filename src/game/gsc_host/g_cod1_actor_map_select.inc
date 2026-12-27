#include "../cod1_gsc/gsc_map_ordinary_source.h"
extern int G_Cod1MapControllerSelection(const cod1ActorBankOwner_t*,
 const GscActorScriptedControllerHost*,GscControllerSelectWithCleanup,
 const GscActorControllerRequest*,int(*)(void*),void*,int,const cod1ActorLease_t*,uint64_t);
static int ActorMapSelectRefused(const C1ControllerOperation*o,const char*stage,int claim){
 G_Printf("[map select] refused owner=%u tick=%d source=%d claim=%d stage=%s\n",
   o->lease.entity.slot,o->now,(int)o->q.step.locomotion_source,claim,stage);
 return 0;
}
static int ActorMapSelectGrant(const C1ControllerOperation*o,int claim){
 const C1ControllerMap*m=&o->map;
 const GscActorControllerRequest*q=&o->q.step;
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 if(o->kind!=C1CTRL_SELECT||o->inputBytes!=sizeof(*q)||(q->locomotion_source&&!GscMapControllerSource(q->locomotion_source))||
    !q->frame_generation||q->now_ms!=level.time||q->actor_serial!=l->serial||
    o->now!=level.time||o->epoch!=m->bank.epoch||m->frame!=level.framenum||
    m->placed||m->session||m->service||!ActorRefEqual(&m->source,&l->entity)||
    l->actorIndex>=COD1_ACTOR_CAPACITY||!ActorControllerClosedFrame(o))return ActorMapSelectRefused(o,"frame",claim);
 a=cod1Actors+l->actorIndex;
 f=cod1FaceFrames+l->actorIndex;
 if(!a->scriptedController.entered||!a->scriptedController.initTask||
    a->scriptedController.actorSerial!=l->serial||a->scriptedController.invalid||
    a->scriptedController.runtime!=q->runtime_identity||a->scriptedController.catalog!=q->catalog_identity)return ActorMapSelectRefused(o,"controller",claim);
 if(!(q->locomotion_source?ActorMapRouteDomain(o,a):ActorControllerRecordDomain(o,a)))
  return ActorMapSelectRefused(o,q->locomotion_source?"route":"record",claim);
 if(((a->nativeData.entity.nativeEntityFlags&0x10000u)&&
     (q->locomotion_source!=GSC_MAP_DEATH||!ActorMapDeathPlayback(a)||!ActorMapSuppressedDeath(a,f)))||
    !ActorCriticalReady(l)||f->gameFrame!=level.framenum||f->nextNote||f->identity!=o->treeOwnerIdentity)return ActorMapSelectRefused(o,"animation",claim);
 if(a->spawnCompletion.operation){
  if(a->spawnCompletion.program!=m->bank.program||
     !ActorFactoryCompletedTarget(l,q->runtime_identity,q->catalog_identity))return ActorMapSelectRefused(o,"factory",claim);
 }else if(!FreshBootstrapTarget(l))return ActorMapSelectRefused(o,"placed",claim);
 if(!G_Cod1MapControllerSelection(&m->bank,&cod1ControllerHost,G_Cod1ActorSelectWithCleanup,
      o->input,o->current,o->context,claim,l,o->treeOwnerIdentity))return ActorMapSelectRefused(o,"session",claim);
 return 1;
}
