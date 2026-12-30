#include "../cod1_gsc/actor-float-profile.h"
/* Original distance reads a complete, current physical roster. The
 * constructor census remains an independent admission requirement. */
typedef struct {
 int32_t activation;
 int alive,initialized,dataInitialized,nativeDataInitialized;
} Cod1ActorFloatReservation;
typedef struct {
 R243ActorFloatRequest q,seal;const R243ActorFloatRequest*source;
 cod1ActorLease_t lease;cod1ActorRecord_t actor;gentity_t body;
 cod1SentientRecord_t ownSentient;unsigned char ownActorRegistry,ownSentientRegistry;
 cod1SentientRecord_t sentients[COD1_SENTIENT_CAPACITY];
 unsigned char actorByEntity[MAX_GENTITIES],sentientByEntity[MAX_GENTITIES];
 cod1PlayerLifetime_t players[MAX_CLIENTS];int connected[MAX_CLIENTS],maxClients;
 cod1AiDomainSnapshot_t domain;
 Cod1ActorFloatReservation reservation[COD1_ACTOR_CAPACITY];
 unsigned char enemy[COD1_SENTIENT_CAPACITY];unsigned enemyCount;
 uint64_t epoch,nonce,allocationSerial;int hostNow;
 int(*current)(void*);void*context;R243ActorFloatReply reply;
} R243ActorFloatGameFrame;
/* Single threaded GAME. Every use is exclusive, bound to the active
 * request and nonce. Only the selected query reads its snapshot. */
static R243ActorFloatGameFrame cod1ActorFloatRead;
static R243ActorFloatGameFrame*r243ActorFloatGameActive;
static uint64_t r243ActorFloatGameNonce;
static const R243ActorFloatHost r243ActorFloatGameHost;
static int ActorFloatPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&cod1ActorFloatRead,sizeof(cod1ActorFloatRead))||
  ActorOverlap(p,n,&r243ActorFloatGameActive,sizeof(r243ActorFloatGameActive))||
  ActorOverlap(p,n,&r243ActorFloatGameNonce,sizeof(r243ActorFloatGameNonce))||
  ActorOverlap(p,n,&r243ActorFloatGameHost,sizeof(r243ActorFloatGameHost))||
  (r243ActorFloatGameActive&&ActorOverlap(p,n,r243ActorFloatGameActive,sizeof(*r243ActorFloatGameActive)));
}
static int ActorFloatLease(const GscEntityRef*ref,cod1ActorLease_t*out){
 unsigned i;cod1ActorRecord_t*a;
 if(!ref||!out||ref->slot>=MAX_GENTITIES||!G_Cod1EntitySameAllocation(ref)||!cod1ActorByEntity[ref->slot])return 0;
 i=cod1ActorByEntity[ref->slot]-1;if(i>=COD1_ACTOR_CAPACITY)return 0;a=cod1Actors+i;
 memset(out,0,sizeof(*out));out->entity=*ref;out->actorIndex=i;out->sentientIndex=a->sentientIndex;out->serial=a->serial;out->kind=COD1_ACTOR_LEASE_ACTOR;
 return ActorLeaseValid(out)&&a->alive&&a->nativeDataInitialized&&!a->spatial.busy&&!a->dobj.busy&&!a->modelBusy&&!a->modelMethodBusy;
}
static int ActorFloatReceiver(const GscEntityRef*ref,unsigned method,cod1ActorLease_t*out){
 if(!R243ActorFloatMask(method))return 0;
 if(ActorFloatLease(ref,out))return 1;
 /* The outgoing run thread may sample the heading on its last wake
  * before SET 6. The same read belongs to the selected death MAIN
  * after that transition. Neither case grants a path-length query. */
 if(method==COD1_ACTOR_MOTION_ANGLE)
  return ActorMapPendingTagLease(ref,out)||
     (ActorClockLease(ref,out)&&ActorMapDeathSource(cod1Actors+out->actorIndex));
 if(method!=R243_ACTOR_FLOAT_ENEMY)return 0;
 /* A waiter may ask for the closest enemy after damage, before SET 6
  * is consumed. 745F0 uses the Sentient's team until 72F60 detaches it. */
 if(ActorClockLease(ref,out)&&ActorDeathLifetime(cod1Actors+out->actorIndex))return 1;
 return SentientLeaseForEntity(ref,out) && out->kind==COD1_ACTOR_LEASE_PLAYER &&
        G_Cod1PlayerLifetimeOwnsSentient(ref,out->serial);
}
/* 200745F0. One final, synchronous read after the last callback.
 * Historical data belongs to the observer's physical row. The positions
 * and exclusion flags belong to the current owners, not that history. */
