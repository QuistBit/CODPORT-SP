"""Exercise immutable registry comparisons in adjacent BSP navigation rows.

The MSVC x86 control builds 48 synthetic definitions and 12 item slots.
With --main or --manifest the fixture uses the pickup inventory subset
and repeats one installed BSP weapon across the same test layout. Add
--table for the complete 48-definition SP table via CW_LoadOriginalTable.
Use --full to inject failures at each of the 12 positions.
Use --private-span to test the integrated GAME capture-to-replay ownership.
"""
from pathlib import Path
import tempfile, struct, subprocess, argparse
import run_campaign_health_model_test as health
import run_campaign_weapon_pickup_test as pickup

HEADER=r"""
#include "../qcommon/cod1_model_read.h"
#include "g_cod1_navigation_world.h"
static int scans,compared,adjacent,sideReads,probeReads,bodyReads,scriptReads,failures;
static int healthScans;
static int spanFull,spanOwned,spanVisits,spanFault;
static unsigned spanActor;
static int childBuilds,childReads;
static void changeSpan(void);
static int selectedProbe(void);
static void changeSavedHealth(void);
static void selectDuringRead(void);
static int lateActor;
static GscEntityRef lateOwner;
static int agreement,fallbackMutation,gapMutation,forgedModel,selectedSlot,selectedReads;
static struct {unsigned char*base;}cod1TurretWatches[2];
static int cod1EntityLinkBusy;
static struct {int active;}cod1LiveItemGuard;
static int projectionReads,intakeReads,passiveReads;
static uint64_t testIntake;
static uint64_t activeReceipt;
static struct {unsigned bodyByEntity[MAX_GENTITIES];} cod1MapTrees;
static struct {int born;} scriptModelThreads[MAX_GENTITIES];
static int cod1PathWorldPhase;
int G_Cod1ModelReadsActive(void){return agreement;}
#define G_Cod1EntityStorageProtected(...) 0
#define Cod1PathWorldOverlap(...) 0
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
"""

