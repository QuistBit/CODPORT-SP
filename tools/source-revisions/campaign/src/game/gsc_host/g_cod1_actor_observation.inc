/* Private storage bodies. They prove actual storage identities, never the
 * authority to execute Think4/Think9 or a source/current transition. A future
 * native caller needs its own exact owner/current fences before invoking the
 * write body. No source-ready/visibility/target selection result is supplied.
 */
static int ActorPerceptionMemberLease(const cod1SentientRecord_t*candidate,
 cod1ActorLease_t*out){
 unsigned i;cod1ActorLease_t q;
 if(!candidate||!out)return 0;
 for(i=0;i<COD1_SENTIENT_CAPACITY;i++)if(candidate==cod1Sentients+i)break;
 if(i==COD1_SENTIENT_CAPACITY)return 0;
 /* Only now read the physically established member. */
 memset(&q,0,sizeof(q));q.entity=candidate->owner;q.serial=candidate->serial;
 q.sentientIndex=i;q.actorIndex=candidate->actorIndex;q.kind=candidate->kind;
 if(!ActorLeaseValid(&q))return 0;*out=q;return 1;
}
static int ActorPerceptionPoolRead(c1per14ScanCell_t*out){
 unsigned i;cod1ActorLease_t q;c1per14ScanCell_t cells[C1PER14_SLOTS];
 if(!out||COD1_SENTIENT_CAPACITY!=C1PER14_SLOTS||!ActorMapAvailable())return 0;
 for(i=0;i<C1PER14_SLOTS;i++){
  const cod1SentientRecord_t*s=cod1Sentients+i;
  if(s->activation>=0&&!ActorPerceptionMemberLease(s,&q))return 0;
  cells[i].activation=s->activation;cells[i].team=s->defaults.team;
 }
 memcpy(out,cells,sizeof(cells));return 1;
}
/* -2 invalid physical owner/pool, -1 genuine exhausted scan, >=0 actual
 * member index. Actor and player sentients are both represented. No filters
 * based on health, enemyKnown, busy or task count are introduced. */
static int ActorPerceptionFirstBody(uint32_t mask,cod1ActorLease_t*out){
 c1per14ScanCell_t cells[C1PER14_SLOTS];int index;cod1ActorLease_t q;
 if(!out||!ActorPerceptionPoolRead(cells))return C1PER14_INVALID;
 index=C1PER14_Scan(cells,0,mask);
 if(index>=0){if(!ActorPerceptionMemberLease(cod1Sentients+index,&q))return C1PER14_INVALID;*out=q;}
 return index;
}
static int ActorPerceptionNextBody(const cod1SentientRecord_t*prior,
 const cod1ActorLease_t*priorIdentity,uint32_t mask,cod1ActorLease_t*out){
 c1per14ScanCell_t cells[C1PER14_SLOTS];cod1ActorLease_t q;int index;
 if(!priorIdentity||!out||!ActorPerceptionMemberLease(prior,&q)||
    memcmp(&q,priorIdentity,sizeof(q))||!ActorPerceptionPoolRead(cells))return C1PER14_INVALID;
 index=C1PER14_Scan(cells,q.sentientIndex+1,mask);
 if(index>=0){if(!ActorPerceptionMemberLease(cod1Sentients+index,&q))return C1PER14_INVALID;*out=q;}
 return index;
}
/* Existing13590 publishes native entity E0 into r.currentOrigin; the public
 * EntityGetPose reads the same current pose, and player publication shares it.
 * No Actor-only NativeData projection or trajectory is used here. */
static int ActorObservationCurrentPose(const GscEntityRef*ref,uint32_t bits[3]){
 if(!ref||!bits||!G_Cod1EntitySameAllocation(ref))return 0;
 memcpy(bits,g_entities[ref->slot].r.currentOrigin,12);return 1;
}
/* Retirement clears the binding and the first word of the native row.
 * Reject any surviving mismatched binding here, without reassigning it or
 * discarding the historical tail of the row. */
static int ActorObservationWriteBody(const cod1ActorLease_t*observer,
 const cod1SentientRecord_t*target,const cod1ActorLease_t*targetIdentity){
 cod1ActorLease_t observed;c1per14Observation_t input;cod1ActorRecord_t*a;
 Cod1ObservationTarget*binding;
 if(!observer||!targetIdentity||!ActorLeaseValid(observer)||
    observer->kind!=COD1_ACTOR_LEASE_ACTOR||level.time<0||
    !ActorPerceptionMemberLease(target,&observed)||
    memcmp(&observed,targetIdentity,sizeof(observed)))return 0;
 a=cod1Actors+observer->actorIndex;binding=a->observationTargets+observed.sentientIndex;
 if(binding->serial&&(binding->serial!=observed.serial||!ActorRefEqual(&binding->owner,&observed.entity)))return 0;
 memset(&input,0,sizeof(input));input.time=(uint32_t)level.time;
 /* Copy actual entity E0 bits, including unchanged bit patterns. */
 if(!ActorObservationCurrentPose(&observed.entity,input.targetOrigin)||
    !ActorObservationCurrentPose(&observer->entity,input.observerOrigin))return 0;
 input.sentient54=target->observation54;input.sentient58=target->observation58;
 /* All checks precede actual stores; no callback or failure below. */
 C1PER14_Observe(&a->observations.row[observed.sentientIndex],&input);
 binding->serial=observed.serial;binding->owner=observed.entity;
 return 1; /* Port storage-operation result, not native Think return. */
}