static int ActorFloatNearer(const float from[3],const float to[3],float*best){
 double y,z,sum;
 float x;
 if(!isfinite(from[0])||!isfinite(from[1])||!isfinite(from[2])||
    !isfinite(to[0])||!isfinite(to[1])||!isfinite(to[2]))return 0;
 /* 746E7 stores X as float. Y and Z are still on the x87 stack. */
 x=(float)((double)to[0]-from[0]);
 y=(double)to[1]-from[1];
 z=(double)to[2]-from[2];
 sum=(z*z+y*y)+(double)x*x;
 if(sum<*best)*best=(float)sum;
 return 1;
}
static int ActorFloatDistance(const R243ActorFloatGameFrame*f,R243ActorFloatReply*out){
 const cod1ActorRecord_t*a=&f->actor;
 unsigned own=f->sentients[f->lease.sentientIndex].defaults.team;
 unsigned j;
 float best=100000000.0f;
 if(own==3||own==4){ /* 74622: both team entries map to zero. */
  out->bits=0;out->kind=COD1_FLOAT_UNDEFINED;
  return 1;
 }
 if(own!=1&&own!=2)return 0;
 for(j=0;j<f->enemyCount;j++){
  unsigned i=f->enemy[j];
  const cod1SentientRecord_t*s=f->sentients+i;
  const Cod1ObservationTarget*binding;
  const gentity_t*e;
  int32_t when;
  /* The original first reads +108 when First returns a member. No
   * observer matrix can be inferred for a player in that domain. */
  if(f->lease.kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
  binding=a->observationTargets+i;
  if(binding->serial){
   if(binding->serial!=s->serial||!ActorRefEqual(&binding->owner,&s->owner))return 0;
  }else if(binding->owner.epoch||binding->owner.generation||binding->owner.slot)return 0;
  /* 4D9D0 clears word zero on retirement, not the timestamp. A cleared
   * binding never dereferences the old target. This read uses physical i. */
  memcpy(&when,a->observations.row[i].word+0x18/4,sizeof(when));
  if(when<=0)continue;
  e=g_entities+s->owner.slot;
  if(s->kind==COD1_ACTOR_LEASE_PLAYER){
   /* Same notarget bit as 175B0. The host command toggles FL_NOTARGET,
    * whose numeric mask in the port is distinct from GAME bit 2. */
   if(e->flags&FL_NOTARGET)continue;
  }else{
   const cod1ActorRecord_t*target=cod1Actors+s->actorIndex;
   if(!target->nativeDataInitialized)return 0;
   if(target->nativeData.entity.nativeEntityFlags&UINT32_C(2))continue;
  }
  if(s->ignoreMe30)continue;
  if(!ActorFloatNearer(f->body.r.currentOrigin,e->r.currentOrigin,&best))return 0;
 }
 memcpy(&out->bits,&best,sizeof(best));out->kind=COD1_FLOAT_VALUE;
 return 1;
}
static int r243_actor_float_game_validate(void*u,const GscEntityRef*ref){cod1ActorLease_t lease;(void)u;
 unsigned method=Cod1ActorFloatValidationMethod(ref);
 return method&&!ActorFloatPrivate(ref,sizeof(*ref))&&ActorFloatReceiver(ref,method,&lease);
}
static int ActorFloatPlayers(R243ActorFloatGameFrame*f,int capture){
 unsigned i;GscEntityRef ref;cod1PlayerLifetime_t life;
 if(level.maxclients<0||level.maxclients>MAX_CLIENTS)return 0;
 if(capture)f->maxClients=level.maxclients;else if(f->maxClients!=level.maxclients)return 0;
 for(i=0;i<MAX_CLIENTS;i++){
  int connected=g_clients[i].pers.connected;
  if(capture)f->connected[i]=connected;else if(f->connected[i]!=connected)return 0;
  if(connected==CON_DISCONNECTED)continue;
  if(i>=(unsigned)level.maxclients||!g_entities[i].inuse||g_entities[i].client!=g_clients+i||
     !G_Cod1EntityCapture(g_entities+i,&ref)||!cod1SentientByEntity[i]||cod1SentientByEntity[i]>COD1_SENTIENT_CAPACITY)return 0;
  /* Existing completed ClientBegin lifetime, NOT native118/path134/C4. */
  if(capture){if(!G_Cod1PlayerLifetimeRead(&ref,&life))return 0;f->players[i]=life;}
  else{life=f->players[i];if(!ActorRefEqual(&life.entity,&ref)||!G_Cod1PlayerLifetimeSameCompleted(&life))return 0;}
  if(cod1Sentients[cod1SentientByEntity[i]-1].kind!=COD1_ACTOR_LEASE_PLAYER)return 0;
 }
 return 1;
}
/* The Sentient table fixes team, activation, lease identity and reverse
 * binding. Retain the remaining reservation fields across the callback
 * without building and comparing two public GscAiArraySnapshot objects.
 * A reservation not represented by a live Sentient is a hard failure. */
static int ActorFloatOccupants(R243ActorFloatGameFrame*f,int capture){
 unsigned i;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  Cod1ActorFloatReservation*r=f->reservation+i;
  if(capture){
   cod1ActorLease_t lease;
   r->activation=a->activation;
   if(a->activation<0)continue;
   lease.entity=a->owner;lease.actorIndex=i;lease.sentientIndex=a->sentientIndex;
   lease.serial=a->serial;lease.kind=COD1_ACTOR_LEASE_ACTOR;
   if(!ActorLeaseValid(&lease))return 0;
   r->alive=a->alive;r->initialized=a->initialized;
   r->dataInitialized=a->dataInitialized;r->nativeDataInitialized=a->nativeDataInitialized;
  }else{
   if(a->activation<0){if(r->activation>=0)return 0;continue;}
   if(a->activation!=r->activation||a->alive!=r->alive||a->initialized!=r->initialized||
      a->dataInitialized!=r->dataInitialized||a->nativeDataInitialized!=r->nativeDataInitialized)return 0;
  }
 }
 return 1;
}
static int ActorFloatReadCurrent(void*ctx){
 const R243ActorFloatGameFrame*f=ctx;
 return f&&r243ActorFloatGameActive==f&&f->nonce==r243ActorFloatGameNonce&&
        Cod1ActorFloatReadClose(f->source,f->current,f->context);
}
static int ActorFloatRosterCurrent(R243ActorFloatGameFrame*f){
 unsigned i,team=f->sentients[f->lease.sentientIndex].defaults.team;cod1ActorLease_t lease;
 if(f->allocationSerial!=cod1ActorSerial||
    !R242ExactATRBytesEqual(f->sentients,cod1Sentients,sizeof(f->sentients))||
    !R242ExactATRBytesEqual(f->actorByEntity,cod1ActorByEntity,sizeof(f->actorByEntity))||
    !R242ExactATRBytesEqual(f->sentientByEntity,cod1SentientByEntity,sizeof(f->sentientByEntity))||
    !ActorFloatOccupants(f,0)||!ActorFloatPlayers(f,0))return 0;
 f->enemyCount=0;
 for(i=0;i<COD1_SENTIENT_CAPACITY;i++){
  const cod1SentientRecord_t*s=f->sentients+i;if(s->activation<0)continue;
  if(s->defaults.team<1||s->defaults.team>4)return 0;
  memset(&lease,0,sizeof(lease));lease.entity=s->owner;lease.serial=s->serial;
  lease.actorIndex=s->actorIndex;lease.sentientIndex=i;lease.kind=s->kind;
  if(!ActorLeaseValid(&lease))return 0;
  if((team==1||team==2)&&s->defaults.team==3u-team)f->enemy[f->enemyCount++]=(unsigned char)i;
  /* Every physical PLAYER row must belong to a captured connected, completed
   * ClientBegin owner. The connected-client scan alone cannot qualify rows
   * left behind after disconnect/retirement. Never synthesize that owner. */
  if(s->kind==COD1_ACTOR_LEASE_PLAYER){
   unsigned slot=s->owner.slot;
   if(slot>=MAX_CLIENTS||slot>=(unsigned)f->maxClients||
      f->connected[slot]==CON_DISCONNECTED||
      !ActorRefEqual(&f->players[slot].entity,&s->owner)||
      cod1SentientByEntity[slot]!=i+1||!G_Cod1PlayerLifetimeOwnsSentient(&s->owner,s->serial))return 0;
  }
 }
 return 1;
}
/* No external callback below. This is rechecked after the last census/current
 * callback, before deriving the result from the current complete snapshot. */
