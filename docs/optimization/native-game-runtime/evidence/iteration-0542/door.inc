/* GAME 29110 -> 28630 -> 285E0. The regular map dispatch establishes the
 * birth. Store no additional state in a saved or networked entity. */
#include <math.h>
void Reached_BinaryMover(gentity_t*);
void Blocked_DoorRotate(gentity_t*,gentity_t*);
void finishSpawningKeyedMover(gentity_t*);
void ReturnToPos1Rotate(gentity_t*);
void Think_MatchTeam(gentity_t*);
void Touch_DoorTrigger(gentity_t*,gentity_t*,trace_t*);

static int Cod1DoorLink(const GscEntityRef*ref,gentity_t*e,int op,int model){
 int i,now=level.time;gentity_t before=*e,after;
 if(op==0)trap_SetBrushModel(e,e->model);
 else if(op==1)trap_LinkEntity(e);
 else trap_AdjustAreaPortalState(e,qtrue);
 if(!G_Cod1EntitySameAllocation(ref)||level.time!=now)return 0;
 after=*e;if(op==2)return !memcmp(&before,&after,sizeof(before));
 if(!after.r.linked)return 0;
 if(!op){
  if(!after.r.bmodel||after.s.modelindex!=model||after.r.contents!=-1)return 0;
  after.s.modelindex=before.s.modelindex;after.r.bmodel=before.r.bmodel;
  after.r.contents=before.r.contents;
  VectorCopy(before.r.mins,after.r.mins);VectorCopy(before.r.maxs,after.r.maxs);
 }
 for(i=0;i<3;i++){
  if(!isfinite(e->r.mins[i])||!isfinite(e->r.maxs[i])||e->r.mins[i]>e->r.maxs[i]||
     !isfinite(e->r.absmin[i])||!isfinite(e->r.absmax[i])||e->r.absmin[i]>e->r.absmax[i])return 0;
 }
 after.r.linked=before.r.linked;after.r.linkcount=before.r.linkcount;after.s.solid=before.s.solid;
 VectorCopy(before.r.absmin,after.r.absmin);VectorCopy(before.r.absmax,after.r.absmax);
 return !memcmp(&before,&after,sizeof(before));
}
static int Cod1DoorTemporarilyMasked(const GscEntityRef*ref){
 const C1PathWorldRow*r;
 if(cod1PathWorldPhase!=2||!cod1PathWorldUsable||!cod1PathWorldReceipt||
    ref->slot>=(unsigned)cod1PathWorldCount||ref->epoch!=cod1PathWorldEpoch)return 0;
 r=cod1PathWorldRows+ref->slot;
 return r->active&&!r->isActor&&(r->flags&0x1000u)&&r->contents==0xffffffffu&&
  r->ref.slot==ref->slot&&r->ref.epoch==ref->epoch&&r->ref.generation==ref->generation;
}
static int Cod1DoorCurrentBody(const C1PathEntityRecord*r,const gentity_t*e,int dispatch){
 entityShared_t actual;
 int child=r->kind==13;
 if(!G_Cod1EntitySameAllocation(&r->entity)||e!=g_entities+r->entity.slot||
    !r->present||r->birth!=3||e->client||!e->r.linked||!e->classname||e->teamchain||
    memcmp(&e->s,&r->modelState,sizeof(e->s)))return 0;
 actual=e->r;
 if(!child&&!actual.contents&&Cod1DoorTemporarilyMasked(&r->entity))actual.contents=-1;
 if(memcmp(&actual,&r->shape,sizeof(actual)))return 0;
 if(child)return !strcmp(e->classname,"noclass")&&!e->r.bmodel&&e->r.contents==0x1c0000&&
  !r->flags&&e->parent==g_entities+r->doorPeer.slot&&e->touch==Touch_DoorTrigger&&!e->use&&!e->think;
 return r->kind==12&&r->flags==0x1000u&&e->r.bmodel&&e->s.eType==ET_MOVER&&
  !strcmp(e->classname,"func_door_rotating")&&e->model&&!strcmp(e->model,r->modelName)&&
  e->spawnflags==r->spawnflags&&!e->team&&!e->targetname&&e->key==KEY_NONE&&
  e->flags==((e->spawnflags&2)?FL_TOGGLE:0)&&e->speed==1000&&e->wait==2000&&e->angle==90&&
  e->rotate[0]==0&&e->rotate[1]==1&&e->rotate[2]==0&&
  e->moverState==((r->doorStage==3&&(r->spawnflags&1))?MOVER_POS2ROTATE:MOVER_POS1ROTATE)&&
  !!e->takedamage==(r->doorStage==3)&&e->blocked==Blocked_DoorRotate&&
  e->reached==Reached_BinaryMover&&e->use==Use_BinaryMover&&!e->touch&&
  e->think==(r->doorStage==1?finishSpawningKeyedMover:
   r->doorStage==3&&(r->spawnflags&1)?ReturnToPos1Rotate:Think_MatchTeam)&&
  e->nextthink==(dispatch?0:r->doorDue);
}
static int Cod1DoorCurrent(const GscEntityRef*ref){
 C1PathEntityRecord*r,*peer;
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 r=cod1PathEntities+ref->slot;
 if(!Cod1DoorCurrentBody(r,g_entities+ref->slot,0))return 0;
 if(r->doorStage<3)return r->kind==12;
 if(!G_Cod1EntitySameAllocation(&r->doorPeer))return 0;
 peer=cod1PathEntities+r->doorPeer.slot;
 return peer->doorStage==3&&peer->kind==(r->kind==12?13:12)&&
  peer->doorPeer.slot==ref->slot&&peer->doorPeer.epoch==ref->epoch&&peer->doorPeer.generation==ref->generation&&
  Cod1DoorCurrentBody(peer,g_entities+r->doorPeer.slot,0);
}
static void Cod1DoorSave(C1PathEntityRecord*r,const gentity_t*e,int stage){
 r->shape=e->r;r->modelState=e->s;r->birth=3;r->present=1;
 r->doorDue=e->nextthink;r->doorStage=stage;
}
static int Cod1DoorSpawn(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;int i,model=0;
 if(!level.spawning||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 if(r->kind!=12||r->birth!=2||r->present||!r->zeroAngles||
    r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||
    e->client||e->r.linked||e->r.bmodel||e->r.contents||e->flags||e->team||e->targetname||
    e->think||e->touch||e->use||e->takedamage||e->health||e->speed||e->wait||e->angle||
    (e->spawnflags!=0&&e->spawnflags!=3)||!e->model||*e->model!='*'||
    !r->modelName[0]||strcmp(e->model,r->modelName)||level.time>INT_MAX-200)return 0;
 /* Restrict this constructor to the actual authored parameter set. Other
  * configurations retain normal mover dispatch and no new path authority. */
 for(i=0;i<level.numSpawnVars;i++){
  const char*k=level.spawnVars[i][0];
  if(!k||(Q_stricmp(k,"classname")&&Q_stricmp(k,"model")&&Q_stricmp(k,"origin")&&Q_stricmp(k,"spawnflags")))return 0;
 }
 for(i=1;e->model[i];i++){
  int digit=e->model[i]-'0';
  if(digit<0||digit>9||model>(INT_MAX-digit)/10)return 0;
  model=model*10+digit;
 }
 if(!model||model>=MAX_INLINE_MODELS)return 0;
 for(i=0;i<3;i++)if(!isfinite(e->s.origin[i]))return 0;
 e->speed=1000;e->angle=90;e->wait=2000;e->key=KEY_NONE;
 if(e->spawnflags&2)e->flags|=FL_TOGGLE;
 VectorSet(e->rotate,0,1,0);
 G_SetOrigin(e,e->s.origin);G_SetAngle(e,e->s.angles);
 if(!Cod1DoorLink(&ref,e,0,model)||strcmp(e->model,r->modelName))return 1;
 e->use=Use_BinaryMover;e->reached=Reached_BinaryMover;e->moverState=MOVER_POS1ROTATE;
 e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->s.eType=ET_MOVER;
 if(!Cod1DoorLink(&ref,e,1,model)||strcmp(e->model,r->modelName))return 1;
 e->s.apos.trDuration=e->gDuration=e->gDurationBack=1000;
 e->nextthink=level.time+100;e->think=finishSpawningKeyedMover;e->blocked=Blocked_DoorRotate;
 r->flags=0x1000u;r->nativeContents=0xffffffffu;
 Cod1DoorSave(r,e,1);return 1;
}
int G_Cod1PathDoorScheduled(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;
 if((e->think!=finishSpawningKeyedMover&&e->think!=Think_MatchTeam)||
    !g_cod1MapEntities||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 return r->kind==12&&r->doorStage&&r->entity.epoch==ref.epoch&&r->entity.generation==ref.generation;
}
int G_Cod1PathDoorThink(gentity_t*e,int stage){
 GscEntityRef ref,child;C1PathEntityRecord*r,*c;gentity_t*h,owner,linked;
 vec3_t mins,maxs,angle;int i,axis=0,now=level.time;
 if(!g_cod1MapEntities||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 if(r->kind!=12||!r->doorStage||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation)return 0;
 if(stage!=r->doorStage||now<r->doorDue||level.spawning||level.restarted||
    cod1PathWorldPhase||!Cod1DoorCurrentBody(r,e,1)){r->present=0;return 1;}
 if(stage==1){
  if(now>INT_MAX-100){r->present=0;return 1;}
  e->nextthink=now+100;e->think=Think_MatchTeam;Cod1DoorSave(r,e,2);return 1;
 }
 r->present=0;
 if(level.num_entities>=ENTITYNUM_MAX_NORMAL&&!G_EntitiesFree())return 1;
 VectorCopy(e->r.absmin,mins);VectorCopy(e->r.absmax,maxs);
 for(i=1;i<3;i++)if(maxs[i]-mins[i]<maxs[axis]-mins[axis])axis=i;
 mins[axis]-=120;maxs[axis]+=120;
 e->takedamage=qtrue;owner=*e;
 h=G_Spawn();
 if(!G_Cod1EntityCapture(h,&child)||child.slot==ref.slot)return 1;
 if(!G_Cod1EntitySameAllocation(&ref)||level.time!=now||memcmp(&owner,e,sizeof(owner)))goto fail;
 c=cod1PathEntities+child.slot;
 if(c->entity.epoch==child.epoch&&c->entity.generation==child.generation&&c->present)goto fail;
 VectorCopy(mins,h->r.mins);VectorCopy(maxs,h->r.maxs);
 h->parent=e;h->r.contents=CONTENTS_TRIGGER;h->touch=Touch_DoorTrigger;
 if(!Cod1DoorLink(&child,h,1,0)||!G_Cod1EntitySameAllocation(&ref)||memcmp(&owner,e,sizeof(owner)))goto fail;
 linked=*h;e->s.pos.trTime=e->s.apos.trTime=now;
 if(!Cod1DoorLink(&ref,e,1,0)||!G_Cod1EntitySameAllocation(&child)||memcmp(h,&linked,sizeof(linked)))goto fail;
 h->r.contents=0x1c0000;linked=*h;
 if(e->spawnflags&1){
  e->think=ReturnToPos1Rotate;VectorCopy(e->r.currentAngles,angle);angle[1]+=e->angle;
  VectorCopy(angle,e->s.apos.trBase);VectorCopy(angle,e->r.currentAngles);e->moverState=MOVER_POS2ROTATE;
  if(!Cod1DoorLink(&ref,e,1,0)||!G_Cod1EntitySameAllocation(&child)||memcmp(h,&linked,sizeof(linked))||
     !Cod1DoorLink(&ref,e,2,0)||!G_Cod1EntitySameAllocation(&child)||memcmp(h,&linked,sizeof(linked)))goto fail;
 }
 if(!G_Cod1EntitySameAllocation(&ref)||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||
    r->kind!=12||r->doorStage!=2||r->present||!e->model||strcmp(r->modelName,e->model))goto fail;
 memset(c,0,sizeof(*c));c->entity=child;c->kind=13;c->nativeContents=0x1c0000;
 c->doorPeer=ref;r->doorPeer=child;Cod1DoorSave(c,h,3);Cod1DoorSave(r,e,3);
 return 1;
fail:
 if(G_Cod1EntitySameAllocation(&child))G_FreeEntity(h);
 return 1;
}
int G_Cod1PathDoorTouchCurrent(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;
 if(!g_cod1MapEntities)return 1;
 if(!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 return r->kind!=13||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||
  Cod1DoorCurrent(&ref);
}