/* Native6AD50 initial4FD10 cohort, BEFORE4D7E0/aitype. Only the private
 * projected Session prepare caller below may select this fresh-owner phase.
 * Stage all rows first: invalid late pool/identity cannot partially seed it. */
static int ActorObservationSeedInitial(const cod1ActorLease_t*observer){
 cod1ActorRecord_t*a;c1per14ScanCell_t cells[C1PER14_SLOTS];
 cod1ActorLease_t leases[C1PER14_SLOTS];c1per14Observation_t rows[C1PER14_SLOTS];
 uint32_t origin[3];unsigned i,count=0,indices[C1PER14_SLOTS];int now=level.time;
 if(!observer||!ActorLeaseValid(observer)||observer->kind!=COD1_ACTOR_LEASE_ACTOR||
    now<0||level.spawning||level.restarted||!cod1EntityReady||!ActorMapAvailable())return 0;
 a=cod1Actors+observer->actorIndex;
 if(!a->alive||a->initialized||!a->dataInitialized||!a->nativeDataInitialized||
    a->positionPostinit||a->dynamicTargetApplied||!a->spatial.linked||a->spatial.busy||
    !ActorPerceptionPoolRead(cells)||!ActorObservationCurrentPose(&observer->entity,origin))return 0;
 for(i=0;i<C1PER14_SLOTS;i++)if(cells[i].activation>=0){
  cod1ActorLease_t q;c1per14Observation_t in;Cod1ObservationTarget*binding;
  if(!ActorPerceptionMemberLease(cod1Sentients+i,&q))return 0;
  binding=a->observationTargets+i;
  if(binding->serial&&(binding->serial!=q.serial||!ActorRefEqual(&binding->owner,&q.entity)))return 0;
  memset(&in,0,sizeof(in));in.time=(uint32_t)now;memcpy(in.observerOrigin,origin,12);
  if(!ActorObservationCurrentPose(&q.entity,in.targetOrigin))return 0;
  in.sentient54=cod1Sentients[i].observation54;in.sentient58=cod1Sentients[i].observation58;
  indices[count]=i;leases[count]=q;rows[count]=in;++count;
 }
 /* No external calls or remaining refusals: all active physical slots,
  * ascending, including the new observer itself. No health/team filters. */
 for(i=0;i<count;i++){
  unsigned index=indices[i];C1PER14_Observe(a->observations.row+index,rows+i);
  a->observationTargets[index].serial=leases[i].serial;
  a->observationTargets[index].owner=leases[i].entity;
 }
 return 1; /* Port storage commit, no native AI/Think success is fabricated. */
}

/* The allocation serial advances for Actors and players alike. A retained
 * row can be read by physical index after release, including after reuse,
 * only while its observer, map, cleared binding and actual bytes agree. */
static uint64_t ActorHistoryRead(const cod1ActorRecord_t*a,unsigned j){
 const Cod1ObservationTarget*b;
 const Cod1ObservationHistory*h;
 const cod1SentientRecord_t*s;
 const c1per14Row_t*r;
 if(a->sentientIndex>=COD1_SENTIENT_CAPACITY||j>=C1PER14_SLOTS)return 0;
 s=cod1Sentients+a->sentientIndex;
 if(s->actorIndex>=COD1_ACTOR_CAPACITY||s->activation<0||!s->serial||
    s->serial!=a->serial||!ActorRefEqual(&s->owner,&a->owner))return 0;
 h=&cod1History[s->actorIndex][j];
 b=a->observationTargets+j;r=a->observations.row+j;
 if(!h->releasedSerial||h->observerSerial!=a->serial||h->epoch!=a->owner.epoch||
    b->serial||b->owner.epoch||b->owner.generation||b->owner.slot||r->word[0]||
    memcmp(h->tail,r->word+1,sizeof(h->tail)))return 0;
 return h->releasedSerial;
}
static int ActorObservationReused(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 uint64_t serial=ActorHistoryRead(a,t->sentientIndex);
 return serial&&serial<t->serial&&t->entity.epoch==a->owner.epoch&&ActorLeaseValid(t);
}

/* 6AF28..6AFC5: actual Actor pool32, after original postinit, not the
 * Sentient First/Next pool used by the earlier initial observations.
 * Only the private dynamic returned-INIT owner selects this body. */