static int r243_actor_float_game_scope(R243ActorFloatGameFrame*f){
 cod1ActorLease_t after;
 return f&&r243ActorFloatGameActive==f&&f->nonce==r243ActorFloatGameNonce&&
  !memcmp(&f->q,&f->seal,sizeof(f->q))&&f->epoch==cod1EntityEpoch&&
  ActorMapAvailable()&&cod1EntityReady&&!level.spawning&&!level.restarted&&f->hostNow==level.time&&
  !ActorFloatPrivate(f->source,sizeof(*f->source))&&!memcmp(f->source,&f->seal,sizeof(f->seal))&&
  ActorFloatReceiver(&f->seal.entity,f->seal.method,&after)&&!memcmp(&after,&f->lease,sizeof(after))&&
  (after.kind==COD1_ACTOR_LEASE_PLAYER||R242ExactATRBytesEqual(cod1Actors+f->lease.actorIndex,&f->actor,sizeof(f->actor)))&&
  R242ExactATRBytesEqual(g_entities+f->seal.entity.slot,&f->body,sizeof(f->body))&&
  (f->seal.method!=R243_ACTOR_FLOAT_ENEMY?
   (f->actor.dataInitialized&&f->ownActorRegistry==cod1ActorByEntity[f->seal.entity.slot]&&
    f->ownSentientRegistry==cod1SentientByEntity[f->seal.entity.slot]&&
    !memcmp(cod1Sentients+f->lease.sentientIndex,&f->ownSentient,sizeof(f->ownSentient))):
   f->seal.method==R243_ACTOR_FLOAT_ENEMY&&ActorFloatRosterCurrent(f));
}
/* GAME 20068F40. In this profile the Training mover owns both the
 * current path segment and the velocity after collision. */
