/* GAME 31150 / 233D0. A spawnTurret allocation starts without a model.
 * setmodel owns the registered resource. The ordinary entity visit uses
 * its live transform and samples the actual unoccupied rig before aiming. */
#include "g_cod1_turret_scripted.h"
#include "../bg_cod1_turret_wire.h"
#include "../g_cod1_turret_factory.h"
#include "../bg_cod1_turret_spawn_resources14.h"
#include "../bg_cod1_turret_initial_pose14.h"
#include "../bg_cod1_turret_unoccupied14.h"
#include "../cod1_precache.h"
typedef struct {
 int present,committed,broken,definition,handler,due,healthLost;
 uint32_t shotSerial;
 uint64_t serial,program,sessionId,itemEpoch,itemIncarnation;GscSession*session;GscEntityRef owner;
 unsigned registry;const cwDef_t*resource;cwDef_t definitionBytes;
 C1TS14Record record;C1TS14EntityProjection spawn;
 c1ttState_t tracking;GscEntityRef target;
 /* Keep the constructor immutable. Only a native pose publication may
  * advance the live trajectories checked by the thread and frame owners. */
 trajectory_t pos,apos;
 /* Zero is the original constructor's no-model phase. A positive index
  * owns a registered source. It conveys no sampled pose or firing right. */
 int modelIndex;const char*modelPath;char model[MAX_QPATH];
 cod1ModelResourceReference_t modelResource;
} GscTurretFactoryRow;
static GscTurretFactoryRow gscFactoryTurrets[C1TS14_CAPACITY];
static GscTurretFactoryRow gscFactoryTurretBefore[C1TS14_CAPACITY];
static gentity_t gscFactoryTurretBodies[C1TS14_CAPACITY];
static char gscFactoryTurretSounds[256][128];
static uint64_t gscFactoryTurretSerial;
static int gscFactoryTurretBusy,gscFactoryTurretCancelled;
int G_Cod1TurretFactoryPrivate(const void*p,size_t n){return C1TS14_Overlap(p,n,gscFactoryTurrets,sizeof(gscFactoryTurrets))||C1TS14_Overlap(p,n,gscFactoryTurretBefore,sizeof(gscFactoryTurretBefore))||C1TS14_Overlap(p,n,gscFactoryTurretBodies,sizeof(gscFactoryTurretBodies))||C1TS14_Overlap(p,n,gscFactoryTurretSounds,sizeof(gscFactoryTurretSounds))||C1TS14_Overlap(p,n,&gscFactoryTurretSerial,sizeof(gscFactoryTurretSerial))||C1TS14_Overlap(p,n,&gscFactoryTurretBusy,sizeof(gscFactoryTurretBusy))||C1TS14_Overlap(p,n,&gscFactoryTurretCancelled,sizeof(gscFactoryTurretCancelled));}
static int GscTurretFactoryPrivate(const void*p,size_t n){return G_Cod1TurretFactoryPrivate(p,n)||GscTurretPrecachePrivate(p,n);}
static GscTurretFactoryRow*GscTurretFactoryFind(const GscEntityRef*ref){unsigned i;if(!ref)return NULL;for(i=0;i<C1TS14_CAPACITY;i++)if(gscFactoryTurrets[i].present&&GscVehicleRef(ref,&gscFactoryTurrets[i].owner))return gscFactoryTurrets+i;return NULL;}
static int GscTurretFactoryModelBody(const GscTurretFactoryRow*r,const gentity_t*e){
 if(!r->modelIndex)return !r->modelPath&&!r->model[0]&&!r->modelResource.scene&&!e->model&&!e->s.modelindex;
 return r->modelIndex>0&&r->modelIndex<MAX_MODELS&&r->modelPath&&e->model==r->modelPath&&e->s.modelindex==r->modelIndex&&
  memchr(r->model,0,sizeof(r->model))&&!strcmp(e->model,r->model)&&r->modelResource.version==COD1_MODEL_RESOURCE_REFERENCE_VERSION&&
  r->modelResource.bytes==sizeof(r->modelResource)&&r->modelResource.operation==COD1_MODEL_RESOURCE_QUERY&&!r->modelResource.reserved&&
  r->modelResource.scene&&r->modelResource.slot>0&&r->modelResource.slot<=COD1_PRECACHE_MODELS&&
  memchr(r->modelResource.name,0,sizeof(r->modelResource.name))&&!strcmp(r->modelResource.name,r->model);
}
static int GscTurretFactoryBodyAfter(const GscTurretFactoryRow*r,int take,int linked){const gentity_t*e;
 if(!r||!r->present||r->broken||!r->registry||r->registry!=CW_RegistryRevision()||CW_Get(r->definition)!=r->resource||memcmp(r->resource,&r->definitionBytes,sizeof(*r->resource))||!G_Cod1EntitySameAllocation(&r->owner)||r->itemEpoch!=gscTestItem.epoch||r->itemIncarnation!=gscTestItem.incarnation||r->session!=gscTestItem.session||r->sessionId!=gscTestItem.id||gscTestItem.failed||!gscTestItem.registered[r->definition+1]||!gscTestItem.complete[r->definition+1])return 0;
 e=g_entities+r->owner.slot;
 return e->classname&&!strcmp(e->classname,"misc_turret")&&!e->client&&!e->aiCharacter&&!e->item&&GscTurretFactoryModelBody(r,e)&&!e->r.bmodel&&!e->neverFree&&!e->touch&&!e->use&&!e->die&&!e->think&&!e->nextthink&&
  e->s.eType==ET_GENERAL&&e->r.linked==linked&&e->r.contents==r->spawn.contents&&(e->r.svFlags&SVF_USE_CURRENT_ORIGIN)&&!(e->r.svFlags&SVF_NOCLIENT)&&e->takedamage&&e->damage==r->spawn.damage&&
  r->healthLost>=0&&(int64_t)e->health+take+r->healthLost==r->spawn.health&&
  !memcmp(&e->s.pos,&r->pos,sizeof(r->pos))&&!memcmp(&e->s.apos,&r->apos,sizeof(r->apos))&&
  e->s.loopSound==(r->shotSerial&&r->record.soundMsec>0)&&
  !memcmp(e->r.mins,r->spawn.mins,12)&&!memcmp(e->r.maxs,r->spawn.maxs,12)&&!memcmp(e->r.currentOrigin,r->pos.trBase,12)&&!memcmp(e->r.currentAngles,r->apos.trBase,12);
}
static int GscTurretFactoryBody(const GscTurretFactoryRow*r){
 return GscTurretFactoryBodyAfter(r,0,qtrue);
}
/* G_Damage already subtracted the adjusted integer. Account for that
 * exact change before notifying script waiters. The constructor and
 * every other field checked by the frame/turn owners stay immutable. */