static int ActorObservationInheritPeers(const cod1ActorLease_t*observer){
 cod1ActorRecord_t*a;c1per14Memory_t staged;Cod1ObservationTarget bindings[C1PER14_SLOTS];
 uint32_t mask;unsigned i,j;
 uint64_t retired[C1PER14_SLOTS]={0};
 if(!observer||!ActorLeaseValid(observer)||observer->kind!=COD1_ACTOR_LEASE_ACTOR||
    !ActorMapAvailable()||!cod1EntityReady||level.spawning||level.restarted||level.time<0)return 0;
 a=cod1Actors+observer->actorIndex;
 mask=UINT32_C(1)<<(cod1Sentients[observer->sentientIndex].defaults.team&31u);
 staged=a->observations;memcpy(bindings,a->observationTargets,sizeof(bindings));
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(cod1Actors[i].activation>=0){
  const cod1ActorRecord_t*peer=cod1Actors+i;cod1ActorLease_t identity;
  if(peer->sentientIndex>=COD1_SENTIENT_CAPACITY||
     !ActorPerceptionMemberLease(cod1Sentients+peer->sentientIndex,&identity)||
     identity.kind!=COD1_ACTOR_LEASE_ACTOR||identity.actorIndex!=i||
     identity.serial!=peer->serial||!ActorRefEqual(&identity.entity,&peer->owner))return 0;
  if(i==observer->actorIndex)continue;
  if(!(mask&(UINT32_C(1)<<(cod1Sentients[identity.sentientIndex].defaults.team&31u))))continue;
  for(j=0;j<C1PER14_SLOTS;j++){
   int32_t before,after;const Cod1ObservationTarget*binding=peer->observationTargets+j;
   memcpy(&before,staged.row[j].word+0x18/4,4);memcpy(&after,peer->observations.row[j].word+0x18/4,4);
   if(before<after){cod1ActorLease_t target;
    if(binding->serial){
     if(!ActorPerceptionMemberLease(cod1Sentients+j,&target)||
        target.serial!=binding->serial||!ActorRefEqual(&target.entity,&binding->owner))return 0;
     retired[j]=0;
    }else{
     retired[j]=ActorHistoryRead(peer,j);
     if(!retired[j]||after>level.time||staged.row[j].word[0]||bindings[j].serial||
        bindings[j].owner.epoch||bindings[j].owner.slot||bindings[j].owner.generation)return 0;
     if(cod1Sentients[j].activation>=0&&
        (!ActorPerceptionMemberLease(cod1Sentients+j,&target)||target.serial<=retired[j]))return 0;
    }
    C1PER14_InheritRow(staged.row+j,peer->observations.row+j);bindings[j]=*binding;
   }
  }
 }
 /* No external calls/failures after staging the entire ordered cohort. */
 a->observations=staged;memcpy(a->observationTargets,bindings,sizeof(bindings));
 /* InheritRow resets +14/+1c and leaves +00..+10 local. Seal the
  * destination bytes, not a byte copy of the peer's larger row. */
 for(j=0;j<C1PER14_SLOTS;j++)if(retired[j])
  ActorHistoryRecord(observer->actorIndex,j,retired[j]);
 return 1;
}

/* Original6AA70/6BA60 supported branches. The live state-9 caller
 * passes its own private owner separately from the INIT paths.
 * Completion here means these native paths returned;
 * it does not authorize Think, spawned, count or a full combat AI result. */
extern vmCvar_t g_cod1AIDebugThreat;
static int ActorPerceptionTailTeam(const cod1ActorLease_t*l,unsigned*team){
 if(!l||!team||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    !ActorMapAvailable()||!cod1EntityReady||level.spawning||level.restarted||level.time<0)return 0;
 *team=cod1Sentients[l->sentientIndex].defaults.team;return *team<=4;
}
/* GAME 6AA70. A work item is an index into this invocation's pinned
 * Sentient identities, not an entity number, object pointer or live grant. */
typedef struct {uint32_t index,priority;} C1VisibilityPair;
typedef struct {
 cod1ActorLease_t observer,owners[C1PER14_SLOTS];
 C1VisibilityPair list[C1PER14_SLOTS];
 unsigned count,cursor,team;
 uint32_t queries,mask;
 int now,frame;
} C1VisibilityPlan;
static int ActorVisibilityRank(const float base[3],const float target[3],
 uint32_t now,uint32_t last,uint32_t*out){
 /* AB00 stores only X as binary32. The distance at AB4F remains live
  * at x87 PC53. Its rounded copy seeds the reciprocal square root. */
 float x=(float)((double)target[0]-base[0]);
 double y=(double)target[1]-base[1],z=(double)target[2]-base[2];
 double square=(z*z+y*y)+(double)x*x;
 uint32_t raw,elapsed=now-last-100u;
 float packed=(float)square,seed,value;
 double correction;
 memcpy(&raw,&packed,4);
 if(raw>=UINT32_C(0x7f800000))return 0;
 raw=UINT32_C(0x5f3759df)-(raw>>1);
 memcpy(&seed,&raw,4);
 if(elapsed>INT32_MAX)elapsed=0;
 correction=1.5-((square*0.5)*seed)*seed;
 value=(float)((correction*seed)*elapsed);
 memcpy(&raw,&value,4);
 if(raw>=UINT32_C(0x7f800000))return 0;
 *out=raw;return 1;
}
/* 6AA60 subtracts the two bit patterns in descending order. They are
 * nonnegative and finite. Preserve 74920's tie permutation, including its
 * <=8 shortsort. Same partition as the qualified C1NRSort with equal keys. */
