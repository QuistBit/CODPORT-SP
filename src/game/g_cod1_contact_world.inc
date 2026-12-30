/* Include from the spawn owner. This is a coverage check, not a second
 * set of constructors. A missing BSP trigger must not prove an empty
 * area merely because it was not inserted into the server sectors. */
#include "g_cod1_contact_world.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
typedef struct {
 uint64_t epoch,revision;
 unsigned records,matched;
 int live,failed,pending,sealed,implicitModel;
} C1CWDeclarations;
static C1CWDeclarations cod1ContactMap;
static void Cod1ContactBeginMap(void){
 C1CWDeclarations *m=&cod1ContactMap;
 uint64_t revision=m->revision;
 memset(m,0,sizeof(*m));
 m->revision=revision;
 if(!g_cod1MapEntities||!level.spawning||level.restarted||g_gametype.integer!=GT_SINGLE_PLAYER||
    !(m->epoch=G_Cod1EntityMapEpoch())||revision==UINT64_MAX)return;
 ++m->revision;m->live=1;
}
static void Cod1ContactRecord(unsigned ordinal){
 C1CWDeclarations *m=&cod1ContactMap;
 const char *name=NULL,*model=NULL;
 int i;
 if(!m->live||m->failed)return;
 if(!level.spawning||m->epoch!=G_Cod1EntityMapEpoch()||m->pending||
    !ordinal||ordinal!=m->records+1||level.numSpawnVars<1||level.numSpawnVars>MAX_SPAWN_VARS)goto fail;
 m->records=ordinal;
 for(i=0;i<level.numSpawnVars;i++){
  const char*k=level.spawnVars[i][0],*v=level.spawnVars[i][1];
  if(!k||!v)goto fail;
  if(!Q_stricmp(k,"classname")){if(name)goto fail;name=v;}
  if(!Q_stricmp(k,"model")){if(model)goto fail;model=v;}
 }
 if(!name||!*name)goto fail;
 if(Q_stricmpn(name,"trigger_",8)&&(!model||*model!='*'))return;
 m->implicitModel=!model&&(!strcmp(name,"trigger_multiple")||!strcmp(name,"trigger_once"));
 if(!m->implicitModel&&(!model||*model!='*'||!model[1]))goto fail;
 if(!strcmp(name,"trigger_multiple")||!strcmp(name,"trigger_once"))m->pending=2;
 else if(!strcmp(name,"trigger_use"))m->pending=3;
 else if(!strcmp(name,"trigger_lookat"))m->pending=4;
 else if(!strcmp(name,"trigger_damage"))m->pending=5;
 else if(!strcmp(name,"trigger_hurt"))m->pending=16;
 else if(!strcmp(name,"script_brushmodel"))m->pending=6;
 else if(!strcmp(name,"func_door_rotating"))m->pending=12;
 else if(!strcmp(name,"trigger_friendlychain"))m->pending=14;
 /* 3FC10 always assigns C4=0 to the separate collision-map descriptor. */
 else if(!strcmp(name,"script_vehicle_collmap"))m->pending=8;
 else goto fail;
 return;
fail:m->failed=1;
}
static void Cod1ContactOutcome(const GscEntityRef*ref,int spawned){
 C1CWDeclarations*m=&cod1ContactMap;
 const C1PathEntityRecord*r;
 const gentity_t*e;
 int k;
 if(!m->live||m->failed||!(k=m->pending))return;
 if(!level.spawning||m->epoch!=G_Cod1EntityMapEpoch()||!ref||!G_Cod1EntitySameAllocation(ref))goto fail;
 e=&g_entities[ref->slot];r=cod1PathEntities+ref->slot;
 if(!e->classname||e->client)goto fail;
 if(m->implicitModel){
  if(k!=2||!r->implicitModel||e->model||e->s.modelindex)goto fail;
 }else if(!e->model||*e->model!='*')goto fail;
 if(k==8){
  if(spawned||e->r.linked||e->r.contents||strcmp(e->classname,"script_vehicle_collmap"))goto fail;
 }else{
  if(!spawned||memcmp(&r->entity,ref,sizeof(*ref)))goto fail;
  if(k==12){
   if(r->kind!=12||strcmp(e->classname,"func_door_rotating")||r->doorStage<1)goto fail;
  }else if(!r->present||!e->r.linked||!e->r.bmodel||(!m->implicitModel&&e->s.modelindex<=0))goto fail;
  else if(k==6){
   if(r->kind||strcmp(e->classname,"script_brushmodel")||e->r.contents!=CONTENTS_SOLID||e->s.eType!=ET_MOVER)goto fail;
  }else if(r->kind!=k||r->birth!=3||
     ((k==2||k==14)?!G_Cod1PathTriggerMultipleCurrent(ref):
      k==16?!G_Cod1PathTriggerHurtCurrent(ref):!Cod1PathProjectionRecord(ref)))goto fail;
 }
 ++m->matched;m->pending=0;return;
fail:m->failed=1;
}
static void Cod1ContactSealMap(unsigned records,int complete){
 C1CWDeclarations*m=&cod1ContactMap;
 m->sealed=m->live&&!m->pending&&!m->failed&&complete&&m->epoch==G_Cod1EntityMapEpoch()&&
   level.spawning&&m->records==records;
 m->live=0;
}
/* The unfiltered area uses ordinary r.absmin/maxs even for actor rows.
 * CS_Area_r separately uses the registered native model area. Its two
 * real calls cannot see a projected damage brush's original C4, so
 * compare the physical list to an independent pass over linked rows. */