static int GscTurretFactoryDamage(const GscEntityRef*ref,gentity_t*e,int take){
 GscTurretFactoryRow*r=GscTurretFactoryFind(ref);
 int health;
 if(!r)return 1;
 if(!r->committed||!r->serial||r->session!=gscTestSession||r->sessionId!=gscTestId||
    gscFactoryTurretBusy||ref->slot>=ENTITYNUM_WORLD||e!=g_entities+ref->slot||
    take<=0||!GscTurretFactoryBodyAfter(r,take,qtrue))return 0;
 /* Match the nonclient overkill limit applied in the death tail. */
 health=e->health < -999 ? -999 : e->health;
 if((int64_t)r->spawn.health-health>INT32_MAX)return 0;
 r->healthLost=r->spawn.health-health;
 e->health=health;
 return 1;
}
static int GscTurretFactoryCurrentRow(const GscTurretFactoryRow*r,uint64_t serial){
 return r&&r->committed&&r->serial==serial&&r->session==gscTestSession&&
        r->sessionId==gscTestId&&GscTurretFactoryBody(r);
}
static int GscTurretFactoryThreadCurrent(const GscEntityRef*ref,uint64_t serial){
 return GscTurretFactoryCurrentRow(GscTurretFactoryFind(ref),serial);
}
int G_Cod1TurretFactoryThreadRead(const GscEntityRef*ref,GscEntityExecutionCertificate*out){GscTurretFactoryRow*r;GscEntityExecutionCertificate c;
 if(!ref||!out||GscTurretFactoryPrivate(ref,sizeof(*ref))||GscTurretFactoryPrivate(out,sizeof(*out))||C1TS14_Overlap(ref,sizeof(*ref),out,sizeof(*out)))return 0;
 r=GscTurretFactoryFind(ref);if(!r||!GscTurretFactoryThreadCurrent(ref,r->serial))return 0;memset(&c,0,sizeof(c));c.owner=*ref;c.serial=r->serial;c.current=GscTurretFactoryThreadCurrent;*out=c;return 1;
}
int G_Cod1TurretFactoryBeforeFree(const GscEntityRef*ref){GscTurretFactoryRow*r=GscTurretFactoryFind(ref);if(r)memset(r,0,sizeof(*r));return 1;}
int G_Cod1TurretFactoryOwns(const GscEntityRef*ref){
 return gscFactoryTurretSerial&&GscTurretFactoryFind(ref)!=NULL;
}
/* Free runs its two guards after spatial unlink, first with the live
 * factory record and again after BeforeFree retired that record. */
int G_Cod1TurretFactoryDeleteStage(const GscEntityRef*ref,uint64_t serial,int stage){
 const GscTurretFactoryRow*r;
 if(!serial||!ref||ref->slot>=ENTITYNUM_WORLD||!G_Cod1EntitySameAllocation(ref)||
    g_entities[ref->slot].r.linked||gscFactoryTurretBusy||gscFactoryTurretCancelled||
    !gscTestSession||!gscTestId||gscTestCompleted||gscTestStopRequested||
    level.spawning||level.restarted||G_Cod1TurretPlacedOwner(ref))return 0;
 r=GscTurretFactoryFind(ref);
 if(stage==1)return !r;
 return !stage&&r&&r->serial==serial&&r->committed&&r->session==gscTestSession&&
    r->sessionId==gscTestId&&GscTurretFactoryBodyAfter(r,0,qfalse);
}
/* 31150 / 233D0 publishes the linked body before setmodel and the first
 * think. Movement reads that same allocation, including a pose already
 * published by LinkTo. No tag evaluation or resource import belongs here. */
uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*ref){
 const GscTurretFactoryRow*r;
 if(!ref||gscFactoryTurretBusy||gscFactoryTurretCancelled||gscTestStopRequested||
    gscTestCompleted||level.spawning||level.restarted||!gscTestSession||!gscTestId||
    !(r=GscTurretFactoryFind(ref))||!r->serial||r->spawn.contents!=0x200004||
    !GscTurretFactoryCurrentRow(r,r->serial)||G_Cod1TurretPlacedOwner(ref))return 0;
 return r->serial;
}
int G_Cod1TurretFactoryMovable(const GscEntityRef*ref){
 const GscTurretFactoryRow*r;
 const gentity_t*e;
 if(!ref||gscFactoryTurretBusy||gscTestStopRequested||gscTestCompleted||
    level.spawning||level.restarted||!(r=GscTurretFactoryFind(ref))||
    !GscTurretFactoryThreadCurrent(ref,r->serial))return 0;
 e=g_entities+ref->slot;
 return !e->tagParent&&!e->tagName&&!e->teamchain&&!e->teammaster;
}
int G_Cod1TurretFactoryMove(const GscEntityRef*ref,const float*origin,const float*angles,int interpolate){
 GscTurretFactoryRow*r;gentity_t*e;vec3_t x,a;
 if(!angles||(interpolate!=0&&interpolate!=1)||(!origin&&interpolate)||
    !G_Cod1TurretFactoryMovable(ref))return 0;
 for(int i=0;i<3;i++){
  if(!C1TS14_Finite(angles[i])||(origin&&!C1TS14_Finite(origin[i])))return 0;
  a[i]=angles[i];if(origin)x[i]=origin[i];
 }
 r=GscTurretFactoryFind(ref);e=g_entities+ref->slot;
 /* G_SetOrigin/G_SetAngle only write the local entity. Publish the
  * matching trajectory pair before the caller re-enters the server. */
 if(origin){G_SetOrigin(e,x);VectorCopy(x,e->s.origin);}
 G_SetAngle(e,a);VectorCopy(a,e->s.angles);
 if(interpolate){e->s.pos.trType=TR_INTERPOLATE;e->s.apos.trType=TR_INTERPOLATE;}
 r->pos=e->s.pos;r->apos=e->s.apos;
 return 1;
}
/* GAME 38980 stores a stationary position and relinks a linked entity.
 * This is a field write, not a parent visit: retain the angular trajectory,
 * the initial constructor projection and the existing local link frame. */
int G_Cod1TurretFactorySetOrigin(const GscEntityRef*input,const float origin[3]){
 GscEntityRef owner;
 GscTurretFactoryRow *r,*saved;
 gentity_t *e,*expected;
 vec3_t point;
 int now=level.time,frame=level.framenum,previous=level.previousTime,ok;
 if(!input||!origin||GscTurretFactoryPrivate(input,sizeof(*input))||
    GscTurretFactoryPrivate(origin,sizeof(point))||G_Cod1EntityStorageProtected(origin,sizeof(point)))return 0;
 owner=*input;
 if(!G_Cod1TurretFactoryMovable(&owner)||G_Cod1TurretPlacedOwner(&owner))return 0;
 for(int k=0;k<3;k++){
  if(!C1TS14_Finite(origin[k]))return 0;
  point[k]=origin[k];
 }
 r=GscTurretFactoryFind(&owner);e=g_entities+owner.slot;
 if(!r||e->r.linkcount==INT_MAX||e->r.contents!=0x200004)return 0;
 /* The same nonreentrant scratch as the frame fence. No frame or tag
  * callback may rebind the allocation while SV_LinkEntity consumes it. */
 saved=gscFactoryTurretBefore+(r-gscFactoryTurrets);
 expected=gscFactoryTurretBodies+(r-gscFactoryTurrets);
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 G_SetOrigin(e,point);VectorCopy(point,e->s.origin);r->pos=e->s.pos;
 memcpy(saved,r,sizeof(*saved));memcpy(expected,e,sizeof(*expected));
 /* A non-brush 00200004 body has neither SOLID nor BODY in the adapter. */
 expected->s.solid=0;expected->r.linked=qtrue;++expected->r.linkcount;
 VectorAdd(point,e->r.mins,expected->r.absmin);
 VectorAdd(point,e->r.maxs,expected->r.absmax);
 for(int k=0;k<3;k++){
  expected->r.absmin[k]-=1.0f;expected->r.absmax[k]+=1.0f;
 }
 trap_LinkEntity(e);
 ok=gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&level.time==now&&
    level.framenum==frame&&level.previousTime==previous&&G_Cod1EntitySameAllocation(&owner)&&
    !memcmp(input,&owner,sizeof(owner))&&!memcmp(origin,point,sizeof(point))&&
    GscTurretFactoryFind(&owner)==r&&!memcmp(saved,r,sizeof(*r))&&!memcmp(expected,e,sizeof(*e));
 gscFactoryTurretBusy=0;
 return ok&&!G_Cod1TurretPlacedOwner(&owner)&&G_Cod1TurretFactoryMovable(&owner);
}
/* Only a committed native spawn may own this word. A stale record must
 * never fall through to a second controller for the same allocation. */