static int ActorVisibilityCompare(const C1VisibilityPair*p,int a,int b){
 return (int32_t)p[b].priority-(int32_t)p[a].priority;
}
static void ActorVisibilitySwap(C1VisibilityPair*p,int a,int b){C1VisibilityPair v=p[a];p[a]=p[b];p[b]=v;}
static void ActorVisibilitySort(C1VisibilityPair*p,unsigned count){
 int lo=0,hi,mid,l,r,max,i,n=0,los[32],his[32];if(count<2)return;hi=(int)count-1;
 for(;;){
  if(hi-lo+1<=8){
   while(hi>lo){max=lo;for(i=lo+1;i<=hi;i++)if(ActorVisibilityCompare(p,i,max)>0)max=i;ActorVisibilitySwap(p,max,hi);hi--;}
  }else{
   mid=lo+(hi-lo+1)/2;
   if(ActorVisibilityCompare(p,lo,mid)>0)ActorVisibilitySwap(p,lo,mid);
   if(ActorVisibilityCompare(p,lo,hi)>0)ActorVisibilitySwap(p,lo,hi);
   if(ActorVisibilityCompare(p,mid,hi)>0)ActorVisibilitySwap(p,mid,hi);
   l=lo;r=hi;
   for(;;){
    if(mid>l){do{l++;}while(l<mid&&ActorVisibilityCompare(p,l,mid)<=0);}
    if(mid<=l){do{l++;}while(l<=hi&&ActorVisibilityCompare(p,l,mid)<=0);}
    do{r--;}while(r>mid&&ActorVisibilityCompare(p,r,mid)>0);
    if(l>r)break;
    ActorVisibilitySwap(p,l,r);if(mid==r)mid=l;
   }
   r++;
   if(mid<r){do{r--;}while(r>mid&&ActorVisibilityCompare(p,r,mid)==0);}
   if(mid>=r){do{r--;}while(r>lo&&ActorVisibilityCompare(p,r,mid)==0);}
   if(r-lo>=hi-l){if(lo<r){los[n]=lo;his[n++]=r;}if(l<hi){lo=l;continue;}}
   else{if(l<hi){los[n]=l;his[n++]=hi;}if(lo<r){hi=r;continue;}}
  }
  if(!n)break;--n;lo=los[n];hi=his[n];
 }
}

static int ActorVisibilityBinding(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 const Cod1ObservationTarget*b=a->observationTargets+t->sentientIndex;
 const c1per14Row_t*r=a->observations.row+t->sentientIndex;
 if(b->serial)return b->serial==t->serial&&ActorRefEqual(&b->owner,&t->entity);
 /* Physical history is eligible for ranking and a fresh trace. An old
  * visibility fraction remains ineligible for a live CanSee cache hit. */
 if(b->owner.epoch||b->owner.generation||b->owner.slot)return 0;
 {unsigned j;for(j=0;j<C1PER14_WORDS;j++)if(r->word[j])return ActorObservationReused(a,t);}
 return 1;
}
static int ActorVisibilityCollect(const cod1ActorLease_t*l,C1VisibilityPlan*p){
 static const unsigned opponent[5]={0,2,1,0,0};
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 const cod1ActorRecord_t*a;
 const float*base;
 unsigned from=0;
 int i;
 if(!p||!ActorPerceptionTailTeam(l,&p->team))return 0;
 p->count=p->cursor=p->mask=0;p->observer=*l;p->now=level.time;p->frame=level.framenum;
 if(!opponent[p->team])return 1; /* Before pool access and the +F0 snapshot. */
 p->mask=UINT32_C(1)<<opponent[p->team];
 if(!ActorPerceptionPoolRead(cells))return 0;
 a=cod1Actors+l->actorIndex;base=g_entities[l->entity.slot].r.currentOrigin;
 while((i=C1PER14_Scan(cells,from,p->mask))>=0){
  C1VisibilityPair*item=p->list+p->count;
  cod1ActorLease_t*t=p->owners+i;
  if(!ActorPerceptionMemberLease(cod1Sentients+i,t)||!ActorVisibilityBinding(a,t)||
     !ActorVisibilityRank(base,g_entities[t->entity.slot].r.currentOrigin,
       (uint32_t)p->now,a->observations.row[i].word[2],&item->priority))return 0;
  item->index=(unsigned)i;++p->count;from=(unsigned)i+1;
 }
 if(i!=C1PER14_NONE)return 0;
 ActorVisibilitySort(p->list,p->count);
 p->queries=a->nativeVisibilityQueriesF0;
 return 1;
}
/* Consume live +08 in the sorted order. A zero stamp is always eligible,
 * including time zero. After a query the original stops on any +F0 change. */