static int ActorCourseMotionAngle(const R243ActorFloatGameFrame *f,float *out){
 const cod1ActorMotion_t *m=&f->actor.motion;
 const float *direction;
 float heading;
 /* A factory-owned jumper has a real mounted-graph path. Read its
  * calculated lookahead, never the seed vector used while building it. */
 if(TrainingJumperAllocation(&f->seal.entity)){
  const cod1TowerPath_t*p=&m->route.tower;
  if(!m->active||m->busy||m->model||m->arrived||!f->actor.goal.assigned||
     m->assignment!=f->actor.goal.assignment||m->route.phase!=2||
     p->length<1||p->length>6||
     !TrainingJumperExitNode(&f->seal.entity,m->assignment,&f->actor.goal.node))return 0;
  direction=p->aim;
  if(!isfinite(direction[0])||!isfinite(direction[1])||
     !isfinite(f->body.r.currentAngles[YAW])||fabsf(f->body.r.currentAngles[YAW])>360.f)return 0;
  /* Native vectoyaw stores FLOAT after double atan2 *180 /pi. */
  heading=(direction[0]==0&&direction[1]==0)?0:
   (float)((atan2((double)direction[1],(double)direction[0])*180.0)/M_PI);
  if(heading<0)heading+=360;
  heading-=f->body.r.currentAngles[YAW];
  while(heading>180)heading-=360;
  while(heading<-180)heading+=360;
  *out=heading;return 1;
 }
 if(m->busy || m->model || !f->body.targetname ||
    strcmp(f->body.targetname,"runner") || !TrainingCurrentRoute(&f->seal.entity))return 0;
 /* A placed runner is already a live Actor before the mover owns a path.
  * Read zero only for its untouched, stationary pre-movement state. */
 if(!m->active){
    if(m->assignment || m->moving || m->route.headingValid ||
       m->velocity[0]!=0 || m->velocity[1]!=0 || m->velocity[2]!=0)return 0;
    *out=0;return 1;
 }
 if(m->route.headingValid && !m->arrived && f->actor.goal.assigned && m->assignment==f->actor.goal.assignment)
    direction=m->route.heading;
 else if(VectorLengthSquared(m->velocity)>1.0f)direction=m->velocity;
 else{*out=0;return 1;}
 if(!isfinite(direction[0]) || !isfinite(direction[1]) || !isfinite(f->body.r.currentAngles[YAW]))return 0;
 heading=(direction[0]==0 && direction[1]==0)?0:atan2f(direction[1],direction[0])*(180.0f/(float)M_PI);
 if(heading<0)heading+=360;
 heading-=f->body.r.currentAngles[YAW];
 while(heading>180)heading-=360;
 while(heading<-180)heading+=360;
 *out=heading;return 1;
}
/* GAME 20063010. Read signed cursors and round once at the caller's
 * AddFloat. +3C4 replaces the first retained leg only at count - 2. */