static int GscTurretWordOwner(const GscTurretFactoryRow*r,const GscEntityRef*ref,
 GscSession*session,uint64_t serial,uint64_t program,int now,int frame,int previous){
 return gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&r->committed&&r->serial==serial&&
  r->program==program&&r->record.inuse==1&&r->session==session&&session==gscTestSession&&
  r->sessionId==gscTestId&&!gscTestStopRequested&&!gscTestCompleted&&
  r->resource&&r->definition>=0&&r->definition<CW_Count()&&gscTestItem.map_epoch==ref->epoch&&
  G_Cod1EntityHost()->validate(NULL,ref)==1&&!level.spawning&&!level.restarted&&
  level.time==now&&level.framenum==frame&&level.previousTime==previous&&
  GscVehicleRef(&r->owner,ref)&&!G_Cod1TurretPlacedOwner(ref)&&GscTurretFactoryBody(r);
}
int G_Cod1TurretFactoryScript(void*u,const GscTurretRequest*input,GscTurretReply*out,
 char*error,size_t size,int(*current)(void*),void*ctx){
 GscTurretFactoryRow*r;GscTurretRequest q;GscTurretReply reply;uint64_t program,serial;
 int now=level.time,frame=level.framenum,previous=level.previousTime,ok=0,state;
 uint32_t before,word=0;C1TS14Record snapshot;int query,target;
 GscEntityRef requested,answer={0},cleared={0},occupant={0};
 c1ttState_t tracked;
 if(!gscFactoryTurretSerial)return -1;
 program=gsc_session_map_turret_pending(u,input,out,error,size,current,ctx);
 if(!program)return 0;
 q=*input;r=GscTurretFactoryFind(&q.entity);if(!r)return -1;
 if(gscFactoryTurretBusy||!gsc_session_map_turret_take(u,input,out,error,size,current,ctx)||
    !(serial=r->serial)||q.now_ms!=now)return 0;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!GscTurretWordOwner(r,&q.entity,u,serial,program,now,frame,previous))goto done;
 state=r->record.state;before=(uint32_t)r->record.flags;
 snapshot=r->record;tracked=r->tracking;requested=r->target;
 query=q.kind==GSC_TURRET_GET_OWNER||q.kind==GSC_TURRET_GET_TARGET;
 target=q.kind==GSC_TURRET_SET_TARGET_ENTITY||q.kind==GSC_TURRET_CLEAR_TARGET;
 if(q.kind==GSC_TURRET_SET_TARGET_ENTITY&&!G_Cod1EntitySameAllocation(&q.argument))goto done;
 if(query||target){
  memset(&reply,0,sizeof(reply));reply.kind=GSC_TURRET_RESULT_VOID;
  if(query){
   if(q.kind==GSC_TURRET_GET_OWNER&&
      !G_Cod1ScriptedTurretOccupant(&q.entity,serial,&answer))goto done;
   if(q.kind==GSC_TURRET_GET_TARGET&&
      !G_Cod1TurretTrackedEntity(r->owner.epoch,before,tracked.hasTarget,tracked.targetIdentity,&answer))goto done;
   reply.kind=answer.epoch?GSC_TURRET_RESULT_ENTITY:GSC_TURRET_RESULT_UNDEFINED;
   reply.entity=answer;
  }
 }else if(!G_Cod1TurretScriptWord(&q,before,state,&word,&reply,error,size))goto done;
 if(current(ctx)!=1||memcmp(input,&q,sizeof(q))||
    !GscTurretWordOwner(r,&q.entity,u,serial,program,now,frame,previous)||
    memcmp(&r->record,&snapshot,sizeof(snapshot))||memcmp(&r->tracking,&tracked,sizeof(tracked))||
    memcmp(&r->target,&requested,sizeof(requested))||
     (q.kind==GSC_TURRET_GET_OWNER&&
       (!G_Cod1ScriptedTurretOccupant(&q.entity,serial,&occupant)||
        memcmp(&occupant,&answer,sizeof(answer))))||
    (answer.epoch&&!G_Cod1EntitySameAllocation(&answer))||
    (q.kind==GSC_TURRET_SET_TARGET_ENTITY&&!G_Cod1EntitySameAllocation(&q.argument)))goto done;
 if(query){*out=reply;ok=1;goto done;}
 if(target)r->target=q.kind==GSC_TURRET_SET_TARGET_ENTITY?q.argument:cleared;
 else if(q.kind==GSC_TURRET_SET_ACCURACY)memcpy(&r->record.accuracy,&word,sizeof(word));
 else if(q.kind==GSC_TURRET_SET_TEAM)r->record.team=(int32_t)word;
 else if(q.kind!=GSC_TURRET_IS_FIRING)r->record.flags=(int32_t)word;
 *out=reply;ok=1;