typedef struct {
 int busy,cancelled,count,now,frame,used;
 uint64_t epoch,revision;
 cod1ActorLease_t lease;
 cod1SpatialAreaQuery_t box;
 unsigned teamMask;
 void*pending;
 C1NWRow rows[MAX_GENTITIES];
 C1CWItem items[MAX_GENTITIES];
} C1CWWorld;
static C1CWWorld cod1ContactWorld;
/* 11E10 considers item handlers in the team area but does not let a
 * non-player take them. The world still needs their exact linked rows. */
static int Cod1ContactPickup(int kind){
 return kind==C1CW_IMMEDIATE_ITEM||kind==28||kind==29;
}
/* 1 publishes a row in out. 2 verifies a complete existing row in
 * place. Item side records are always built and checked separately. */
static int Cod1ContactRow(unsigned slot,unsigned mask,C1NWRow*out,C1CWItem*item,const C1NWRow*expected){
 C1PathEntityRecord*r=cod1PathEntities+slot;
 gentity_t*e=g_entities+slot;
 GscEntityRef ref;
 if(!e->r.linked||!e->inuse||e->s.number!=(int)slot||!G_Cod1EntityCapture(e,&ref))return 0;
 if(e->s.eType==ET_ITEM&&!(r->present&&!memcmp(&r->entity,&ref,sizeof(ref)))){
  /* GAME 1BA72 sets the same native mask for queued weapon drops.
   * Keep their independent ownership proof separate from script items. */
  if(!(e->cod1DroppedAmmo?G_Cod1ContactDropRead(&ref,item):G_Cod1ContactItemRead(&ref,item))||
     e->r.contents!=(CONTENTS_TRIGGER|CONTENTS_ITEM)||
     ((unsigned)e->r.contents&mask))return 0;
  memset(out,0,sizeof(*out));
  out->active=1;out->ref=ref;out->kind=C1CW_IMMEDIATE_ITEM;
  out->nativeContents=0x407c0108u;out->shape=e->r;out->state=e->s;
  return 1;
 }
 if(r->present&&r->birth==3&&!memcmp(&r->entity,&ref,sizeof(ref))&&
    (r->kind==2||r->kind==14||r->kind==16||r->kind==5||r->kind==8||r->kind==9||r->kind==13)){
  unsigned flags;
  if(!G_Cod1PathEntityRead(&ref,&flags))return 0;
  if(r->kind==8||r->kind==9){
   /* EntityRead checks the original health/weapon binding or the
    * selected weapon lifecycle. Preserve the engine's physical mask
    * separately from the native mask used by the GAME pass. */
   if(e->s.eType!=ET_ITEM||!e->item||r->nativeContents!=0x407c0108u||
      e->r.contents!=(CONTENTS_TRIGGER|CONTENTS_ITEM)||((unsigned)e->r.contents&mask))return 0;
  }else if(r->kind==5){
   if(!Cod1PathProjectionRecord(&ref)||r->nativeContents!=0x405c0008u||
      e->r.contents!=CONTENTS_TRIGGER||!e->classname||strcmp(e->classname,"trigger_damage"))return 0;
  }else if((unsigned)e->r.contents!=r->nativeContents)return 0;
  memset(out,0,sizeof(*out));
  out->active=1;out->ref=ref;out->kind=20+r->kind;out->flags=flags;
  out->nativeContents=r->nativeContents;out->shape=e->r;out->state=e->s;
  return 1;
 }
 if(expected&&expected->kind!=C1CW_IMMEDIATE_ITEM){
  /* The same classifier checks the entire owner, shape, state and
   * padding. Its final allocation check cannot call a provider. */
  if(!Cod1NavigationInspect(slot,mask,NULL,expected)||!expected->active||
     memcmp(&expected->ref,&ref,sizeof(ref))||
     (expected->kind==4&&(expected->nativeContents&mask)))return 0;
  return 2;
 }
 return Cod1NavigationWorldRow(slot,mask,out)&&out->active&&
    !memcmp(&out->ref,&ref,sizeof(ref))&&
    /* Other actors use model bounds in the masked result. They may
     * only be excluded here by their authenticated current contents. */
    (out->kind!=4||!(out->nativeContents&mask));
}
static int Cod1ContactWorldSame(const C1CWWorld*w){
 return w==&cod1ContactWorld&&w->busy&&!w->cancelled&&cod1ContactMap.sealed&&
  w->revision==cod1ContactMap.revision&&w->epoch==cod1ContactMap.epoch&&
  w->epoch==G_Cod1EntityMapEpoch()&&g_cod1MapEntities&&!level.spawning&&!level.restarted&&
  g_gametype.integer==GT_SINGLE_PLAYER&&!cod1PathWorldPhase&&
  level.num_entities==w->count&&level.time==w->now&&level.framenum==w->frame;
}
/* Inspect the binary32 exponent without converting a NaN. Both ends
 * of every axis must be finite even after a separating axis was found. */