static int ActorVisibilityNext(C1VisibilityPlan*p,cod1ActorLease_t*out){
 const cod1ActorRecord_t*a;
 unsigned team;
 if(!p||!out||p->count>C1PER14_SLOTS||p->cursor>p->count||
    !ActorPerceptionTailTeam(&p->observer,&team)||p->team!=team||
    p->now!=level.time||p->frame!=level.framenum)return C1PER14_INVALID;
 if(!p->mask)return C1PER14_NONE;
 a=cod1Actors+p->observer.actorIndex;
 if(p->queries!=a->nativeVisibilityQueriesF0)return C1PER14_NONE;
 while(p->cursor<p->count){
  unsigned i=p->list[p->cursor++].index;
  cod1ActorLease_t current;
  int32_t checked;
  if(i>=C1PER14_SLOTS||!ActorPerceptionMemberLease(cod1Sentients+i,&current)||
     memcmp(&current,p->owners+i,sizeof(current))||!ActorVisibilityBinding(a,&current)||
     !(p->mask&(UINT32_C(1)<<(cod1Sentients[i].defaults.team&31u))))return C1PER14_INVALID;
  memcpy(&checked,a->observations.row[i].word+2,4);
  if(checked&&checked>=p->now)continue;
  *out=current;return (int)i;
 }
 return C1PER14_NONE;
}
typedef struct C1MapPerception C1MapPerception;
static int ActorSpawnSight(const C1VisibilityPlan*,const cod1ActorLease_t*,char*,size_t,const C1MapPerception*);
static int ActorVisibilityProcess(const cod1ActorLease_t*l,char*error,size_t cap,const C1MapPerception*update){
 C1VisibilityPlan plan;
 cod1ActorLease_t target;
 if(ActorVisibilityCollect(l,&plan)){
  int index;
  while((index=ActorVisibilityNext(&plan,&target))>=0)
   if(!ActorSpawnSight(&plan,&target,error,cap,update))return 0;
  if(index==C1PER14_NONE)return 1;
 }
 EntityError(error,cap,"spawn native6AA70 requires a current pool, observation owners and finite priorities");
 return 0;
}
static int ActorSpawnNative6AA70(const cod1ActorLease_t*l,char*error,size_t cap){
 return ActorVisibilityProcess(l,error,cap,NULL);
}
/* GAME 6B6B0, fresh observer. The signed DWORD arithmetic wraps before
 * comparison. Never depend on a C signed overflow or an unsigned promotion. */
#include "../bg_cod1_weapondef.h"
extern vmCvar_t g_cod1PlayerNearAccuracy,g_cod1PlayerNearRange,
                 g_cod1PlayerFarAccuracy,g_cod1PlayerFarRange;
/* 6B650 stores the parabola as float, then adds 2^-30 before nearest
 * integer conversion. Exact half-integers round upward. */
static int ActorThreatDistance(float distance){
 double d;
 float v;
 if(distance>=2000.0f)return 0;
 d=2000.0-distance;v=(float)((d*d)*0.0012499999720603228);
 return (int)((double)v+0.5+0.000000000931322574615478515625);
}
/* 56F80 resolves the Actor's +EE text through the live registry. 55BD0
 * reads the two type-6 metadata fields. The player branch instead uses
 * the four per-frame vmCvar floats registered by GAME. No I/O here. */
static int ActorThreatCurve(const cod1ActorLease_t*l,float distance,double*out){
 float nearValue,farValue;
 double fraction;
 if(l->kind==COD1_ACTOR_LEASE_PLAYER){
  float low=g_cod1PlayerNearAccuracy.value,high=g_cod1PlayerFarAccuracy.value;
  nearValue=g_cod1PlayerNearRange.value;farValue=g_cod1PlayerFarRange.value;
  if(!isfinite(low)||!isfinite(high)||!isfinite(nearValue)||!isfinite(farValue))return 0;
  if(distance<nearValue)*out=(double)low*5.0;
  else if(distance>farValue)*out=(double)high*5.0;
  else{
   if(nearValue==farValue)return 0;
   fraction=((double)distance-nearValue)/((double)farValue-nearValue);
   *out=(fraction*((double)high-low)+low)*5.0;
  }
 }else{
  const cod1ActorScriptStrings_t*s=&cod1Actors[l->actorIndex].scriptStrings;
  const cwDef_t*def;
  const float scale=cod1Sentients[l->sentientIndex].defaults.scariness;
  int index;
  if(!s->weaponPresent||!memchr(s->weapon,0,sizeof(s->weapon))||!s->weapon[0]||
     !CW_RegistryRevision()||!isfinite(scale))return 0;
  /* Scripted disarm (including the Powcamp guard) is a real state.
   * There is no ranged contribution and no weapons/sp/none file. */
  if(!strcmp(s->weapon,"none")){*out=0;return 1;}
  if((index=CW_Find(s->weapon))<0||index>255||
     !(def=CW_Get(index))||!CW_String(def,"aiEffectiveRange")[0]||
     !CW_String(def,"aiMissRange")[0])return 0;
  nearValue=(float)CW_Number(def,"aiEffectiveRange");farValue=(float)CW_Number(def,"aiMissRange");
  if(!isfinite(nearValue)||!isfinite(farValue))return 0;
  if(distance<nearValue)*out=scale;
  else if(distance>farValue)*out=copysign(0.0,(double)scale);
  else{
   if(nearValue==farValue)return 0;
   fraction=((double)distance-nearValue)/((double)farValue-nearValue);
   *out=(1.0-fraction)*scale;
  }
 }
 return isfinite(*out);
}
typedef struct {int32_t value;float difference;int compared,needNodes;} C1ThreatScore;
typedef struct {int known,visible;} C1ThreatNodes;
/* 6B6B0. The current target has two different distance tests. The
 * remembered target position is compared with its live position here.
 * Each delta crosses a float store before use. The earlier team-2 delay
 * test uses the observer's retained position without those stores. */