done:gscFactoryTurretBusy=0;return ok;
}
#include "g_cod1_turret_factory_model.inc"
static int GscTurretFactoryDestroy(GscTurretFactoryRow*r){GscEntityRef ref;if(!r||!r->present)return 1;ref=r->owner;memset(r,0,sizeof(*r));if(G_Cod1EntitySameAllocation(&ref))G_FreeEntity(g_entities+ref.slot);return !G_Cod1EntitySameAllocation(&ref);}
int G_Cod1TurretFactoryMapCleanup(void){unsigned i;int ok=1;if(gscFactoryTurretBusy){gscFactoryTurretCancelled=1;return 0;}for(i=0;i<C1TS14_CAPACITY;i++)if(!GscTurretFactoryDestroy(gscFactoryTurrets+i))ok=0;return ok;}
typedef struct {
 GscTurretSpawnRequest q;const GscTurretSpawnRequest*borrowed;GscTestItemScene items;
 GscTurretFactoryRow*row;GscEntityRef owner;uint64_t serial;int time,initialization;unsigned revision;
 const cwDef_t*definition;cwDef_t expectedDefinition;
 char sounds[256][128];int(*current)(void*);void*context;
} GscTurretFactoryLease;
static int GscTurretFactoryDirect(const GscTurretFactoryLease*l){return gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&!gscTestStopRequested&&!gscTestCompleted&&!level.spawning&&!level.restarted&&level.time==l->time&&
 l->initialization==gscTestItemInitialization&&l->revision&&l->revision==CW_RegistryRevision()&&(!l->definition||!memcmp(l->definition,&l->expectedDefinition,sizeof(l->expectedDefinition)))&&!memcmp(l->borrowed,&l->q,sizeof(l->q))&&GscTestItemCurrent(&l->items)&&gscSoundEpoch==l->items.map_epoch&&!memcmp(l->sounds,gscSoundIndices,sizeof(l->sounds))&&
 (!l->row||(l->row->present&&l->row->serial==l->serial&&GscVehicleRef(&l->row->owner,&l->owner)&&G_Cod1EntitySameAllocation(&l->owner)));}
static int GscTurretFactoryCurrent(GscTurretFactoryLease*l){GscTurretFactoryRow saved;gentity_t body;int row;
 if(!GscTurretFactoryDirect(l))return 0;row=l->row!=NULL;if(row){saved=*l->row;body=g_entities[l->owner.slot];}
 if(l->current(l->context)!=1||!GscTurretFactoryDirect(l))return 0;
 return !row||(!memcmp(&saved,l->row,sizeof(saved))&&!memcmp(&body,g_entities+l->owner.slot,sizeof(body)));
}
static int GscTurretFactorySoundGet(void*u,unsigned index,char*out,size_t cap){GscTurretFactoryLease*l=u;if(index<1||index>255||cap<128||!GscTurretFactoryCurrent(l))return 0;memcpy(out,gscSoundIndices[index],128);return 1;}
static int GscTurretFactorySoundSet(void*u,unsigned index,const char*name){GscTurretFactoryLease*l=u;if(index<1||index>255||!Cod1ScriptSoundText(name)||!GscTurretFactoryCurrent(l))return 0;strcpy(gscSoundIndices[index],name);strcpy(l->sounds[index],name);return GscTurretFactoryCurrent(l);}
/* Both placed and dynamically allocated guns reach this point with
 * their own constructor projection and an active registration lease.
 * Publish the same body, then check both owners across the world link. */