static int Cod1ContactAxis(const float *lo,const float *hi){
 uint32_t a,b;
 memcpy(&a,lo,sizeof(a));memcpy(&b,hi,sizeof(b));
 return (a&0x7f800000u)!=0x7f800000u&&(b&0x7f800000u)!=0x7f800000u&&*lo<=*hi;
}
static int Cod1ContactSweep(C1CWWorld*w,int prepare){
 int i,n=0,self=0;
 if(!Cod1ContactWorldSame(w))return 0;
 for(i=0;i<w->count;i++){
  const gentity_t*e=g_entities+i;
  C1NWRow v;
  C1CWItem item;
  if(!e->r.linked)continue;
  if(!e->inuse||e->s.number!=i)return 0;
  const float *lo=e->r.absmin,*hi=e->r.absmax;
  if(!Cod1ContactAxis(lo,hi)||!Cod1ContactAxis(lo+1,hi+1)||!Cod1ContactAxis(lo+2,hi+2))return 0;
  if(lo[0]>w->box.maxs[0]||hi[0]<w->box.mins[0]||
     lo[1]>w->box.maxs[1]||hi[1]<w->box.mins[1]||
     lo[2]>w->box.maxs[2]||hi[2]<w->box.mins[2])continue;
  /* Keep the original refusal diagnostics, including a changed row
   * versus an invalid live row. Never reuse proof from an earlier pass. */
  const C1NWRow*expected=!prepare&&n<w->used&&g_debugMove.integer<=1?w->rows+n:NULL;
  int result=Cod1ContactRow(i,w->teamMask|0x800000u,&v,&item,expected);
  if(!result){
   if(g_debugMove.integer>1)G_Printf("[contact row] refused owner=%u tick=%d slot=%d type=%d drop=%d\n",
    w->lease.entity.slot,level.time,i,e->s.eType,e->cod1DroppedAmmo);
   return 0;
  }
  const C1NWRow*row=result==2?expected:&v;
  if(!row)return 0;
  if(row->kind==C1CW_IMMEDIATE_ITEM){
   if(prepare)w->items[n]=item;
   else if(n>=w->used||w->rows[n].kind!=row->kind||!R242ExactATRBytesEqual(w->items+n,&item,sizeof(item)))return 0;
  }
  if(i==(int)w->lease.entity.slot){
   if(self++||row->kind!=4||!row->actor.linked||memcmp(&row->actor.lease,&w->lease,sizeof(w->lease)))return 0;
  }
  if(prepare)w->rows[n]=v;
  else if(n>=w->used||(result!=2&&!R242ExactATRBytesEqual(&w->rows[n],&v,sizeof(v))))return 0;
  ++n;
 }
 if(prepare)w->used=n;
 return self==1&&n==w->used&&Cod1ContactWorldSame(w);
}
static int Cod1ContactListed(const C1CWWorld*w,int n,const int*slots,unsigned mask){
 unsigned char seen[MAX_GENTITIES]={0};
 int i,left=n;
 if(n<0||n>w->count)return 0;
 for(i=0;i<n;i++){
  int slot=slots[i];
  if(slot<0||slot>=w->count||seen[slot])return 0;
  seen[slot]=1;
 }
 for(i=0;i<w->used;i++){
  const C1NWRow*v=w->rows+i;
  /* CS_Contents consults registered actor contents but sees the physical
   * mask for both the damage brush and the port item. The native mask is handled separately. */
  unsigned contents=(v->kind==25||Cod1ContactPickup(v->kind))?(unsigned)v->shape.contents:v->nativeContents;
  if(mask&&!(contents&mask))continue;
  if(!seen[v->ref.slot])return 0;
  --left;
 }
 return !left;
}
#include "g_cod1_contact_damage.inc"
static int Cod1ContactAreas(const cod1ActorLease_t*lease,unsigned team,int(*current)(void*),void*ctx,C1CWNotify notify){
 int brushes=0;
 int narrow=1;
 C1CWWorld*w=&cod1ContactWorld;
 int slots[MAX_GENTITIES],order[MAX_GENTITIES],i,pass,n,status,ok=0;
 cod1SpatialAreaQuery_t q;
 const gentity_t*e;
 if(w->busy){w->cancelled=1;return 0;}
 if(!lease||!current||!ctx||!lease->serial||lease->kind!=COD1_ACTOR_LEASE_ACTOR||
    team<1||team>4||!cod1ContactMap.sealed||!G_Cod1EntitySameAllocation(&lease->entity)||
    level.num_entities<=0||level.num_entities>MAX_GENTITIES||lease->entity.slot>=(unsigned)level.num_entities)return 0;
 w->busy=1;w->cancelled=w->used=0;
 w->lease=*lease;w->count=level.num_entities;w->now=level.time;w->frame=level.framenum;
 w->revision=cod1ContactMap.revision;w->epoch=lease->entity.epoch;
 /* 11E6E has no team-trigger query for team 4. The independent
  * 11C10 pass over 00800000 still runs on the same actor bounds. */
 w->teamMask=team==4?0:0x40000u<<(team-1);
 w->box.version=COD1_SPATIAL_VERSION;w->box.bytes=sizeof(w->box);w->box.contentsMask=0;
 e=g_entities+lease->entity.slot;
 for(i=0;i<3;i++){
  float x=e->r.currentOrigin[i],d=i==2?52.f:40.f;
  if(!isfinite(x)||fabsf(x)>1000000.f)goto done;
  w->box.mins[i]=x-d;w->box.maxs[i]=x+d;
 }
 if(!Cod1ContactSweep(w,1))goto done;
 q=w->box;
 n=trap_EntitiesInBox(q.mins,q.maxs,order,MAX_GENTITIES);
 if(memcmp(&q,&w->box,sizeof(q))||current(ctx)!=1||!Cod1ContactSweep(w,0)||
    !Cod1ContactListed(w,n,order,0))goto done;
 for(pass=w->teamMask?0:1;pass<2;pass++){
  cod1SpatialAreaQuery_t expected=w->box;
  expected.contentsMask=pass?0x800000u:w->teamMask;
  q=expected;n=-1;
  status=trap_Cod1SpatialArea(&q,slots,MAX_GENTITIES,&n);
  /* Team-enabled multiples are real members of this physical list.
   * Check every slot before the capsule pass. The independent secondary
   * channel still requires an empty result. */
  if(memcmp(&q,&expected,sizeof(q))||current(ctx)!=1||!Cod1ContactSweep(w,0)||
     status!=COD1_SPATIAL_OK||!Cod1ContactListed(w,n,slots,expected.contentsMask)||(pass&&n))goto done;
  if(!pass){
   for(i=0;i<w->used;i++){
    const C1NWRow*v=w->rows+i;
    if(v->nativeContents&0x800000u)goto done;
    if(!(v->nativeContents&w->teamMask))continue;
    /* Original 11E10 considers the item's handler and type, then
     * skips its narrow phase for this non-player actor. The whole
     * linked item remains in every unfiltered and ownership check. */
    if(Cod1ContactPickup(v->kind)&&notify)continue;
    if(!notify||(v->kind!=25&&v->kind!=22&&v->kind!=36))goto done;
    ++brushes;
   }
   if(brushes&&!(narrow=Cod1ContactBrushes(w,current,ctx,notify,order)))goto done;
  }else if(brushes&&!Cod1ContactBrushesCurrent(w))goto done;
 }
 ok=narrow;
done:
 w->used=0;w->busy=0;return ok;
}
int G_Cod1MapEmptyContacts(const cod1ActorLease_t*lease,unsigned team,int(*current)(void*),void*ctx){
 return Cod1ContactAreas(lease,team,current,ctx,NULL);
}
int G_Cod1MapActorContacts(const cod1ActorLease_t*lease,unsigned team,int(*current)(void*),void*ctx,C1CWNotify notify){
 return notify?Cod1ContactAreas(lease,team,current,ctx,notify):0;
}