DRIVER=r"""
#define GAP (SLOT+6)
static int slots[]={SLOT,SLOT+2,SLOT+4,SLOT+5,SLOT+6,SLOT+7,SLOT+8,SLOT+9,SLOT+10,SLOT+12,SLOT+13,SLOT+14};
static void changeSavedHealth(void){
 cod1HealthMasks[slots[2]].snapshot.s.modelindex2^=1;
}
static void selectDuringRead(void){
 CHECK(cod1HealthMasks[slots[2]].phase==4);
 cod1HealthMasks[slots[2]].phase=5;
}
static void setupRows(void){
 int i;
 for(i=0;i<12;i++){
  weaponSlot=slots[i];setup();
  CHECK(cod1PathEntities[weaponSlot].present&&cod1HealthMasks[weaponSlot].phase==4);
 }
 player.inuse=0;weaponSlot=SLOT;activeReceipt=0;
}
static void reset(void){
 spanFull=spanOwned=spanVisits=0;
 projectionReads=intakeReads=passiveReads=0;
 healthScans=scans=compared=queries=adjacent=sideReads=probeReads=bodyReads=scriptReads=selectedReads=failures=0;
}
static void observed(int n,int loads,int reused){
 CHECK(queries==n&&scans==loads&&compared==loads*CW_Count()&&adjacent==reused);
 CHECK(healthScans==n*(agreement?1:2));
 CHECK(sideReads==n*2&&bodyReads==n&&probeReads==n&&scriptReads==n);
}
static uint64_t start(unsigned mask){
 uint64_t id=0;
 reset();
 CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&!failures);
 CHECK(!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.first.weapon&&!cod1NavigationWorld.first.armed);
 if(agreement)observed(24,7,17);
 else observed(24,48,0);
 activeReceipt=id;return id;
}
static int passed;
static void invalid(uint64_t id){
 CHECK(!G_Cod1NavigationWorldCurrent(id));
 CHECK(!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy&&!G_Cod1NavigationWorldCurrent(id));
 ++passed;
}
#define BAD(x,y) do{unsigned char backup[sizeof(x)];id=start(mask); \
 memcpy(backup,&(x),sizeof(x));(x)=(y);reset();invalid(id); \
 memcpy(&(x),backup,sizeof(x));}while(0)
static void cases(unsigned mask){
 uint64_t id;
 int i,n;
 for(agreement=0;agreement<=1;agreement++){
  id=start(mask);
  reset();CHECK(G_Cod1NavigationWorldCurrent(id));
  observed(12,agreement?4:24,agreement?8:0);
  printf("contract=%d slots=%d masks=%d scans=%d rows=%d adjacent=%d\n",agreement,queries,mask,scans,compared,adjacent);
  G_Cod1NavigationWorldEnd(id);
  if(agreement){
   /* No result is carried through a foreign owner or ambiguous role.
    * Both passes keep all twelve configstring and side-provider calls. */
   for(i=0;i<4;i++){
    if(i<2)cod1TurretWatches[i].base=(unsigned char*)&mask;
    else if(i==2)cod1EntityLinkBusy=1;
    else cod1LiveItemGuard.active=1;
    reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id);observed(24,8,16);
    CHECK(!cod1NavigationWorld.first.phase&&!spanOwned&&spanFull==24);G_Cod1NavigationWorldEnd(id);
    cod1TurretWatches[0].base=cod1TurretWatches[1].base=NULL;
    cod1EntityLinkBusy=cod1LiveItemGuard.active=0;
   }
   scriptModelThreads[GAP].born=1;
   reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id);observed(24,12,12);
   G_Cod1NavigationWorldEnd(id);scriptModelThreads[GAP].born=0;
   selectedSlot=GAP;cod1HealthMasks[GAP].phase=5;
   reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id);
   CHECK(scans==14&&compared==scans*CW_Count()&&queries==22&&selectedReads==2);
   G_Cod1NavigationWorldEnd(id);selectedSlot=0;cod1HealthMasks[GAP].phase=4;
   /* The first model reply of the second pass fails. A valid initial
    * definition scan cannot validate a different registered model. */
   forgedModel=13;id=912;reset();
   CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&queries==13);
   CHECK(!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy);
   CHECK(scans==4&&adjacent==9);forgedModel=0;
  }
  /* The selected item has two independent checks around its own callback. */
  id=start(mask);
  selectedSlot=GAP;cod1HealthMasks[GAP].phase=5;
  reset();CHECK(G_Cod1NavigationWorldCurrent(id)&&queries==11&&selectedReads==1);
  n=agreement?5:22;
  CHECK(scans==n+2&&compared==scans*CW_Count());
  G_Cod1NavigationWorldEnd(id);
  selectedSlot=0;cod1HealthMasks[GAP].phase=4;

  for(i=0;i<12;i++){
   unsigned x=slots[i];
   if(!FULL&&x!=GAP)continue;
   BAD(cod1WeaponMaskBindings[x].cwIndex,-1);
   BAD(cod1WeaponMaskBindings[x].nativeItemIndex,0);
   BAD(cod1WeaponMaskBindings[x].revision,0);
   BAD(cod1EntityGeneration[x],cod1EntityGeneration[x]+1);
   BAD(cod1PathEntities[x].entity.slot,0);
   BAD(cod1HealthMasks[x].phase,5);
   BAD(cod1HealthMasks[x].snapshot.s.modelindex2,31);
   BAD(g_entities[x].s.modelindex2,31);
   BAD(g_entities[x].inuse,0);
   BAD(g_entities[x].r.contents,0);
   BAD(g_entities[x].s.eType,ET_GENERAL);
   BAD(g_entities[x].cod1DroppedAmmo,1);
   BAD(g_entities[x].classname,"weapon_unregistered");
   BAD(forgedModel,i+1);
   CHECK(queries==i+1);
  }
  /* No scan may survive the call, the pass or the receipt. */
  BAD(cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1],1);CHECK(!queries&&compared==CW_Count());
  BAD(cwDefs[0].text[CW_TEXT_SIZE-1],1);CHECK(!queries&&compared==1);
  BAD(cod1WeaponMaskDefinitions[CW_Count()-3].owner,CW_Get(0));CHECK(!queries);
  BAD(level.time,level.time+1);
  BAD(level.num_entities,level.num_entities-1);
  /* Off-path providers in the fixture return "not mine" while present.
   * Their claims must nevertheless cut the interval before any call. */
  for(i=0;i<4;i++){
   id=start(mask);
   if(i==0)cod1ActorByEntity[GAP]=1;
   if(i==1)cod1SentientByEntity[GAP]=1;
   if(i==2)cod1MapTrees.bodyByEntity[GAP]=1;
   if(i==3)scriptModelThreads[GAP].born=1;
   reset();CHECK(G_Cod1NavigationWorldCurrent(id));
   observed(12,agreement?6:24,agreement?6:0);
   G_Cod1NavigationWorldEnd(id);
   cod1ActorByEntity[GAP]=cod1SentientByEntity[GAP]=0;
   cod1MapTrees.bodyByEntity[GAP]=scriptModelThreads[GAP].born=0;
  }
  id=start(mask);
  scriptModelThreads[GAP].born=1;gapMutation=1;reset();invalid(id);
  CHECK(queries==4&&scriptReads==5&&cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]==1);
  scriptModelThreads[GAP].born=gapMutation=cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]=0;
  if(!agreement){
   id=start(mask);fallbackMutation=1;reset();invalid(id);
   CHECK(queries==3&&scans==6&&cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]==1);
   fallbackMutation=cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]=0;
   id=start(mask);fallbackMutation=2;reset();invalid(id);
   CHECK(queries==3&&scans==6);
   id=start(mask);fallbackMutation=3;reset();invalid(id);
   CHECK(queries==3&&healthScans==6);
   changeSavedHealth();
   fallbackMutation=0;
   /* The ordinary import may re-enter GAME. A phase transition alone
    * must fail before the second snapshot or selected-owner lookup. */
   id=start(mask);fallbackMutation=4;reset();invalid(id);
   CHECK(queries==3&&healthScans==5&&!selectedReads&&cod1HealthMasks[slots[2]].phase==5);
   cod1HealthMasks[slots[2]].phase=4;fallbackMutation=0;
  }
  /* A failed Begin publishes no scan and must not overwrite the caller. */
  id=912;cod1WeaponMaskBindings[GAP].revision++;reset();
  CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&failures==1&&!cod1NavigationWorld.receipt);
  CHECK(!cod1NavigationWorld.first.phase&&!cod1NavigationWorld.first.weapon);
  --cod1WeaponMaskBindings[GAP].revision;
  id=start(mask);G_Cod1NavigationWorldEnd(id);
 }
}
/* Actual completed damage trigger. Its serializable projection must
 * still be checked in full, even if its second local read was redundant. */
static void damage(unsigned mask){
 gentity_t*e=g_entities+SLOT;
 C1PathEntityRecord*r=cod1PathEntities+SLOT;
 C1NWRow row;
 GscEntityRef q;
 uint64_t id;
 unsigned i;
 memset(g_entities,0,sizeof(g_entities));memset(cod1PathEntities,0,sizeof(cod1PathEntities));
 level.num_entities=SLOT+1;level.spawning=1;
 cod1EntityGeneration[SLOT]++;
 e->inuse=1;e->s.number=SLOT;e->classname="noclass";
 Cod1PathEntityMapBirth(e);e->classname="trigger_damage";Cod1PathEntityDispatch(e);
 e->s.eType=ET_INVISIBLE;e->s.modelindex=27;
 e->r.bmodel=1;e->r.contents=CONTENTS_TRIGGER;e->r.linked=1;e->r.svFlags=SVF_NOCLIENT;
 CHECK(G_Cod1EntityCapture(e,&q));
 G_Cod1PathTriggerProjectedBorn(e,&q,5);
 CHECK(r->birth==3&&r->kind==5&&r->present&&r->projected);level.spawning=0;
 reset();projectionReads=0;
 CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&G_Cod1NavigationWorldCurrent(id));
 CHECK(Cod1NavigationInspect(SLOT,mask,&row,NULL)&&row.kind==10&&row.nativeContents==0x405c0008u);
#ifdef C1NW_PRIVATE_SPAN
 CHECK(passiveReads==agreement&&projectionReads==4-agreement);
#else
 CHECK(!passiveReads&&projectionReads==4);
#endif
 CHECK(!sideReads&&!bodyReads&&!scriptReads);
 ++e->spawnflags;
 CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);
 --e->spawnflags;
 for(i=0;i<sizeof(r->shape);i++){
  unsigned char*p=(unsigned char*)&r->shape+i;
  *p^=1;CHECK(!Cod1NavigationInspect(SLOT,mask,&row,NULL));*p^=1;
 }
 for(i=0;i<4;i++){
  if(i==0)cod1ActorByEntity[SLOT]=1;
  if(i==1)cod1SentientByEntity[SLOT]=1;
  if(i==2)cod1MapTrees.bodyByEntity[SLOT]=1;
  if(i==3)scriptModelThreads[SLOT].born=1;
  reset();projectionReads=0;
  CHECK(Cod1NavigationInspect(SLOT,mask,&row,NULL)&&row.kind==10);
  CHECK(projectionReads==2&&sideReads==2&&bodyReads==1&&scriptReads==1);
  cod1ActorByEntity[SLOT]=cod1SentientByEntity[SLOT]=0;
  cod1MapTrees.bodyByEntity[SLOT]=scriptModelThreads[SLOT].born=0;
 }
 /* A competing test provider claims an Actor only after the script
  * probe. The same allocation must reach the second lookup and fail
  * before the registered trigger can return its projection. */
 CHECK(G_Cod1NavigationWorldBegin(mask,&id));
 reset();projectionReads=0;lateOwner=q;lateActor=1;scriptModelThreads[SLOT].born=1;
 invalid(id);
 CHECK(lateActor==3&&sideReads==2&&scriptReads==1&&bodyReads==1&&!projectionReads);
 CHECK(G_Cod1EntitySameAllocation(&q)&&!memcmp(&q,&r->entity,sizeof(q)));
 lateActor=0;cod1ActorByEntity[SLOT]=0;scriptModelThreads[SLOT].born=0;
 reset();projectionReads=0;
 CHECK(Cod1NavigationInspect(SLOT,mask,&row,NULL)&&projectionReads==1&&!sideReads);
 reset();r->entity.generation++;
 CHECK(!Cod1NavigationInspect(SLOT,mask,&row,NULL)&&sideReads==2&&bodyReads==1&&scriptReads==1);
 --r->entity.generation;
 reset();r->kind=81;
 CHECK(Cod1NavigationInspect(SLOT,mask,&row,NULL)&&sideReads==2&&bodyReads==1&&scriptReads==1);
 r->kind=5;r->nativeContents|=mask;
 CHECK(!Cod1NavigationInspect(SLOT,mask,&row,NULL));
 r->nativeContents=0x405c0008u;
 CHECK(Cod1NavigationInspect(SLOT,mask,&row,NULL));
 printf("projection bytes=%u mask=%u restored, sidecars=4\n",(unsigned)sizeof(r->shape),mask);
}
static unsigned char *liveSpan(void){
 return (unsigned char*)(g_entities+spanActor)+offsetof(gentity_t,s)+C1NW_HEAD;
}
static void changeSpan(void){liveSpan()[C1NW_SPAN-1]^=1;}
static int selectedProbe(void){
 ++selectedReads;
 if(spanFault==21&&selectedReads==1){
  CHECK(!cod1NavigationWorld.first.phase);++testIntake;
 }
 if(!spanFault||!spanActor)return 1;
 CHECK(!cod1NavigationWorld.first.phase);
 if(spanFault==1&&selectedReads==1)changeSpan();
 if(spanFault==20&&selectedReads==1)g_entities[spanActor].tagParent=g_entities+SLOT+11;
 if(selectedReads==2){
  uint64_t id=cod1NavigationWorld.receipt;
  CHECK(id&&cod1NavigationWorld.busy);
  if(spanFault==2)changeSpan();
  if(spanFault==3)CHECK(!G_Cod1NavigationWorldCurrent(id));
  if(spanFault==4)G_Cod1NavigationWorldEnd(id);
  if(spanFault==3||spanFault==4)CHECK(cod1NavigationWorld.cancelled);
 }
 return 1;
}
static void spanRefused(unsigned mask){
 uint64_t id=912;
 reset();
 CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&!failures);
 CHECK(!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy&&!cod1NavigationWorld.first.phase);
}
static void privateSpan(unsigned mask){
 uint64_t id;
 unsigned i,full;
 const unsigned offsets[]={0,15,C1NW_SPAN/2,C1NW_SPAN-1};
 int owned=0;
 gentity_t*e;
 spanActor=SLOT+1;e=g_entities+spanActor;
 CHECK(C1NW_HEAD==304&&C1NW_TAIL==0&&C1NW_SPAN==824&&sizeof(e->r)==104);
 CHECK(liveSpan()+C1NW_SPAN==(unsigned char*)&e->r.linked);
 memset(e,0,sizeof(*e));e->s.number=spanActor;e->classname="actor";
 e->inuse=qtrue;e->r.linked=qtrue;cod1EntityGeneration[spanActor]++;
 for(agreement=0;agreement<=1;agreement++){
#ifdef C1NW_PRIVATE_SPAN
  owned=agreement?13:0;
#endif
  for(full=0;full<=1;++full){
   memset(liveSpan(),0,C1NW_SPAN);
   if(full)liveSpan()[C1NW_SPAN-1]=1;
   reset();
   CHECK(G_Cod1NavigationWorldBegin(mask,&id));
   CHECK(queries==24&&spanVisits==2&&spanOwned==owned&&spanFull==26-owned);
   CHECK(cod1NavigationWorld.rows[spanActor].full==full&&!cod1NavigationWorld.first.phase);
   CHECK(G_Cod1NavigationWorldCurrent(id)&&G_Cod1NavigationWorldCurrent(id));
   CHECK(queries==48&&spanVisits==4&&spanOwned==owned&&spanFull==52-owned);
   G_Cod1NavigationWorldEnd(id);
   for(i=0;i<sizeof(offsets)/sizeof(offsets[0]);i++){
    unsigned char*live=liveSpan()+offsets[i];
    CHECK(G_Cod1NavigationWorldBegin(mask,&id));
    *live^=1;reset();
    CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt&&!spanOwned);
    *live^=1;
    if(full){
     CHECK(G_Cod1NavigationWorldBegin(mask,&id));
     cod1NavigationWorld.span[spanActor][offsets[i]]^=1;
     CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);
    }
   }
  }
  /* Independently falsify the lease, allocation, state or shape. */
  for(spanFault=9;spanFault<=14;spanFault++){
   spanRefused(mask);CHECK(spanVisits==2);
   if(spanFault==10)--cod1EntityGeneration[spanActor];
   if(spanFault==11)e->s.modelindex2^=1;
   if(spanFault==12)e->r.currentOrigin[1]=0;
   if(spanFault==13)e->r.linked=qtrue;
   if(spanFault==14)e->r.eventTime=0;
  }
  spanFault=0;
  if(!agreement){
   /* Third ordinary lookup mutates a completed earlier Actor row. */
   fallbackMutation=5;spanRefused(mask);
   CHECK(spanVisits==2&&!spanOwned);changeSpan();fallbackMutation=0;
  }
 }
 agreement=1;
 selectedSlot=GAP;cod1HealthMasks[GAP].phase=5;
 spanFault=1;spanRefused(mask);
 CHECK(selectedReads==1&&spanVisits==2&&!spanOwned);
 changeSpan();
 /* A late write in the replay itself is detected on the next public
  * check, not by moving that check earlier or adding a third sweep. */
 spanFault=2;reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id));
 CHECK(selectedReads==2&&!spanOwned&&!G_Cod1NavigationWorldCurrent(id));
 CHECK(!cod1NavigationWorld.receipt);changeSpan();
 for(spanFault=3;spanFault<=4;spanFault++){
  spanRefused(mask);CHECK(selectedReads==2&&!spanOwned);
 }
 spanFault=0;selectedSlot=0;cod1HealthMasks[GAP].phase=4;
 reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&G_Cod1NavigationWorldCurrent(id));
 G_Cod1NavigationWorldEnd(id);
 memset(e,0,sizeof(*e));spanActor=0;
 printf("PASS immediate span ownership, fallback, reentry and late write mask=%u\n",mask);
}
/* The host and scene are synthetic. Check the real body, allocation
 * and operation readers, including the legacy all-child scan. */
static void addLoop(unsigned slot){
 gentity_t*e=g_entities+slot;
 GscTestLoopFxRow*r=gscTestLoops+slot;
 memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
 ++cod1EntityGeneration[slot];e->s.number=(int)slot;
 e->inuse=qtrue;e->s.eType=ET_GENERAL;e->classname=(char*)gscTestLoopClass;
 e->r.linked=qtrue;e->r.svFlags=SVF_NOCLIENT;
 CHECK(G_Cod1EntityCapture(e,&r->entity));
 r->scene.map_epoch=r->entity.epoch;r->scene.incarnation=4;
 r->request.runtime=1;r->request.operation=slot+2;
 r->body=*e;r->present=r->committed=1;
}
static void checkChildren(unsigned mask){
 const unsigned slotsFx[]={SLOT+1,SLOT+3,SLOT+11,SLOT+28,SLOT+29,SLOT+61};
 const unsigned n=sizeof(slotsFx)/sizeof(slotsFx[0]);
 const int oldCount=level.num_entities;
 unsigned i;
 uint64_t id;
 gentity_t*child=g_entities+SLOT+15;
 spanActor=SLOT+15;
 level.num_entities=SLOT+62;
 memset(child,0,sizeof(*child));child->inuse=qtrue;child->r.linked=qtrue;
 child->s.number=(int)spanActor;child->classname="actor";++cod1EntityGeneration[spanActor];
 for(i=0;i<n;++i)addLoop(slotsFx[i]);
 for(agreement=0;agreement<=1;++agreement){
  int paired=0;
#ifdef C1NW_PRIVATE_SPAN
  paired=agreement;
#endif
  childBuilds=childReads=0;reset();
  CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&queries==24);
  CHECK(childBuilds==paired&&childReads==(int)(2*n)*paired);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&queries==36);
  CHECK(childBuilds==paired&&childReads==(int)(2*n)*paired);
  G_Cod1NavigationWorldEnd(id);
  /* A non-body edge can change with identical tick, epoch, s, r and IDs.
   * Check both the saved image path and a fresh Begin after failure. */
  for(i=0;i<n;++i){
   CHECK(G_Cod1NavigationWorldBegin(mask,&id));
   child->tagParent=g_entities+slotsFx[i];
   CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);
   reset();id=912;
   CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&failures==1);
   CHECK(!cod1NavigationWorld.busy&&!cod1NavigationWorld.receipt&&!cod1NavigationWorld.first.phase);
   /* Discovering a blocked later target cannot suppress intervening imports. */
   CHECK(queries==(i==0?1:i==1?2:i==2?9:12));
   child->tagParent=NULL;
  }
  g_entities[SLOT+16].tagParent=g_entities+slotsFx[1]; /* unused child */
  child->tagParent=(gentity_t*)((unsigned char*)(g_entities+slotsFx[0])+1);
  CHECK(G_Cod1NavigationWorldBegin(mask,&id));
  child->tagParent=g_entities+level.num_entities; /* outside the active array */
  CHECK(G_Cod1NavigationWorldCurrent(id));G_Cod1NavigationWorldEnd(id);
  child->tagParent=g_entities+slotsFx[0]-1; /* live, non-FX parent */
  CHECK(G_Cod1NavigationWorldBegin(mask,&id));
  child->tagParent=NULL;g_entities[SLOT+16].tagParent=NULL;
  ++gscTestLoops[slotsFx[1]].request.operation;
  CHECK(!G_Cod1NavigationWorldCurrent(id));--gscTestLoops[slotsFx[1]].request.operation;
  ++g_entities[slotsFx[2]].health;id=912;
  CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912);--g_entities[slotsFx[2]].health;
 }
 /* An opaque selected-weapon reader attaches a child AFTER an earlier
  * FX probe. The previous negative index must not hide that edge. */
 agreement=1;selectedSlot=GAP;cod1HealthMasks[GAP].phase=5;
 spanFault=20;reset();id=912;
 CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&failures==1&&selectedReads==1);
 CHECK(child->tagParent==g_entities+SLOT+11&&!cod1NavigationWorld.receipt);
 selectedSlot=spanFault=0;cod1HealthMasks[GAP].phase=4;child->tagParent=NULL;
 reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&G_Cod1NavigationWorldCurrent(id));
 G_Cod1NavigationWorldEnd(id);
 for(i=0;i<n;++i){
  memset(g_entities+slotsFx[i],0,sizeof(gentity_t));
  memset(gscTestLoops+slotsFx[i],0,sizeof(GscTestLoopFxRow));
 }
 level.num_entities=oldCount;
 memset(child,0,sizeof(*child));spanActor=0;
 printf("PASS private loop edges, invalidation and public checks mask=%u\n",mask);
}
static void passiveUse(gentity_t*self,gentity_t*other,gentity_t*activator){}
static void privateBsp(unsigned mask){
 const unsigned at[]={SLOT+1,SLOT+3,SLOT+11,SLOT+15};
 const char*names[]={"actor_fixture","trigger_use","trigger_lookat","trigger_damage"};
 const int oldCount=level.num_entities;
 unsigned i;
 uint64_t id;
 int paired;
 gentity_t*spawner=g_entities+at[0];
 C1PathEntityRecord*damageRecord=cod1PathEntities+at[3];
 level.num_entities=SLOT+16;level.spawning=1;testIntake=47;
 for(i=0;i<4;i++){
  GscEntityRef q;
  gentity_t*e=g_entities+at[i];
  C1PathEntityRecord*r=cod1PathEntities+at[i];
  memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));++cod1EntityGeneration[at[i]];
  e->inuse=1;e->s.number=(int)at[i];e->classname="noclass";
  Cod1PathEntityMapBirth(e);e->classname=(char*)names[i];e->spawnflags=!i;
  Cod1PathEntityDispatch(e);e->r.svFlags=SVF_NOCLIENT;
  CHECK(G_Cod1EntityCapture(e,&q));
  if(!i){e->s.eType=ET_GENERAL;Cod1PathEntitySpawnerBorn(e);}
  else{
   e->s.eType=ET_INVISIBLE;e->s.modelindex=27;
   e->r.bmodel=1;e->r.contents=CONTENTS_TRIGGER;e->r.linked=1;
   if(i==1)e->use=passiveUse;
   G_Cod1PathTriggerProjectedBorn(e,&q,i+2);
   if(i==2){++e->r.linkcount;e->r.currentOrigin[2]=-10000;}
  }
  CHECK(r->present&&r->birth==3&&r->kind==(i?(int)i+2:11));
 }
 level.spawning=0;
 for(agreement=0;agreement<=1;++agreement){
  paired=0;
#ifdef C1NW_PRIVATE_SPAN
  paired=agreement;
#endif
  reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&queries==24);
  CHECK(intakeReads==2-paired&&projectionReads==2-paired&&passiveReads==4*paired);
  CHECK(G_Cod1NavigationWorldCurrent(id)&&queries==36);
  CHECK(intakeReads==3-paired&&projectionReads==3-paired&&passiveReads==4*paired);
  ++testIntake;CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);--testIntake;
  reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id));
  ++damageRecord->shape.eventTime;
  CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);
  --damageRecord->shape.eventTime;
  reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id));
  ++spawner->s.modelindex2;
  CHECK(!G_Cod1NavigationWorldCurrent(id)&&!cod1NavigationWorld.receipt);
  --spawner->s.modelindex2;
 }
 agreement=1;
 for(i=0;i<4;i++){
  if(i==0)cod1ActorByEntity[at[0]]=1;
  if(i==1)cod1SentientByEntity[at[0]]=1;
  if(i==2)cod1MapTrees.bodyByEntity[at[0]]=1;
  if(i==3)scriptModelThreads[at[0]].born=1;
  reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id));
  CHECK(intakeReads==2&&passiveReads==3*paired&&queries==24);
  G_Cod1NavigationWorldEnd(id);
  cod1ActorByEntity[at[0]]=cod1SentientByEntity[at[0]]=0;
  cod1MapTrees.bodyByEntity[at[0]]=scriptModelThreads[at[0]].born=0;
 }
 cod1EntityLinkBusy=1;reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id));
 CHECK(!passiveReads&&intakeReads==2&&projectionReads==2&&queries==24);
 G_Cod1NavigationWorldEnd(id);cod1EntityLinkBusy=0;
 /* Invalidate the earlier typed owner through each opaque reader.
  * The first pass completes; only the mandatory replay can detect it. */
 agreement=0;fallbackMutation=6;spanRefused(mask);
 CHECK(intakeReads==2&&!passiveReads&&testIntake==48);--testIntake;fallbackMutation=0;
 agreement=1;selectedSlot=GAP;cod1HealthMasks[GAP].phase=5;spanFault=21;
 spanRefused(mask);CHECK(selectedReads==1&&intakeReads==2&&!passiveReads&&testIntake==48);
 --testIntake;selectedSlot=spanFault=0;cod1HealthMasks[GAP].phase=4;
 reset();CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&passiveReads==4*paired);
 G_Cod1NavigationWorldEnd(id);
 for(i=0;i<4;++i){
  memset(g_entities+at[i],0,sizeof(gentity_t));memset(cod1PathEntities+at[i],0,sizeof(C1PathEntityRecord));
 }
 level.num_entities=oldCount;
 printf("PASS immediate spawner and projected triggers mask=%u reused=%d\n",mask,passiveReads);
}
int main(void){
 int n,final;
 load();g_gametype.integer=GT_SINGLE_PLAYER;
 n=word();CHECK(n>0&&CW_Count()>=4&&CW_Count()<=CW_MAX_DEFS);
 printf("definitions=%d\n",CW_Count());
 stringfield(mapName);stringfield(targetName);stringfield(classname);stringfield(model);
 training=field();named=field();flags=field();count=field();
 setupRows();
 cases(0x820011u);cases(0x2820011u);
 CHECK(!cod1NavigationWorld.receipt);
 final=level.num_entities;
 privateSpan(0x820011u);privateSpan(0x2820011u);
 checkChildren(0x820011u);checkChildren(0x2820011u);
 privateBsp(0x820011u);privateBsp(0x2820011u);
 damage(0x820011u);damage(0x2820011u);
 CHECK(passed==(FULL?706:90));
 printf("refusals=%d final=%d\n",passed,final);
 return 0;
}
"""