static int GscTurretFactoryLink(GscTurretFactoryLease*l,int index,const cwDef_t*d){
 GscTurretFactoryRow*r=l->row,saved;
 gentity_t*e;
 if(!r||!d||d!=l->definition||!GscTurretFactoryCurrent(l))return 0;
 e=g_entities+l->owner.slot;
 r->definition=index;r->resource=d;r->definitionBytes=*d;r->registry=l->revision;
 r->itemEpoch=l->items.epoch;r->itemIncarnation=l->items.incarnation;
 r->handler=r->spawn.handler;r->due=r->spawn.nextThink;
 e->s.eType=ET_GENERAL;e->s.groundEntityNum=ENTITYNUM_NONE;
 e->takedamage=qtrue;e->health=r->spawn.health;e->damage=r->spawn.damage;
 e->r.contents=r->spawn.contents;e->r.svFlags|=SVF_USE_CURRENT_ORIGIN;e->r.svFlags&=~SVF_NOCLIENT;
 VectorCopy(r->spawn.mins,e->r.mins);VectorCopy(r->spawn.maxs,e->r.maxs);
 G_SetOrigin(e,r->spawn.origin);G_SetAngle(e,r->spawn.angles);
 e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_INTERPOLATE;
 r->pos=e->s.pos;r->apos=e->s.apos;r->tracking.lastTickMs=level.time-50;
 saved=*r;trap_LinkEntity(e);
 return !memcmp(&saved,r,sizeof(saved))&&GscTurretFactoryCurrent(l)&&GscTurretFactoryBody(r);
}
static int GscTurretFactoryFirstFree(void){
 unsigned i;
 for(i=0;i<C1TS14_CAPACITY;i++)
  if(!gscFactoryTurrets[i].present&&!G_Cod1TurretPlacedSlotBusy(i))return (int)i;
 return -1;
}
static int GscTurretFactoryPrepare(void*u,const GscTurretSpawnRequest*input,GscTurretSpawnTicket*out,char*error,size_t cap,int(*current)(void*),void*context){
 GscTurretFactoryLease l;GscTurretFactoryRow*r=NULL,saved;GscEntityRef ref;gentity_t*e,savedBody;const cwDef_t*d;C1TS14Weapon weapon;C1TS14EntityInput initial;Cod1ScriptSoundOps sounds;GscPrecacheItemEvent registration;unsigned loop,stop;int index,ok=0;(void)u;
 if(gscFactoryTurretBusy){gscFactoryTurretCancelled=1;return 0;}
 if(!input||!out||!current||(cap&&!error)||GscTurretFactoryPrivate(input,sizeof(*input))||GscTurretFactoryPrivate(out,sizeof(*out))||GscTurretFactoryPrivate(error,cap)||C1TS14_Overlap(input,sizeof(*input),out,sizeof(*out))||C1TS14_Overlap(input,sizeof(*input),error,cap)||C1TS14_Overlap(out,sizeof(*out),error,cap)||!input->program||!input->precache_operation||input->precache_operation==UINT64_MAX||!memchr(input->classname,0,128)||!memchr(input->weapon,0,128)||strcmp(input->classname,"misc_turret")||gscFactoryTurretSerial==UINT64_MAX)return 0;
 memset(&l,0,sizeof(l));l.q=*input;l.borrowed=input;l.items=gscTestItem;l.time=level.time;l.initialization=gscTestItemInitialization;l.revision=CW_RegistryRevision();l.current=current;l.context=context;memcpy(l.sounds,gscSoundIndices,sizeof(l.sounds));
 l.definition=CW_Get(CW_Find(l.q.weapon));if(l.definition)l.expectedDefinition=*l.definition;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!GscTurretFactoryCurrent(&l))goto done;
 /* Native reserves a first-free turret record before validating the weapon.
  * The VM cancellation ticket owns this exact allocation on later refusal. */
 index=GscTurretFactoryFirstFree();if(index<0||!GscVehicleCreateEntity(&ref))goto done;
 r=gscFactoryTurrets+index;
 if(ref.epoch!=l.items.map_epoch||!G_Cod1EntitySameAllocation(&ref))goto done;
 memset(r,0,sizeof(*r));r->present=1;r->owner=ref;r->serial=++gscFactoryTurretSerial;r->program=l.q.program;r->session=gscTestSession;r->sessionId=gscTestId;l.row=r;l.owner=ref;l.serial=r->serial;
 memset(out,0,sizeof(*out));out->operation=r->serial;out->program=r->program;out->entity=ref;
 if(!GscTurretFactoryCurrent(&l))goto done;
 index=CW_Find(l.q.weapon);d=CW_Get(index);if(!d||d!=l.definition||!*l.q.weapon||*CW_String(d,"script"))goto done;
 if(!gscTestItemInitialization&&(!gscTestItem.registered[index+1]||!gscTestItem.complete[index+1]))goto done;
 if(gscTestItemInitialization){saved=*r;savedBody=g_entities[ref.slot];memset(&registration,0,sizeof(registration));strcpy(registration.name,l.q.weapon);registration.operation_id=l.q.precache_operation;if(!GscTestItemPublish(NULL,gscTestId,l.q.now_ms,&registration,error,cap)||memcmp(&saved,r,sizeof(saved))||memcmp(&savedBody,g_entities+ref.slot,sizeof(savedBody))||!GscTurretFactoryCurrent(&l))goto done;}
 if(!gscTestItem.registered[index+1]||!gscTestItem.complete[index+1])goto done;
 memset(&sounds,0,sizeof(sounds));sounds.user=&l;sounds.get_index=GscTurretFactorySoundGet;sounds.set_index=GscTurretFactorySoundSet;
 if(Cod1ScriptSoundIndex(&sounds,CW_String(d,"loopFireSound"),&loop)!=COD1_SS_OK||Cod1ScriptSoundIndex(&sounds,CW_String(d,"stopFireSound"),&stop)!=COD1_SS_OK||!GscTurretFactoryCurrent(&l)||!C1TSR14_Defaults(d,(unsigned)index+1,loop,stop,&weapon))goto done;
 memset(&initial,0,sizeof(initial));initial.time=level.time;memcpy(initial.origin,l.q.origin,12);
 if(!C1TS14_Construct(&weapon,&initial,&r->record,&r->spawn)||!GscTurretFactoryCurrent(&l))goto done;
 e=g_entities+ref.slot;e->classname=G_NewString(l.q.classname);if(!GscTurretFactoryCurrent(&l))goto done;
 ok=GscTurretFactoryLink(&l,index,d);
done:gscFactoryTurretBusy=0;if(!ok)GscTestError(error,cap,"turret constructor allocation/precache/script/resource/owner boundary refused");return ok;
}
/* Only the native Session observer may avoid the snapshot.
 * It reads frame identity and can refuse. It cannot enter a host, change
 * a turret, link an entity or publish a sound on a successful return.
 * Construction and all other callbacks still need a full snapshot.
 * SetOrigin fills each of its own scratch rows before using them. */