static int ActorFloatRouteLength(const unsigned char*p,float*out){
 int count=C1PFShort(p,0x380),low,high,j;
 double total;
 if(!count){*out=0;return 1;}
 low=C1PFShort(p,0x386);high=C1PFShort(p,0x388);
 if(count<1||count>32||low<0||low>=count||high<low||high>=count)return 0;
 total=(double)C1PFFloat(p,0x3b4)+C1PFFloat(p,0x3ac);
 if(high!=low){
  j=high-1;
  if(j==count-2){total+=C1PFFloat(p,0x3c4);--j;}
  for(;j>=low;--j)total+=C1PFFloat(p,28*j+20);
 }
 if(!isfinite(total)||total<0||total>FLT_MAX)return 0;
 *out=(float)total;
 return 1;
}
/* GAME 20068F40. +278 is a 3D velocity. The threshold is strictly
 * greater than one. With a path, +70C is the current horizontal aim. */
static int ActorFloatRouteAngle(int count,const float aim[2],const float velocity[3],float yaw,float*out){
 double a,b,c;
 float heading,delta;
 if(count>0){a=aim[0];b=aim[1];}
 else{
  c=velocity[2];b=velocity[1];a=velocity[0];
  if(!isfinite(a)||!isfinite(b)||!isfinite(c))return 0;
  if(!((a*a+b*b)+c*c>1.0)){*out=0;return 1;}
 }
 if(!isfinite(a)||!isfinite(b)||!isfinite(yaw))return 0;
 /* The QWORD divisor at GAME 2009A288 is exactly promoted binary32 pi. */
 heading=(a==0.0&&b==0.0)?0.0f:(float)(atan2(b,a)*180.0/3.1415927410125732421875);
 if(heading<0)heading+=360.0f;
 delta=heading-yaw;
 while(delta>180.0f){float prior=delta;delta-=360.0f;if(delta==prior)return 0;}
 while(delta< -180.0f){float prior=delta;delta+=360.0f;if(delta==prior)return 0;}
 *out=delta;return 1;
}
/* This token cannot pin or publish the graph. The address, active call,
 * Actor allocation and route stamp must all refer to this query. The full
 * record and entity comparison follows the final resource/Session callback. */