def one(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one occurrence of {old!r}")
    return text.replace(old, new)


def fixture(full, private_span=False):
    c = pickup.fixture()
    c=c[:c.index("static int contacts(void)")]
    setup=c[c.index("static gitem_t *setup(void)"):]
    c=c[:-len(setup)]+"static unsigned weaponSlot;\n"+setup.replace("SLOT","weaponSlot")
    mask=health.source("g_cod1_weapon_mask.inc")
    mask=one(mask," /* Earlier dynamic radiantName rows affect original first-match dispatch. */"," ++scans;")
    mask=one(mask,"  if(c->revision!=b->revision||","  ++compared;if(c->revision!=b->revision||")
    mask=one(mask,"  /* Adjacent complete image already checked. */","  ++adjacent;")
    c=one(c,'#include "g_cod1_weapon_mask.inc"',HEADER+mask)
    c=one(c," const gentity_t*expected=&h->snapshot;", " ++healthScans;const gentity_t*expected=&h->snapshot;")
    c=one(c," strcpy(out,model);",r"""
 ++queries;
 if(!agreement&&queries==3){
  if(fallbackMutation==1)cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]^=1;
  if(fallbackMutation==2)CHECK(!G_Cod1NavigationWorldCurrent(activeReceipt));
  if(fallbackMutation==3)changeSavedHealth();
  if(fallbackMutation==4)selectDuringRead();
  if(fallbackMutation==5)changeSpan();
  if(fallbackMutation==6)++testIntake;
 }
 strcpy(out,queries==forgedModel?"xmodel/changed":model);
""")
    c=one(c,"#define G_Cod1ActorPathRead(...) 0",r"""
static int actorPathProbe(const GscEntityRef*ref,cod1ActorPathView_t*out){
 ++sideReads;
 if(spanActor&&ref->slot==spanActor){
  ++spanVisits;
  memset(out,0,sizeof(*out));
  out->lease.entity=*ref;
  out->lease.serial=1+(spanFault==9&&spanVisits==2);
  if(spanVisits==2){
   if(spanFault==10)++cod1EntityGeneration[ref->slot];
   if(spanFault==11)g_entities[ref->slot].s.modelindex2^=1;
   if(spanFault==12)g_entities[ref->slot].r.currentOrigin[1]=1;
   if(spanFault==13)g_entities[ref->slot].r.linked=qfalse;
   if(spanFault==14)g_entities[ref->slot].r.eventTime=1;
  }
  out->linked=1;
  return 1;
 }
 if(!lateActor)return 0;
 CHECK(!memcmp(ref,&lateOwner,sizeof(lateOwner)));
 if(lateActor==1){CHECK(sideReads==1&&!bodyReads&&!scriptReads);return 0;}
 CHECK(lateActor==2&&sideReads==2&&scriptReads==1&&bodyReads==1&&cod1ActorByEntity[ref->slot]);
 memset(out,0,sizeof(*out));out->linked=1;
 lateActor=3;
 return 1;
}
#define G_Cod1ActorPathRead actorPathProbe""")
    c=one(c,"#define G_Cod1ActorPresenceRead(r,a,err,n) (*(a)=0,1)",
             "#define G_Cod1ActorPresenceRead(r,a,err,n) (++probeReads,*(a)=0,1)")
    c=one(c,"#define G_Cod1MapBodyPhysical(...) 0","#define G_Cod1MapBodyPhysical(...) (++bodyReads,0)")
    c=one(c,"#define G_Cod1RuntimeScriptContents(...) (-1)",r"""
static int runtimeContents(const GscEntityRef*r){
 ++scriptReads;
 if(lateActor){
  CHECK(lateActor==1&&sideReads==1&&bodyReads==1&&scriptModelThreads[r->slot].born);
  CHECK(!memcmp(r,&lateOwner,sizeof(lateOwner))&&!cod1ActorByEntity[r->slot]);
  cod1ActorByEntity[r->slot]=1;lateActor=2;
 }
 if(gapMutation&&scriptModelThreads[r->slot].born)cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]^=1;
 return -1;
}
#define G_Cod1RuntimeScriptContents runtimeContents""")
    c=one(c,"#define G_Cod1ItemLifecycleOwns(r) ownedLifecycle",
            "#define G_Cod1ItemLifecycleOwns(r) (ownedLifecycle||((r)->slot==selectedSlot))")
    c=one(c,"#define G_Cod1ItemLifecycleMaskCurrent(...) 0",
            "#define G_Cod1ItemLifecycleMaskCurrent(...) selectedProbe()")
    c=one(c,"#define G_Printf(...) abort()","#define G_Printf(...) (++failures)")
    nav=health.source("g_cod1_navigation_world.inc")
    fx=health.source("gsc_host/g_cod1_loop_fx_host.inc")
    loop=r"""
#define C1NW_LOCAL_LOOP_READ 1
typedef struct { uint64_t map_epoch; int incarnation; } GscTestFxScene;
typedef struct {
 GscEntityRef entity;GscTestFxScene scene;struct { uint64_t runtime,operation; } request;
 gentity_t body;int present,committed,published,retiring,death;
} GscTestLoopFxRow;
static GscTestLoopFxRow gscTestLoops[MAX_GENTITIES];
static int gscTestLoopBusy,gscTestLoopFreeBusy;
static int GscTestLoopScene(const GscTestFxScene*r){return r->incarnation==4;}
"""
    loop+=fx[fx.index("static const char gscTestLoopClass"):fx.index("static int GscTestLoopScene(")]
    loop+=fx[fx.index("static uint64_t GscTestLoopNavigation("):fx.index("static int GscTestLoopResource(")]
    c=one(c,"#define G_Cod1LoopFxNavigation(...) 0",loop)
    c=one(c,"first->childrenReady=1;","++childBuilds;first->childrenReady=1;")
    c=one(c,"return !!(bits[slot>>5]","++childReads;return !!(bits[slot>>5]")
    c=one(c,"#define Cod1PathProjectionRecord(...) 0","")
    registry=health.source("g_cod1_path_entity_registry.inc")
    c=one(c,"#define Cod1PathEntitySpawnerCurrent(...) 0","")
    c=one(c,"#define Cod1NavigationTriggerMask(...) 0","")
    support="#define G_Cod1SpawnerIntakeIdentity(ref) (++intakeReads,testIntake)\n"
    support+=health.function(registry,"static void Cod1PathEntitySpawnerBorn(")+"\n"
    support+=health.function(registry,"static int Cod1PathEntitySpawnerCurrent(")+"\n"
    support+=health.function(nav,"static int Cod1NavigationTriggerMask(")+"\n"
    c=one(c,"static int Cod1NavigationObserveRun(",support+"static int Cod1NavigationObserveRun(")
    c=one(c,"  if(r->kind==11)v.kind=7;", "  ++passiveReads;if(r->kind==11)v.kind=7;")
    projection="\n".join(health.function(registry, name) for name in (
        "static C1PathEntityRecord*Cod1PathEntityPending(",
        "void G_Cod1PathTriggerProjectedBorn(",
        "static C1PathEntityRecord*Cod1PathProjectionRecord("))
    projection=one(projection," C1PathEntityRecord*r;gentity_t*e;", " ++projectionReads;C1PathEntityRecord*r;gentity_t*e;")
    c=one(c,"static int Cod1PathFlagsCurrent(",projection+"\nstatic int Cod1PathFlagsCurrent(")
    helpers=health.function(health.source("gsc_host/g_cod1_entity_host.c"),"int G_Cod1WeaponItemReadersIdle(")+"\n"
    helpers+=health.function(health.source("gsc_host/g_cod1_entity_host.c"),"int G_Cod1NavigationDefinitionReadersReady(")+"\n"
    helpers+=health.function(nav,"static int C1NW_WeaponCandidate(")+"\n"
    c=one(c,"static int Cod1NavigationObserveRun(",helpers+"static int Cod1NavigationObserveRun(")
    rows=nav[nav.index("static int C1NW_Visit("):nav.index('#include "g_cod1_contact_world.inc"')]
    c=one(c,"#define player g_entities[0]",rows+"\n#define player g_entities[0]")
    c=one(c,"const unsigned full=\n", "++spanFull;\n  const unsigned full=\n")
    c=one(c,"int same=view->full<=1u&&", "++spanOwned;\n   int same=view->full<=1u&&")
    prefix="#define C1NW_PRIVATE_SPAN 1\n" if private_span else ""
    return prefix+"#define FULL %d\n"%full+c+DRIVER


def synthetic():
    blob=pickup.inputs(argparse.Namespace(main=None,manifest=None))
    n=struct.unpack_from("<I",blob,4)[0]
    start=12+n
    stop=start+struct.unpack_from("<I",blob,start-4)[0]
    parsed=blob[start:stop]
    defs=b"".join(pickup.pack(("fixture%d"%i).encode())+
                   pickup.pack(parsed.replace(b"m1garand",("fixture%d"%i).encode())) for i in range(47))
    return struct.pack("<I",48)+blob[4:stop]+defs+blob[stop:]


def original_table(source, raw, args):
    """Feed all game definitions through the mounted weapon-table loader."""
    import run_campaign_weapon_image_test as image

    # Keep the BSP rows supplied by the pickup fixture. Replace just its
    # filtered inventory definitions with the local table input stream.
    count = struct.unpack_from("<I", raw)[0]
    offset = 4
    for _ in range(2 * count):
        offset += 4 + struct.unpack_from("<I", raw, offset)[0]
    records = image.payload(image.archive_paths(args))
    reader = image.READER.replace("static void load(void)", "static void load_rows(void)")
    reader += r"""
static int WRCurrent(void*u){(void)u;return 1;}
static void load(void){
 cwTableHost_t host={NULL,WRCurrent,WRList,WRRead};
 load_rows();
 CHECK(CW_LoadOriginalTable(&host)==48&&CW_Count()==48);
}
"""
    old = health.function(source, "static void load(void)")
    return one(source, old, reader), records + raw[offset:]


def run(args):
    raw=pickup.inputs(args) if args.main or args.manifest else synthetic()
    src=fixture(args.full,args.private_span)
    if args.table:
        src,raw=original_table(src,raw,args)
    with tempfile.TemporaryDirectory(prefix="c1_navigation_") as name:
        work=Path(name)
        pickup.stage(work)
        game=work/"game"
        (game/"bg_misc.c").write_text(health.source("bg_misc.c"),encoding="utf-8")
        (game/"test.c").write_text(src,encoding="utf-8")
        mode=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        includes=["/I"+str(base / folder) for base in (health.GAME, health.SRC)
            for folder in ("","gsc_host","cod1_gsc")]
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/DWIN32","/DGAMEDLL","/Gy","/Gw",
             "/I.","/I../qcommon",*includes,*mode,"test.c","bg_misc.c","q_math.c","q_shared.c",
             "/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=game,check=True)
        subprocess.run([game/"test.exe"],input=raw,cwd=game,check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--main",type=Path)
    source.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--private-span",action="store_true")
    parser.add_argument("--table", action="store_true")
    args = parser.parse_args()
    if args.table and not (args.main or args.manifest):
        parser.error("--table requires --main or --manifest")
    run(args)