static int ActorThreatDisplacement(const uint32_t*prior,const float*live,int packed,double*out){
 double d[3];
 unsigned i;
 for(i=0;i<3;i++){
  d[i]=(double)ActorFloatFromBits(prior[i])-live[i];
  if(packed)d[i]=(float)d[i];
 }
 *out=(d[2]*d[2]+d[1]*d[1])+d[0]*d[0];
 return isfinite(*out);
}
static int ActorThreatScore(const cod1ActorLease_t*l,const cod1ActorLease_t*t,
 const c1per14Row_t*row,const C1ThreatNodes*nodes,C1ThreatScore*out){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+t->sentientIndex;
 const float*base=g_entities[l->entity.slot].r.currentOrigin;
 const uint32_t*w=row->word;
 C1ThreatScore score={INT32_MIN,0,0,0};
 uint32_t now=(uint32_t)level.time,value=s->defaults.threatbias;
 const cod1SentientRecord_t*fromOwner=cod1Sentients+l->sentientIndex;
 unsigned team=fromOwner->defaults.team;
 int current=ActorRefEqual(&fromOwner->enemy,&t->entity);
 int visible=(w[0]&255u)!=0,direct=visible,extended=0;
 float delta[3],distance;
 double adjustment;
 unsigned i;
 if(a->nativeData.actor.pacifist&&(!w[5]||ActorThreatSigned(now-w[5])>=a->defaults.allocation.pacifistwait)){
  *out=score;return 1;
 }
 for(i=0;i<3;i++)delta[i]=(float)((double)ActorFloatFromBits(w[8+i])-base[i]);
 distance=(float)sqrt(((double)delta[2]*delta[2]+(double)delta[1]*delta[1])+(double)delta[0]*delta[0]);
 if(!isfinite(distance))return 0;
 if(!direct){
  int32_t age=ActorThreatSigned(now-w[6]);
  if(current&&team==2){
   double displacement;
   if(!ActorThreatDisplacement(w+8,g_entities[t->entity.slot].r.currentOrigin,1,&displacement))return 0;
   /* Node visibility gives the direct memory bonus even for old
    * information. It never sets the separate physical sight byte. */
   if(displacement<4096.0){
    if(!nodes->known){score.needNodes=1;*out=score;return 1;}
    direct=nodes->visible;
   }
   extended=!direct&&age<10000;
  }else direct=age<5000;
 }
 if(direct||extended){
  double from,to;
  if(!ActorThreatCurve(l,distance,&from)||!ActorThreatCurve(t,distance,&to))return 0;
  score.difference=(float)((double)(float)from-to);
  if(!isfinite(score.difference))return 0;
  score.compared=1;
  value+=visible?1000u:direct?700u:400u;
 }
 adjustment=(double)score.difference*(-100.0);
 if(adjustment<=-2147483648.0||adjustment>=2147483648.0)return 0;
 value+=(uint32_t)(adjustment<-500.0?-500:adjustment>1000.0?1000:(int)adjustment);
 value+=(uint32_t)ActorThreatDistance(distance);
 if(team!=2){
  uint32_t others=s->nativeAttackers3c;
  if(others>COD1_SENTIENT_CAPACITY||(current&&!others))return 0;
  if(current)--others;
  value-=others>4?400u:others*100u;
 }
 if(current)value+=team==2&&direct?1000u:team==2&&extended?500u:100u;
 score.value=ActorThreatSigned(value);
 *out=score;return 1;
}

typedef struct {
 cod1ActorLease_t target;
 int32_t score;
 int delayed,needNodes;
 C1ThreatNodes nodes;
} C1ThreatBest;
/* Preserve the first rejection for the caller. Never retain a pointer
 * into either live pool across an endpoint trace or a second scan. */