int G_Cod1ActorFloatPathCurrent(const R243ActorFloatRequest*q,uint64_t receipt,int close){
 R243ActorFloatGameFrame*f=r243ActorFloatGameActive;
 const cod1ActorRecord_t*a;
 if(!q||!f||q!=f->source||f->nonce!=r243ActorFloatGameNonce||
    f->lease.kind!=COD1_ACTOR_LEASE_ACTOR||
    (q->method!=R243_ACTOR_FLOAT_PATH&&q->method!=COD1_ACTOR_MOTION_ANGLE)||
    !receipt||f->actor.pathGraphReceipt!=receipt||f->actor.pathPlanning||
    f->epoch!=cod1EntityEpoch||f->hostNow!=level.time||!ActorLeaseValid(&f->lease))return 0;
 a=cod1Actors+f->lease.actorIndex;
 if(a->pathPlanning||a->pathGraphReceipt!=receipt||
    C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)<=0)return 0;
 return !close||ActorFloatReadCurrent(f);
}
static int ActorFloatRoute(R243ActorFloatGameFrame*f,float*out){
 const cod1ActorRecord_t*a=&f->actor;
 const cod1ActorMotion_t*m=&a->motion;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 int count=C1PFShort(p,0x380);
 float aim[2],v[3];
 if(!a->dataInitialized||a->pathPlanning||m->busy)return 0;
 if(count>0){
  if(m->active||!a->pathGraphReceipt||!C1PFData(p,f->body.r.currentOrigin)||
     !G_Cod1NodeGraphPathRead(f->source,a->pathGraphReceipt))return 0;
 }else if(!ActorFloatReadCurrent(f))return 0;
 if(!r243_actor_float_game_scope(f))return 0;
 if(f->seal.method==R243_ACTOR_FLOAT_PATH){
  if(m->active)return 0;
  return ActorFloatRouteLength(p,out);
 }
 if(f->seal.method!=COD1_ACTOR_MOTION_ANGLE)return 0;
 /* Retain the live local mover until its graph successor is qualified.
  * Never fall through from an unqualified local owner to a second clock. */
 if(m->active)return ActorCourseMotionAngle(f,out);
 if(m->model||m->moving||m->assignment||m->route.headingValid)return 0;
 memcpy(aim,p+0x398,sizeof(aim));
 memcpy(v,a->defaults.lifeWords+(0x278-0x26c)/4,sizeof(v));
 if(memcmp(&a->nativeData.entity.angles[YAW],&f->body.r.currentAngles[YAW],sizeof(float)))return 0;
 return ActorFloatRouteAngle(count,aim,v,f->body.r.currentAngles[YAW],out);
}
/* Copy the complete, byte-compared owner records exactly once. Route
 * calls read only their own Sentient. Distance calls always replace
 * the full roster before admitting a callback. Connected slots and
 * active reservation fields are captured by their own readers. */