static int GscVehicleSessionCurrent(void*);
static int GscTurretFactoryFrameCheck(int now,int(*current)(void*),void*context,int sessionFrame){
 unsigned i;
 uint64_t epoch=G_Cod1EntityMapEpoch(),id=gscTestId;
 GscSession*session=gscTestSession;
 int initial=gscTestItemInitialization;
 const int observe=sessionFrame&&current==GscVehicleSessionCurrent;
 if(!gscFactoryTurretBusy||gscFactoryTurretCancelled||!current||!epoch||now!=level.time||level.spawning||level.restarted||gscTestStopRequested||gscTestCompleted||gscSoundEpoch!=epoch)return 0;
 for(i=0;i<C1TS14_CAPACITY;i++)if(gscFactoryTurrets[i].present){
  if(!GscTurretFactoryBody(gscFactoryTurrets+i))return 0;
  if(!observe)gscFactoryTurretBodies[i]=g_entities[gscFactoryTurrets[i].owner.slot];
 }
 if(!observe){
  memcpy(gscFactoryTurretBefore,gscFactoryTurrets,sizeof(gscFactoryTurrets));
  memcpy(gscFactoryTurretSounds,gscSoundIndices,sizeof(gscSoundIndices));
 }
 if((observe?GscVehicleSessionCurrent(context):current(context))!=1||
    !gscFactoryTurretBusy||gscFactoryTurretCancelled||G_Cod1EntityMapEpoch()!=epoch||
    now!=level.time||level.spawning||level.restarted||gscTestStopRequested||gscTestCompleted||
    gscTestId!=id||gscTestSession!=session||gscTestItemInitialization!=initial||gscSoundEpoch!=epoch)return 0;
 if(!observe&&(memcmp(gscFactoryTurretBefore,gscFactoryTurrets,sizeof(gscFactoryTurrets))||
               memcmp(gscFactoryTurretSounds,gscSoundIndices,sizeof(gscSoundIndices))))return 0;
 for(i=0;i<C1TS14_CAPACITY;i++)if(gscFactoryTurrets[i].present&&
   (!GscTurretFactoryBody(gscFactoryTurrets+i)||
    (!observe&&memcmp(gscFactoryTurretBodies+i,g_entities+gscFactoryTurrets[i].owner.slot,sizeof(gentity_t)))))return 0;
 return 1;
}
static int GscTurretFactoryFrameFence(int now,int(*current)(void*),void*context){
 return GscTurretFactoryFrameCheck(now,current,context,0);
}
static int GscTurretFactoryFinish(void*u,const GscTurretSpawnTicket*input,int commit,char*error,size_t cap,int(*current)(void*),void*context){GscTurretFactoryRow*r;GscTurretSpawnTicket ticket;int ok;(void)u;(void)error;(void)cap;
 if(!input||(commit!=0&&commit!=1)||!input->operation||gscFactoryTurretBusy||GscTurretFactoryPrivate(input,sizeof(*input))||GscTurretFactoryPrivate(error,cap)||C1TS14_Overlap(input,sizeof(*input),error,cap))return 0;ticket=*input;r=GscTurretFactoryFind(&ticket.entity);
 if(!r)return !commit;if(r->serial!=ticket.operation||r->program!=ticket.program)return 0;
 if(!commit)return GscTurretFactoryDestroy(r);
 if(!current||r->committed||!GscTurretFactoryBody(r)||r->session!=gscTestSession||r->sessionId!=gscTestId)return 0;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;ok=GscTurretFactoryFrameFence(level.time,current,context)&&!memcmp(input,&ticket,sizeof(ticket));gscFactoryTurretBusy=0;if(!ok)return 0;
 r->committed=1;G_Printf("[turret factory] committed slot=%u weapon=%s due=%d model=none\n",r->owner.slot,r->resource->name,r->due);return 1;
}
static const GscTurretSpawnHost gscTurretFactoryHost={NULL,GscTurretFactoryPrepare,GscTurretFactoryFinish};
/* The Session admits the frame before the VM buckets. Type-10 turns are
 * owned by the subsequent entity visit, after any parent/tag movement.
 * This boundary still validates the complete set of native allocations. */
static int GscTurretFactoryFrames(int now,int(*current)(void*),void*context){
 int ok=0;
 if(gscFactoryTurretBusy){gscFactoryTurretCancelled=1;return 0;}
 if(!current)return 0;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!GscTurretFactoryFrameCheck(now,current,context,1))goto done;
 for(unsigned i=0;i<C1TS14_CAPACITY;i++){
  const GscTurretFactoryRow*r=gscFactoryTurrets+i;
  if(r->present&&(!r->committed||r->session!=gscTestSession||r->sessionId!=gscTestId))goto done;
 }
 ok=1;