typedef struct {const char*reason;unsigned slot,generation;} C1ThreatIssue;
static int ActorThreatReject(C1ThreatIssue*d,const cod1ActorLease_t*t,const char*reason){
 if(!d->reason){
  d->reason=reason;
  if(t){d->slot=t->entity.slot;d->generation=t->entity.generation;}
 }
 return 0;
}
static int ActorThreatReport(const C1ThreatIssue*d,const cod1ActorLease_t*l,char*error,size_t cap,const char*where){
 if(error&&cap&&!error[0]){
  const char*why=d->reason?d->reason:"selection owner";
  if(d->generation)snprintf(error,cap,"%s 6BA60 actor %u/%u target %u/%u: %s",where,
   l->entity.slot,l->entity.generation,d->slot,d->generation,why);
  else snprintf(error,cap,"%s 6BA60 actor %u/%u: %s",where,l->entity.slot,l->entity.generation,why);
 }
 return 0;
}
static int ActorThreatDelay(const cod1ActorLease_t*l,const cod1ActorLease_t*t,
 const c1per14Row_t*row,int*out){
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 if(s->defaults.team==2&&ActorRefEqual(&s->enemy,&t->entity)){
  double displacement;
  if(!ActorThreatDisplacement(row->word+13,g_entities[l->entity.slot].r.currentOrigin,0,&displacement))return 0;
  if(displacement<4096.0){*out=0;return 1;}
 }
 *out=ActorThreatSigned(row->word[7])>level.time;return 1;
}
/* 6AFCD supplies 1, permitting a deferred candidate until a preferred
 * non-deferred candidate is accepted. Keep physical order on equal scores. */
static int ActorThreatAdvance(const cod1ActorLease_t*l,const cod1ActorLease_t*t,C1ThreatBest*best,C1ThreatIssue*d){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const c1per14Row_t*row=a->observations.row+t->sentientIndex;
 const cod1SentientRecord_t*s=cod1Sentients+t->sentientIndex;
 C1ThreatScore score;
 int delay,favorite;
 if(!ActorVisibilityBinding(a,t))return ActorThreatReject(d,t,"observation binding");
 if(ActorThreatSigned(row->word[6])<=0)return 1;
 if(t->kind==COD1_ACTOR_LEASE_PLAYER){
  if(g_entities[t->entity.slot].flags&FL_NOTARGET)return 1;
 }else{
  const cod1ActorRecord_t*other=cod1Actors+t->actorIndex;
  if(!other->nativeDataInitialized)return ActorThreatReject(d,t,"target body");
  if(other->nativeData.entity.nativeEntityFlags&UINT32_C(2))return 1;
 }
 if(s->ignoreMe30)return 1;
 if(!ActorThreatDelay(l,t,row,&delay))return ActorThreatReject(d,t,"reaction distance");
 if(delay&&!best->delayed)return 1;
 if(!ActorThreatScore(l,t,row,&best->nodes,&score))return ActorThreatReject(d,t,"distance, weapon curve or attacker count");
 if(score.needNodes){best->needNodes=1;return 1;}
 if(score.value==INT32_MIN)return 1;
 favorite=ActorRefEqual(&a->favoriteEnemy10f8,&t->entity);
 if(score.value>best->score||(best->delayed&&!delay)||favorite){
  best->score=favorite?INT32_MAX-1:score.value;
  best->target=*t;best->delayed=delay;
 }
 return 1;
}
static int ActorThreatTimerReady(const cod1ActorScriptedController_t*m){
 return m->timer34>=ActorThreatSigned((uint32_t)level.time+500u)||
   (m->revision&&m->revision<UINT64_MAX-1);
}
static int ActorThreatScan(const cod1ActorLease_t*l,unsigned opponent,C1ThreatBest*best,C1ThreatIssue*d){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const uint32_t mask=UINT32_C(1)<<opponent;
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 cod1ActorLease_t member;
 unsigned from=0;
 int i;
 if(!ActorPerceptionPoolRead(cells))return ActorThreatReject(d,NULL,"Sentient pool");
 if(a->favoriteEnemy10f8.epoch||a->favoriteEnemy10f8.slot||a->favoriteEnemy10f8.generation){
  if(!SentientLeaseForEntity(&a->favoriteEnemy10f8,&member)||!ActorLeaseValid(&member))
   return ActorThreatReject(d,NULL,"favorite enemy lease");
 }
 best->score=INT32_MIN+1;best->delayed=1;
 while((i=C1PER14_Scan(cells,from,mask))>=0){
  if(!ActorPerceptionMemberLease(cod1Sentients+i,&member))return ActorThreatReject(d,NULL,"candidate lease");
  if(!ActorThreatAdvance(l,&member,best,d))return 0;
  if(best->needNodes)return 1;
  from=(unsigned)i+1;
 }
 return i==C1PER14_NONE||ActorThreatReject(d,NULL,"Sentient scan");
}
/* Only a fresh observer is admitted. No expired deadline, replacement or
 * known-enemy branch is silently handled as a new target. All reads and
 * the final stores below are callback-free in the synchronous GAME owner. */