static void ActorFloatCapture(R243ActorFloatGameFrame*f,const R243ActorFloatRequest*q,
 const cod1ActorLease_t*l){
 const unsigned slot=q->entity.slot;
 if(l->kind==COD1_ACTOR_LEASE_ACTOR)memcpy(&f->actor,cod1Actors+l->actorIndex,sizeof(f->actor));
 else memset(&f->actor,0,sizeof(f->actor));
 memcpy(&f->body,g_entities+slot,sizeof(f->body));
 if(q->method==R243_ACTOR_FLOAT_ENEMY){
  memcpy(f->sentients,cod1Sentients,sizeof(f->sentients));
  memcpy(f->actorByEntity,cod1ActorByEntity,sizeof(f->actorByEntity));
  memcpy(f->sentientByEntity,cod1SentientByEntity,sizeof(f->sentientByEntity));
  /* A failed domain read still reports its counters. */
  memset(&f->domain,0,sizeof(f->domain));
  f->enemyCount=0;
 }else{
  memcpy(&f->ownSentient,cod1Sentients+l->sentientIndex,sizeof(f->ownSentient));
  f->ownActorRegistry=cod1ActorByEntity[slot];
  f->ownSentientRegistry=cod1SentientByEntity[slot];
 }
}
static int r243_actor_float_game_query(void*u,const R243ActorFloatRequest*input,R243ActorFloatReply*out,char*error,size_t cap,int(*current)(void*),void*context){
 R243ActorFloatGameFrame*f=NULL;R243ActorFloatRequest q;cod1ActorLease_t lease;
 const char *failure=NULL;
 int distance,ok=0;(void)u;
 if(!input||!out||!current||r243ActorFloatGameActive||r243ActorFloatGameNonce==UINT64_MAX||
    ActorFloatPrivate(input,sizeof(*input))||ActorFloatPrivate(out,sizeof(*out))||ActorFloatPrivate(error,cap)||
    !Cod1ActorFloatConsume(input,out,error,cap,current,context,level.time))return 0;
 q=*input;distance=q.method==R243_ACTOR_FLOAT_ENEMY;
 if(!R243ActorFloatMask(q.method)||!q.program||!q.runtime||!q.catalog||!q.call)return 0;
 if(!ActorFloatReceiver(&q.entity,q.method,&lease)){
  if(distance&&error&&cap)snprintf(error,cap,"GetClosestEnemySqDist: stale receiver %u/%u",q.entity.slot,q.entity.generation);
  return 0;
 }
 f=&cod1ActorFloatRead;
 f->q=f->seal=q;f->source=input;f->lease=lease;
 ActorFloatCapture(f,&q,&lease);
 f->epoch=cod1EntityEpoch;f->allocationSerial=cod1ActorSerial;f->hostNow=level.time;
 f->nonce=++r243ActorFloatGameNonce;f->current=current;f->context=context;
 f->reply.kind=COD1_FLOAT_VALUE;f->reply.bits=0x7fc00000u;
 if(distance){
  if(!G_Cod1AiDomainRead(&f->domain,NULL,0)){failure="map census";goto done;}
  if(!ActorFloatPlayers(f,1)){failure="player lifetime";goto done;}
  if(!ActorFloatOccupants(f,1)){failure="actor reservation";goto done;}
 }
 r243ActorFloatGameActive=f;
 if(!distance){
  float value;
  if(!ActorFloatRoute(f,&value)){
   if(error&&cap)snprintf(error,cap,"actor route requires current movement and path ownership");
   goto done;
  }
  memcpy(&f->reply.bits,&value,sizeof(value));
  if(!ActorFloatReplyValid(q.method,f->reply))goto done;
  if(g_debugMove.integer>1&&q.method==COD1_ACTOR_MOTION_ANGLE&&!f->actor.alive)
   G_Printf("[death motion] owner=%u generation=%u tick=%d angle=%.6g\n",q.entity.slot,q.entity.generation,q.now,value);
  *out=f->reply;ok=1;goto done;
 }
 /* The VM and Session callbacks run under the constructor read guard.
  * The census, paired reservations and all subsequent reads are pure. */
 if(!G_Cod1AiDomainFenceRead(&f->domain,f->hostNow,ActorFloatReadCurrent,f)){
  failure="AI census or read lease";goto done;
 }
 if(!r243_actor_float_game_scope(f)){failure="owner or sentient roster changed";goto done;}
 if(!ActorFloatDistance(f,&f->reply)){failure="enemy observation or position";goto done;}
 *out=f->reply;ok=1;
done:
 if(failure&&error&&cap)
  snprintf(error,cap,"GetClosestEnemySqDist: %s for %u/%u (spawners=%u retired=%u missing=%u)",
           failure,q.entity.slot,q.entity.generation,f->domain.spawnerRows,
           f->domain.retiredSpawnerRows,f->domain.unaccountedRows);
 r243ActorFloatGameActive=NULL;
 f->source=NULL;f->current=NULL;f->context=NULL;
 return ok;
}
static const R243ActorFloatHost r243ActorFloatGameHost={NULL,r243_actor_float_game_validate,r243_actor_float_game_query};
const R243ActorFloatHost*R243GameActorFloatHost(void){return &r243ActorFloatGameHost;}
