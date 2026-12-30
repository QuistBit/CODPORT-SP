/* X45. A consistency checker for supplied observations only. Never executes MAIN. */
#ifndef X45_FIRST_H
#define X45_FIRST_H
#include "../x43/phase.h"
enum X45Kind {
 X45_INVALID, X45_INIT_READ, X45_OLD_INITIAL_STOP, X45_ORDINARY,
 X45_RESUME4, X45_SCRIPT_QUEUE, X45_NO_DECISION, X45_STALE, X45_REPEAT,
 X45_RESERVED, X45_TRANSFERRED, X45_FULL, X45_CLASS_PENDING
};
typedef struct {
 X43View vm; /* source and selection must be absent on a genuine INIT read */
 X43U liveLease,originSession,originEpoch,outer,outerGeneration,linkStamp;
 X43U enteredMs,tick,gameFrame,faceIdentity,handler,due,faceFrame,done,open,count,nextNote,poison;
 X43U hostNow,logicalMs,bucket,frameOpen,frameGeneration;
 X43U active,selected,scripted,actual,critical,normalEmpty,prefixUnused,unattached;
 X43U ownerCurrent,projectionCurrent,recordVisit,motionVisit,linked,terminal;
 X43U scriptPassed,scriptIdle,ai,aiRevision,tagSerial,registry,accuracyInputs;
 X43U resumed4,initialStop,previousMainValid;
 uint32_t position[3],nativePosition[3],angles[3],nativeAngles[3];
} X45Input;
typedef struct {
 X45Input observed; /* captured at the decision boundary, not from an old log */
 X43U provider,invocation,held,planCount,playerGeneration,playerSerial,playerLife;
 X43U team,enemyKnown,enemy,favorite,entityGoal,enemyDeadline;
 X43U required,issued,sampleCurrent,rankCurrent,rankTarget,threatApplied;
 X43U goalCurrent,pathCurrent,movementCurrent,orientationCurrent,positionCurrent;
 X43U decided,source,category,nativeClass,admission,resourcesCurrent;
} X45Think;
typedef struct {X45Think decision;unsigned phase;} X45Row;
typedef struct X45Book {
 const struct X45Book*self;
 X43U session,epoch,program,now,gameFrame;
 unsigned count;
 X45Row rows[4]; /* test capacity only */
} X45Book;
static int x45_pose(const uint32_t a[3],const uint32_t b[3]){
 if(memcmp(a,b,3*sizeof(*a)))return 0;
 for(unsigned i=0;i<3;i++)if((a[i]&0x7f800000u)==0x7f800000u)return 0;
 return 1;
}
/* Historical cases identify another protocol. No replacement or KEEP is authorized. */
static unsigned x45_read(const X45Input*r){
 if(!r)return X45_INVALID;
 const X43View*v=&r->vm;
 const X43Key*k=&v->key;
 if(r->liveLease!=1||r->ownerCurrent!=1||!k->epoch||!k->allocation||!k->actor||
    !k->runtime||!k->catalog||!k->treeOwner||!k->init||!k->session||!k->program||
    !k->gameFrame||!k->slot||!v->controller||r->originSession!=k->session||
    r->originEpoch!=k->epoch||r->faceIdentity!=k->treeOwner)return X45_INVALID;
 if(v->queuedCommand)return X45_SCRIPT_QUEUE;
 if(v->task||v->serial||v->receipt||v->refs||v->pins||v->selection||v->source||
    v->status||v->waiting||r->previousMainValid||r->resumed4||r->initialStop){
  if(!v->task||!v->serial||!v->receipt||v->refs!=1||v->pins||r->previousMainValid!=1||
     (v->status!=X43_EVENT&&v->status!=X43_SLEEP)||v->state!=4||v->normal)return X45_INVALID;
  if(r->initialStop==1&&!v->selection&&!v->source&&!r->resumed4)return X45_OLD_INITIAL_STOP;
  if(!r->initialStop&&v->selection&&r->resumed4==1&&v->source==4)return X45_RESUME4;
  if(!r->initialStop&&v->selection&&!r->resumed4&&(v->source==1||v->source==2))return X45_ORDINARY;
  return X45_INVALID;
 }

 if(k->source||k->now>0xffffff||k->now<50||k->previous!=k->now-50||
    !r->outerGeneration||!r->linkStamp||
    (r->outer==k->slot&&r->outerGeneration!=k->allocation)||
    r->enteredMs!=k->now||r->tick!=k->now||r->gameFrame!=k->gameFrame||
    r->handler!=2||r->due!=k->now||r->faceFrame||r->done||r->open||r->count||
    r->nextNote||r->poison||r->hostNow||r->logicalMs||r->bucket||r->frameOpen||
    r->frameGeneration||r->active!=1||r->selected!=1||r->scripted!=1||
    r->actual!=4||r->critical!=4||v->state!=4||v->normal||r->normalEmpty!=1||
    r->prefixUnused!=1||r->unattached!=1||r->projectionCurrent!=1||
    !v->tree||v->tree!=v->projectedTree||!v->record||v->record!=v->projectedRecord||
    r->recordVisit||r->motionVisit||r->linked!=1||r->terminal!=1||
    r->scriptPassed!=1||r->scriptIdle!=1||r->ai!=1||
    !x45_pose(r->position,r->nativePosition)||!x45_pose(r->angles,r->nativeAngles))return X45_INVALID;
 return X45_INIT_READ;
}
static unsigned x45_decision(const X45Input*r,const X45Think*t){
 unsigned kind=x45_read(r);
 if(kind!=X45_INIT_READ)return kind;
 if(!t)return X45_NO_DECISION;
 if(memcmp(r,&t->observed,sizeof *r))return X45_STALE;
 if(!t->provider||!t->invocation||t->held!=1||t->planCount!=1||
    !t->playerGeneration||!t->playerSerial||!t->playerLife||t->team!=1||
    t->enemyKnown!=1||t->enemy||t->favorite||t->entityGoal||
    (t->enemyDeadline&&r->tick>=t->enemyDeadline)||
    t->required>1||t->issued!=t->required||t->sampleCurrent!=1||
    t->rankCurrent!=1||t->rankTarget||t->threatApplied!=1||
    t->goalCurrent!=1||t->pathCurrent!=1||t->movementCurrent!=1||
    t->orientationCurrent!=1||t->positionCurrent!=1||t->decided!=1||
    (t->source!=1&&t->source!=2)||t->category!=(t->source==1?7u:1u)||
    t->nativeClass>1||t->admission!=1||t->resourcesCurrent!=1)return X45_NO_DECISION;
 return X45_INIT_READ;
}
static unsigned x45_reserve(X45Book*b,const X45Input*r,const X45Think*t,unsigned*index){
 unsigned kind=x45_decision(r,t);
 if(kind!=X45_INIT_READ)return kind;
 if(!b||!index||b->count>4||(b->self&&b->self!=b))return X45_INVALID;
 const X43Key*k=&r->vm.key;
 /* Bound only the fixture handoff; origin reads do not depend on X43 queue capacity. */
 X43Guard check={0};X43View proposed=r->vm;
 proposed.key.source=t->source;
 if(!x43_initial(&check,&proposed))return X45_INVALID;
 if(!b->self){
  if(b->count)return X45_INVALID;
  b->self=b;b->session=k->session;b->epoch=k->epoch;b->program=k->program;
  b->now=k->now;b->gameFrame=k->gameFrame;
 }
 if(b->session!=k->session||b->epoch!=k->epoch||b->program!=k->program||
    b->now!=k->now||b->gameFrame!=k->gameFrame)return X45_STALE;
 for(unsigned i=0;i<b->count;i++){
  X45Row*row=b->rows+i;
  const X43Key*old=&row->decision.observed.vm.key;
  if(old->slot==k->slot&&old->allocation==k->allocation){
   if(old->actor!=k->actor)return X45_STALE;
   if(row->phase==X45_RESERVED)row->phase=X45_STALE;
   return X45_REPEAT;
  }
  if(old->actor==k->actor)return X45_STALE;
  if(old->slot==k->slot&&row->phase==X45_RESERVED)return X45_STALE;
 }
 if(b->count==4)return X45_FULL;
 *index=b->count++;
 b->rows[*index]=(X45Row){*t,X45_RESERVED};
 return X45_RESERVED;
}
static unsigned x45_finish(X45Book*b,unsigned index,const X45Input*live,const X45Think*t,int success,X43Guard*trace){
 if(!b||b->self!=b||b->count>4||index>=b->count)return X45_INVALID;
 X45Row*row=&b->rows[index];
 if(row->phase!=X45_RESERVED)return X45_REPEAT;
 if(t){
  const X43Key*a=&row->decision.observed.vm.key,*c=&t->observed.vm.key;
  if(a->actor!=c->actor||a->slot!=c->slot||a->allocation!=c->allocation||
     a->epoch!=c->epoch||a->session!=c->session)return X45_STALE;
 }
 row->phase=X45_STALE;
 if(success!=1||!trace||x45_decision(live,t)!=X45_INIT_READ||
    memcmp(t,&row->decision,sizeof *t))return X45_STALE;
 if(!t->nativeClass){
  row->phase=X45_CLASS_PENDING;
  return X45_CLASS_PENDING; /* E0654 ordinary selection commits class 1. */
 }
 X43View transferred=live->vm;
 transferred.key.source=t->source;
 if(!x43_initial(trace,&transferred))return X45_STALE;
 row->phase=X45_TRANSFERRED;
 return X45_TRANSFERRED;
}
#endif