static int ActorThreatFresh(const cod1ActorLease_t*l,unsigned team,unsigned opponent,C1ThreatIssue*d){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex,*target;
 C1ThreatBest best={0};
 if(!a->nativeDataInitialized||!s->enemyKnown||s->enemy.epoch||s->enemy.slot||s->enemy.generation||
    (s->nativeEnemyDeadline38&&level.time>=s->nativeEnemyDeadline38))
  return ActorThreatReject(d,NULL,"fresh observer or deadline");
 if(a->combat.active&&(!a->alive||!a->combat.receipt||a->combat.receipt!=a->goalGraphReceipt||
    !ActorRefEqual(&a->combat.enemy,&s->enemy)))
  return ActorThreatReject(d,NULL,"fresh combat enemy binding");
 if(!ActorThreatScan(l,opponent,&best,d))return 0;
 if(best.needNodes)return ActorThreatReject(d,NULL,"fresh observer requested prior enemy nodes");
 if(!best.target.serial)return 1;
 target=cod1Sentients+best.target.sentientIndex;
 if(target->nativeAttackers3c>=COD1_SENTIENT_CAPACITY||
    (team==2&&!ActorThreatTimer(&a->scriptedController)))
  return ActorThreatReject(d,&best.target,"first attacker count or reaction timer");
 a->nativeThreatCount7c8=0;
 ++target->nativeAttackers3c;
 s->nativeEnemyDeadline38=ActorThreatSigned((uint32_t)level.time+1000u);
 s->enemy=best.target.entity;
 if(a->combat.active)a->combat.enemy=s->enemy;
 return 1;
}
enum {C1THREAT_NODE=1,C1THREAT_INIT=2};
#include "g_cod1_actor_threat_update.inc"
static int ActorThreatMapOwner(const cod1ActorLease_t*);
static int ActorMapThreatSelect(const C1MapPerception*,const cod1ActorLease_t*,unsigned,unsigned,C1ThreatIssue*);
static int ActorThreatProcess(const cod1ActorLease_t*l,char*error,size_t cap,const C1MapPerception*update){
 static const unsigned opponent[5]={0,2,1,0,0};unsigned team;cod1ActorLease_t target;
 const cod1SentientRecord_t*s;int index,scope;
 C1ThreatIssue issue={0};
 if(!ActorPerceptionTailTeam(l,&team))return 0;
 if(!opponent[team])return 1; /* Original direct exit precedes debug/enemy/timer. */
 /* Native WORD entity number is represented by the actual allocation slot.
  * This is the real GAME cached vmCvar, not a fabricated debug sentinel or
  * an immediate query that could differ from the per-frame native snapshot.
  * Matching debug-log branch remains explicit HOLD (including developer0). */
 if(g_cod1AIDebugThreat.integer==(int)l->entity.slot){
  EntityError(error,cap,"spawn native6BA60 selected debug log remains unsupported");return 0;}
 if(update){
  if(ActorMapThreatSelect(update,l,team,opponent[team],&issue))return 1;
  return ActorThreatReport(&issue,l,error,cap,"UPDATE");
 }
 scope=ActorThreatMapOwner(l);
 if(scope==C1THREAT_INIT){
  const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
  s=cod1Sentients+l->sentientIndex;
  if(s->enemy.epoch){
   /* 73941 may have selected an enemy before INIT. Rank again after
    * peer inheritance, retaining or transferring the original attack
    * count. Only the same issued node can own this prior selection. */
   if(a->targetAttempted&&a->dynamicTargetApplied&&!a->placedTargetApplied&&
      s->nativeEnemyDeadline38==ActorThreatSigned((uint32_t)level.time+1000u)&&
      ActorThreatUpdate(l,team,opponent[team],NULL,&issue))return 1;
   if(issue.reason)return ActorThreatReport(&issue,l,error,cap,"INIT");
   EntityError(error,cap,"spawn native6BA60 could not reselect the issued node enemy after INIT");return 0;
  }
 }
 if(scope==C1THREAT_NODE||scope==C1THREAT_INIT){
  if(ActorThreatFresh(l,team,opponent[team],&issue))return 1;
  return ActorThreatReport(&issue,l,error,cap,scope==C1THREAT_NODE?"node":"INIT");
 }
 index=ActorPerceptionFirstBody(UINT32_C(1)<<opponent[team],&target);
 if(index!=C1PER14_NONE){EntityError(error,cap,index==C1PER14_INVALID?
  "spawn native6BA60 requires its complete current Sentient pool":
  "spawn native6BA60 hostile ranking requires the current returned INIT map owner");return 0;}
 s=cod1Sentients+l->sentientIndex;
 if(!s->enemyKnown||s->enemy.epoch||s->enemy.slot||s->enemy.generation){
  EntityError(error,cap,"spawn native6BA60 existing enemy transition remains unsupported");return 0;}
 if(s->nativeEnemyDeadline38&&level.time>=s->nativeEnemyDeadline38){
  EntityError(error,cap,"spawn native6BA60 expired enemy deadline event4 remains unsupported");return 0;}
 /* Candidate=NULL equals canonical enemyNULL; native7C8 is unchanged.
  * Zero/future deadline has no event4 or deadline clear; native returns. */
 return 1;
}
static int ActorSpawnNative6BA60(const cod1ActorLease_t*l,char*error,size_t cap){
 return ActorThreatProcess(l,error,cap,NULL);
}