done:
 gscFactoryTurretBusy=0;
 return ok;
}
typedef struct {
 GscTurretFactoryRow*row,before;
 gentity_t body;
 int time,frame,previous;
} GscTurretDue;
static int GscTurretDueCurrent(void*ctx){
 const GscTurretDue*t=ctx;
 const GscEntityRef*ref=&t->before.owner;
 return gscFactoryTurretBusy&&!gscFactoryTurretCancelled&&!gscTestBusy&&
  !gscTestCompleted&&!gscTestStopRequested&&!level.spawning&&!level.restarted&&
  level.time==t->time&&level.framenum==t->frame&&level.previousTime==t->previous&&
  gscSoundEpoch==ref->epoch&&G_Cod1EntityMapEpoch()==ref->epoch&&
  !memcmp(t->row,&t->before,sizeof(t->before))&&GscTurretFactoryThreadCurrent(ref,t->before.serial)&&
  !memcmp(g_entities+ref->slot,&t->body,sizeof(t->body));
}
/* Other factory guns include vehicle machine guns. A matching model by
 * itself cannot grant player controls to a scripted weapon. */
static int GscTurretRifleStep(const GscTurretFactoryRow*r,cod1TurretStep_t*step){
 const cwDef_t*w=r->resource;
 double speed,delay,reach;
 if(r->record.stance!=2||Q_stricmp(w->name,"ptrs41_antitank_rifle")||
    Q_stricmp(r->model,COD1_TURRET_PTRS_MODEL))return 1;
 speed=CW_Number(w,"projectileSpeed");
 /* Weapon registration has already converted seconds to milliseconds. */
 delay=CW_Number(w,"fireTime");
 reach=CW_Number(w,"playerPositionDist");
 if(r->spawn.weaponId!=r->definition+1||!r->serial||
    strcmp(CW_String(w,"weaponClass"),"turret")||strcmp(CW_String(w,"weaponType"),"projectile")||
    strcmp(CW_String(w,"stance"),"prone")||CW_Number(w,"projImpactExplode")!=1||
    !(speed>=1&&speed<=INT_MAX)||speed!=(int)speed||
    !(delay>=1&&delay<=10000)||delay!=(int)delay||!(reach>0&&reach<=1000000))return 0;
 step->playerSerial=r->serial;
 step->playerItem=r->definition+1;step->playerSpeed=(int)speed;
 step->playerFireMs=(int)delay;step->playerReach=(float)reach;
 return 1;
}
int G_Cod1TurretFactoryTurn(const GscEntityRef*ref,int*changed){
 GscTurretFactoryRow*r=GscTurretFactoryFind(ref);
 GscTurretDue t;
 cod1TurretStep_t step={0};
 C1TU14Projection projection;
 int next,handler,status,ok=0;
 if(!ref||!changed)return 0;
 *changed=0;
 if(!r)return 1;
 if(gscFactoryTurretBusy){gscFactoryTurretCancelled=1;return 0;}
 if(!GscTurretFactoryThreadCurrent(ref,r->serial)||G_Cod1TurretPlacedOwner(ref))return 0;
 status=C1TI14_Schedule(level.time,r->due,r->handler,&next,&handler);
 if(status<=0)return status==0;
 t.row=r;t.before=*r;t.body=g_entities[ref->slot];
 t.time=level.time;t.frame=level.framenum;t.previous=level.previousTime;
 gscFactoryTurretBusy=1;gscFactoryTurretCancelled=0;
 if(!GscTurretDueCurrent(&t))goto done;
 step.first=r->handler==13;step.owner=*ref;step.target=r->target;
 step.record=r->record;step.tracking=r->tracking;
 if(r->modelIndex){
  step.modelIndex=r->modelIndex;step.resource=r->modelResource;
  step.pool=(int)(r-gscFactoryTurrets);
  step.pitchRate=(float)CW_Number(r->resource,"vertTurnSpeed");
  step.yawRate=(float)CW_Number(r->resource,"horTurnSpeed");
  if(!GscTurretRifleStep(r,&step)||
     !G_Cod1ScriptedTurretStep(&step,GscTurretDueCurrent,&t))goto done;
  if(r->record.soundMsec>0){
   if(!r->shotSerial)goto done;
   step.record.soundMsec=r->record.soundMsec>50?r->record.soundMsec-50:0;
   if(!step.record.soundMsec&&
      !G_Cod1ScriptedTurretStop(ref,r->shotSerial,GscTurretDueCurrent,&t))goto done;
  }
 }else if(!step.first){
  float controls[3]={step.tracking.pitch,step.tracking.yaw,step.tracking.pitchCorrection};
  if(step.target.epoch||!C1TU14_Update(&r->record,controls,t.time,&step.record,&projection)||
     projection.loopSound||projection.stopEventSound||projection.nextThink!=next)goto done;
  step.tracking.pitch=projection.controls[0];step.tracking.yaw=projection.controls[1];
  step.tracking.pitchCorrection=projection.controls[2];step.tracking.lastTickMs=t.time;
 }
 if(!GscTurretDueCurrent(&t))goto done;
 *changed=(step.record.state==0)!=(r->record.state==0);
 r->record=step.record;r->tracking=step.tracking;
 if(r->shotSerial||step.playerSerial)G_Cod1ScriptedTurretSample(&step);
 r->due=next;r->handler=handler;ok=1;
done:
 gscFactoryTurretBusy=0;
 return ok;
}
