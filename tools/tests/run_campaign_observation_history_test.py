"""Exercise GAME peer memory from spawn through detach, release and slot reuse."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <math.h>
#include "src/qcommon/cod1_actor_perception14.h"
#define COD1_SENTIENT_CAPACITY C1PER14_SLOTS
#define COD1_ACTOR_NO_INDEX UINT32_MAX
enum {COD1_CRITICAL_STATE=8,COD1_ACTOR_CAPACITY=32,MAX_GENTITIES=1024,COD1_ACTOR_LEASE_ACTOR=1,COD1_ACTOR_LEASE_PLAYER=2};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned sentientIndex,actorIndex,kind;} cod1ActorLease_t;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
typedef struct {int timer28,timer2c,timer34,invalid,currentSource;uint64_t revision,lastSelectionFrame,selectionSerial;} cod1ActorScriptedController_t;
typedef struct {unsigned since;GscEntityRef source;int friendly;} Cod1ActorSuppressionPlane;
typedef struct {
 int activation, nativeEnemyDeadline38,enemyKnown;
 unsigned actorIndex,kind,nativeAttackers3c,observation54;
 unsigned char observation58;
 uint64_t serial;
 GscEntityRef owner,enemy;
 struct {unsigned team;} defaults;
 struct {GscEntityRef entityGoal;float position[3];unsigned node0040,node004c;} rawGoal;
 uint64_t claimGraph,chainGraph,followSerial;
 unsigned followDirect,followPending,node0044;
 int followTime;
} cod1SentientRecord_t;
typedef struct {
 int activation,alive,initialized,dataInitialized,nativeDataInitialized,positionPostinit,dynamicTargetApplied;
 unsigned sentientIndex,nativeVisibilityQueriesF0;
 uint64_t serial;
 GscEntityRef owner,favoriteEnemy10f8;
 struct {int linked,busy;} spatial;
 struct {int active;GscEntityRef enemy;} combat;
 c1per14Memory_t observations;
 Cod1ObservationTarget observationTargets[C1PER14_SLOTS],avoidance778,avoidance77c,damageAttacker;
 uint64_t damageWorldEpoch,damageReportedEpoch;
 int damageStateUnavailable,damageLocation230,damageTaken21c;
 struct {struct {int health;} entity;} nativeData;
 struct {int stack[2],top,command_count;struct {int operation,state;} commands[1];} critical;
 struct {int busy;} grenadePreparation;
 struct {cod1ActorLease_t contact;int timeout,singleWait,source,kind,category;uint64_t frame;} mapPath;
 struct {int currentTop,currentStack[2],claimedNode40;} turretMount;
 struct {uint32_t pathWords[244],lifeWords[65];struct {unsigned cell0120,cell0134;} allocation;} defaults;
 struct {struct {GscEntityRef ref;uint64_t actorSerial;} hit,ground;} contacts;
 Cod1ActorSuppressionPlane suppressionPlanes[4];
 cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
static struct {int time,framenum,spawning,restarted;} level;
static struct {int integer;} g_debugMove;
#define ENTITYNUM_WORLD 1022
static struct {struct {float currentOrigin[3];} r;GscEntityRef owner;} g_entities[MAX_GENTITIES];
static int cod1EntityReady=1;
static int ActorMapAvailable(void){return 1;}
#define G_Printf(...) ((void)0)
#define G_Cod1CoverChange(...) (assert(0),0)
#define G_Cod1NativeGrenadeForgetSecondary(...) ((void)0)
#define ActorControllerRetire(...) ((void)0)
#define FreshAuxRetire(...) ((void)0)
#define ActorMapTreeUnbind(...) ((void)0)
#define ActorGenericRetire(...) ((void)0)
#define TurretMountRetire(...) ((void)0)
/* pool */
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r&&r->slot<MAX_GENTITIES&&r->epoch&&ActorRefEqual(r,&g_entities[r->slot].owner);
}
/* production */
static void reset(void){
 unsigned i;
 memset(g_entities,0,sizeof(g_entities));
 /* reset storage */
 cod1ActorSerial=0;cod1SentientCounter=cod1ActorCounter=-1;
 for(i=0;i<C1PER14_SLOTS;i++)cod1Sentients[i].activation=-1;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)cod1Actors[i].activation=-1;
 level.time=1150;level.framenum=23;
}
static cod1ActorLease_t spawn(unsigned index,unsigned j,unsigned slot,unsigned generation,unsigned team){
 cod1ActorLease_t l={0};
 cod1SentientRecord_t*s=cod1Sentients+j;
 GscEntityRef ref={UINT64_C(0x1900000001),slot,generation};
 assert(s->activation<0&&!cod1SentientByEntity[slot]);
 g_entities[slot].owner=ref;
 g_entities[slot].r.currentOrigin[0]=(float)slot;
 g_entities[slot].r.currentOrigin[1]=(float)generation;
 g_entities[slot].r.currentOrigin[2]=(float)level.time;
 s->owner=l.entity=ref;s->serial=l.serial=++cod1ActorSerial;
 s->actorIndex=l.actorIndex=index;s->activation=level.time;s->defaults.team=team;
 s->kind=l.kind=index==COD1_ACTOR_NO_INDEX?COD1_ACTOR_LEASE_PLAYER:COD1_ACTOR_LEASE_ACTOR;
 s->observation54=slot*31;s->observation58=(unsigned char)slot;
 cod1SentientByEntity[slot]=j+1;l.sentientIndex=j;
 if(index!=COD1_ACTOR_NO_INDEX){
  cod1ActorRecord_t*a=cod1Actors+index;
  assert(a->activation<0&&!cod1ActorByEntity[slot]);
  a->owner=ref;a->serial=l.serial;a->activation=level.time;a->sentientIndex=j;
  a->alive=a->dataInitialized=a->nativeDataInitialized=a->spatial.linked=1;
  a->scriptedController.revision=1;cod1ActorByEntity[slot]=index+1;
 }
 assert(ActorLeaseValid(&l));
 return l;
}
static void retire(const cod1ActorLease_t*l){
 assert(ActorLeaseValid(l));
 if(l->kind==COD1_ACTOR_LEASE_PLAYER)ActorRetireSentient(l->sentientIndex);
 else {
  const C1AIRecord empty={0};
  C1AIRecord *p=cod1ActorImmediate+l->actorIndex;
  p->lease=*l;p->runtime=11;p->catalog=7;p->knownAngle=p->known144=1;
  p->cell0138=0x3f800000u;p->tick=level.time;
  ActorRetireActor(l->actorIndex);
  assert(!memcmp(p,&empty,sizeof(*p)));
 }
 assert(!ActorLeaseValid(l));
 memset(&g_entities[l->entity.slot],0,sizeof(g_entities[0]));
}
static unsigned refusals;
static void reject(const cod1ActorLease_t*l){
 static cod1ActorRecord_t saved;
 static Cod1ObservationHistory history[C1PER14_SLOTS];
 unsigned i=l->actorIndex;
 saved=cod1Actors[i];memcpy(history,cod1History[i],sizeof(history));
 assert(!ActorObservationInheritPeers(l));
 assert(!memcmp(&saved,cod1Actors+i,sizeof(saved))&&!memcmp(history,cod1History[i],sizeof(history)));
 refusals++;
}
static void chain(unsigned j,unsigned team,unsigned kind){
 cod1ActorLease_t t,x,y,z,fresh,next,reused,out,other;
 cod1ActorRecord_t *p,*a;
 c1per14Row_t first,newest,expected;
 Cod1ObservationHistory *h;
 C1VisibilityPlan plan;
 float visibility=-1;
 unsigned k;
 reset();
 t=spawn(kind?0:COD1_ACTOR_NO_INDEX,j,179,1,3-team);
 x=spawn(1,1,165,4,team);y=spawn(2,2,549,2,team);
 assert(ActorObservationSeedInitial(&x)&&ActorObservationSeedInitial(&y));
 p=cod1Actors+1;p->observations.row[j].word[0]=1;
 p->observations.row[j].word[1]=0x3f800000;p->observations.row[j].word[2]=1150;
 p->observations.row[j].word[4]=567;p->observations.row[j].word[5]=800;
 p->observations.row[j].word[7]=13;first=p->observations.row[j];
 level.time=9400;z=spawn(3,3,578,1,team);assert(ActorObservationSeedInitial(&z));
 newest=cod1Actors[3].observations.row[j];assert(newest.word[6]==9400);
 other=spawn(31,4,419,3,3-team);
 level.time=17000;assert(ActorObservationWriteBody(&other,cod1Sentients+j,&t));
 p->suppressionPlanes[2].source=t.entity;p->suppressionPlanes[2].since=900;
 cod1Sentients[1].enemy=t.entity;cod1Sentients[j].nativeAttackers3c=1;
 p->combat.active=1;p->combat.enemy=t.entity;
 cod1Actors[2].combat.active=1;cod1Actors[2].combat.enemy=other.entity;
 p->avoidance778.serial=kind?t.serial:y.serial;p->avoidance778.owner=kind?t.entity:y.entity;
 p->avoidance77c.serial=kind?y.serial:t.serial;p->avoidance77c.owner=kind?y.entity:t.entity;
 level.time=20150;ActorDetachSentientRelations(j,0);
 assert(p->avoidance778.serial&&p->avoidance77c.serial&&!p->mapPath.singleWait);
 assert(ActorLeaseValid(&t)&&p->observationTargets[j].serial==t.serial&&!ActorHistoryRead(p,j));
 first.word[0]=0;
 assert(!memcmp(&p->observations.row[j],&first,sizeof(first)));
 assert(!p->suppressionPlanes[2].since&&!cod1Sentients[1].enemy.epoch);
 assert(p->combat.active&&!p->combat.enemy.epoch&&!p->combat.enemy.slot&&!p->combat.enemy.generation);
 assert(ActorRefEqual(&cod1Actors[2].combat.enemy,&other.entity));
 assert(p->scriptedController.timer34==(team==2?20650:0));
 p->mapPath.timeout=21350;level.time=21250;retire(&t);
 assert(!p->avoidance778.serial&&!p->avoidance77c.serial&&p->mapPath.singleWait&&p->mapPath.timeout==21350);
 assert(!p->observationTargets[j].serial&&!p->observationTargets[j].owner.epoch);
 assert(!memcmp(&p->observations.row[j],&first,sizeof(first))&&ActorHistoryRead(p,j)==t.serial);
 level.time=122750;fresh=spawn(4,5,562,5,team);assert(ActorObservationSeedInitial(&fresh));
 a=cod1Actors+4;a->observations.row[j].word[5]=91;a->observations.row[j].word[7]=92;
 h=&cod1History[3][j];
 /* Valid earlier peers must not leak into a failed later transfer. */
 for(k=0;k<16;k++){
  cod1Actors[3].observations.row[j].word[k]^=1;reject(&fresh);
  cod1Actors[3].observations.row[j].word[k]^=1;
 }
 h->epoch++;reject(&fresh);h->epoch--;
 h->observerSerial++;reject(&fresh);h->observerSerial--;
 h->releasedSerial=0;reject(&fresh);h->releasedSerial=t.serial;
 cod1Actors[3].observationTargets[j].owner.slot=999;reject(&fresh);
 cod1Actors[3].observationTargets[j].owner.slot=0;
 cod1Actors[3].observationTargets[j].serial=t.serial;reject(&fresh);
 cod1Actors[3].observationTargets[j].serial=0;
 level.time=9399;reject(&fresh);level.time=122750;
 assert(ActorObservationInheritPeers(&fresh));
 expected=newest;expected.word[5]=expected.word[7]=0;
 assert(!memcmp(&a->observations.row[j],&expected,sizeof(expected)));
 assert(ActorHistoryRead(a,j)==t.serial&&!a->observationTargets[j].serial);
 assert(ActorVisibilityCollect(&fresh,&plan)&&plan.count==1&&plan.list[0].index==4);
 retire(&x);retire(&y);retire(&z);retire(&other);
 assert(!cod1History[1][j].observerSerial&&!cod1History[3][j].observerSerial);
 level.time+=1050;next=spawn(1,1,585,1,team);
 assert(ActorObservationSeedInitial(&next)&&ActorObservationInheritPeers(&next));
 assert(ActorHistoryRead(p,j)==t.serial&&!memcmp(&p->observations.row[j],&expected,sizeof(expected)));
 reused=spawn(0,j,179,2,3-team);
 assert(!ActorLeaseValid(&t)&&ActorVisibilityBinding(p,&reused)&&!ActorVisibilityBinding(p,&t));
 assert(ActorVisibilityCollect(&next,&plan)&&plan.count==1&&ActorVisibilityNext(&plan,&out)==(int)j);
 assert(out.serial==reused.serial&&out.entity.generation==2&&ActorVisibilityNext(&plan,&out)==C1PER14_NONE);
 assert(!ActorMapSightFraction(p,&reused,level.time,INT32_MAX/2,&visibility)&&visibility==-1);
 retire(&reused);assert(ActorHistoryRead(p,j)==t.serial);
 reused=spawn(0,j,179,3,3-team);
 assert(ActorObservationSeedInitial(&reused));
 assert(!ActorObservationWriteBody(&next,cod1Sentients+j,&t));
 assert(ActorObservationWriteBody(&next,cod1Sentients+j,&reused));
 assert(!ActorHistoryRead(p,j)&&ActorVisibilityBinding(p,&reused));
 assert(p->observations.row[j].word[6]==(unsigned)level.time&&p->observationTargets[j].serial==reused.serial);
 assert(!memcmp(p->observations.row[j].word+8,g_entities[179].r.currentOrigin,12));
 retire(&reused);assert(ActorHistoryRead(p,j)==reused.serial);
 retire(&next);retire(&fresh);
}
static void competing(unsigned j,unsigned team){
 cod1ActorLease_t t,x,y,z;
 cod1ActorRecord_t*a;
 c1per14Row_t row;
 C1VisibilityPlan plan;
 float f;
 reset();t=spawn(0,j,127,99,3-team);
 x=spawn(1,1,415,7,team);y=spawn(2,2,617,4,team);z=spawn(3,3,111,8,team);
 a=cod1Actors+3;
 assert(ActorObservationSeedInitial(&z));
 row=a->observations.row[j];
 assert(ActorObservationSeedInitial(&x)&&ActorObservationSeedInitial(&y));
 assert(ActorObservationInheritPeers(&z)&&!memcmp(&row,&a->observations.row[j],sizeof(row)));
 level.time+=50;
 assert(ActorObservationWriteBody(&x,cod1Sentients+j,&t));
 assert(ActorObservationWriteBody(&y,cod1Sentients+j,&t));
 cod1Actors[2].observations.row[j].word[6]=0xffffffffu;
 cod1Actors[1].observationTargets[j].owner.generation++;reject(&z);
 cod1Actors[1].observationTargets[j].owner.generation--;
 assert(ActorObservationInheritPeers(&z));
 assert(!memcmp(&cod1Actors[1].observations.row[j],&a->observations.row[j],sizeof(row)));
 assert(a->observationTargets[j].serial==t.serial);
 cod1Actors[2].observations.row[j].word[6]=level.time;
 a->observations.row[j].word[1]=0x3f800000;a->observations.row[j].word[2]=level.time;
 assert(ActorMapSightFraction(a,&t,level.time,500,&f)&&f==1);
 retire(&t);t=spawn(0,j,127,100,3-team);
 assert(ActorVisibilityCollect(&z,&plan)&&plan.count==1);
 assert(!ActorMapSightFraction(a,&t,level.time,500,&f));
 a->observations.row[j].word[1]^=1;assert(!ActorVisibilityCollect(&z,&plan));
 a->observations.row[j].word[1]^=1;assert(ActorObservationWriteBody(&z,cod1Sentients+j,&t));
 a->observationTargets[j].owner.generation--;
 retire(&t);assert(!ActorHistoryRead(a,j));
 t=spawn(0,j,127,101,3-team);assert(!ActorVisibilityBinding(a,&t));
}
static void orders(unsigned j,unsigned team){
 cod1ActorLease_t target,observer,peer,reused,other;
 cod1ActorRecord_t*a;
 c1per14Memory_t before;
 Cod1ObservationHistory proof;
 uint64_t mask,expected;
 float f;
 reset();target=spawn(0,j,127,99,3-team);
 peer=spawn(2,2,617,4,team);other=spawn(3,3,111,8,3-team);
 observer=spawn(1,1,415,7,team);
 a=cod1Actors+1;
 assert(ActorObservationSeedInitial(&observer));
 for(unsigned i=0;i<C1PER14_SLOTS;i++)a->observations.row[i].word[7]=level.time+i;
 retire(&target);
 before=a->observations;
 assert(ActorMapTurretOrders(&observer,&mask)&&mask==(UINT64_C(1)<<3));
 ActorMapTurretResetOrders(&observer,mask);before.row[3].word[7]=0;
 assert(!memcmp(&a->observations,&before,sizeof(before))&&ActorHistoryRead(a,j)==target.serial);
 reused=spawn(0,j,127,100,3-team);
 expected=mask|(UINT64_C(1)<<j);mask=UINT64_MAX;
 a->observations.row[3].word[7]=before.row[3].word[7]=30000;
 proof=cod1History[1][j];
 cod1History[1][j].tail[6]++;
 assert(!ActorMapTurretOrders(&observer,&mask)&&mask==UINT64_MAX);
 cod1History[1][j]=proof;
 assert(ActorMapTurretOrders(&observer,&mask)&&mask==expected);
 assert(!memcmp(&a->observations,&before,sizeof(before)));
 ActorMapTurretResetOrders(&observer,mask);
 before.row[j].word[7]=before.row[3].word[7]=proof.tail[6]=0;
 assert(!memcmp(&a->observations,&before,sizeof(before))&&!memcmp(&cod1History[1][j],&proof,sizeof(proof)));
 assert(!a->observationTargets[j].serial&&ActorHistoryRead(a,j)==target.serial&&ActorVisibilityBinding(a,&reused));
 assert(!ActorMapSightFraction(a,&reused,level.time,30000,&f));
 for(unsigned i=0;i<=4;i++)if(i!=1&&i!=2){
  cod1Sentients[1].defaults.team=i;mask=UINT64_MAX;
  assert(ActorMapTurretOrders(&observer,&mask)&&!mask);
 }
}
static void formation(unsigned player,unsigned pending,unsigned why,unsigned direct){
 reset();
 const uint64_t graph=UINT64_C(0x7000000007);
 cod1ActorLease_t next=spawn(player?COD1_ACTOR_NO_INDEX:0,0,player?0:171,3,2);
 cod1ActorLease_t l=spawn(1,1,578,1,2),f=spawn(2,2,589,3,2);
 cod1SentientRecord_t*n=cod1Sentients,*s=n+1,*o=n+2;
 n->chainGraph=s->chainGraph=o->chainGraph=graph;
 n->node0044=9;s->node0044=12;
 s->rawGoal.entityGoal=n->owner;s->followSerial=n->serial;
 s->followTime=800;s->rawGoal.node004c=11;
 o->rawGoal.entityGoal=s->owner;o->followSerial=s->serial;
 o->followTime=900;o->rawGoal.node004c=pending?0:13;o->followPending=pending;
 o->node0044=14;o->claimGraph=graph;o->rawGoal.node0040=16;
 o->rawGoal.position[0]=42;
 assert(ActorFollowTarget(o)==s&&ActorFollowTarget(s)==n);
 switch(why){
 case 1:ActorGoalReleasePoint(s);break;
 case 2:s->followSerial++;break;
 case 3:n->chainGraph++;break;
 case 4:o->followSerial++;break;
 case 5:o->defaults.team=1;break;
 case 6:s->rawGoal.entityGoal=o->owner;s->followSerial=f.serial;break;
 case 7:s->rawGoal.entityGoal=s->owner;s->followSerial=l.serial;break;
 case 8:s->rawGoal.entityGoal.generation++;break;
 case 9:o->node0044=0;s->followTime=level.time+1;break;
 case 10:o->chainGraph++;break;
 case 11:n->node0044=0;break;
 }
 if(!direct)ActorDetachSentientRelations(1,0);
 for(unsigned pass=0;pass<2;pass++){
  if(!pass&&direct)continue;
  if(pass)retire(&l);
  assert(ActorLeaseValid(&f)&&ActorLeaseValid(&next));
  assert(o->followTime==900&&o->claimGraph==graph&&o->rawGoal.node0040==16&&
         o->rawGoal.position[0]==42&&o->node0044==(why==9?0:14));
  assert(o->chainGraph==(why==9?0:why==10?graph+1:graph));
  if(!why){
   assert(ActorFollowTarget(o)==n&&o->followSerial==next.serial&&
          ActorRefEqual(&o->rawGoal.entityGoal,&next.entity));
   assert(o->rawGoal.node004c==(pending?0:13)&&o->followPending==pending);
  }else assert(!o->rawGoal.entityGoal.epoch&&!o->followSerial&&!o->followPending&&
                !o->rawGoal.node004c&&!ActorFollowTarget(o));
 }
 spawn(1,1,578,2,2);
 assert(ActorFollowTarget(o)==(why?NULL:n));
 if(!why){
  retire(&next);
  assert(!ActorFollowTarget(o)&&!o->rawGoal.entityGoal.epoch&&!o->followSerial&&
         !o->rawGoal.node004c&&!o->followPending&&o->node0044==14);
 }
}
static void retirementPath(void){
 enum {TAIL=(0x6fc-0x374)/4,HIT=(0x35c-0x26c)/4};
 for(unsigned k=0;k<16;k++)for(unsigned low=0;low<4;low++){
  const unsigned masks[]={0,1,0x8000,0xffff};
  reset();
  cod1ActorLease_t old=spawn(k==1?COD1_ACTOR_NO_INDEX:0,0,585,3,2);
  cod1ActorLease_t other=spawn(31,35,581,2,2);
  cod1ActorRecord_t*a=cod1Actors+31;
  a->defaults.pathWords[TAIL-1]=0x12345678;
  a->defaults.pathWords[TAIL]=((k==2?586u:585u)<<16)|masks[low];
  a->defaults.pathWords[TAIL+1]=0x87654321;
  a->defaults.lifeWords[HIT]=k==3?586:585;
  a->contacts.hit.ref=old.entity;a->contacts.hit.actorSerial=old.serial;
  a->contacts.ground=a->contacts.hit;
  if(k==4)a->contacts.hit.ref.epoch++;
  if(k==5)a->contacts.hit.ref.slot++;
  if(k==6)a->contacts.hit.ref.generation++;
  if(k==7)a->contacts.hit.actorSerial++;
  if(k==8)a->alive=0;
  if(k==9)a->contacts.hit.actorSerial=0;
  ActorDetachSentientRelations(0,0);
  assert(a->defaults.pathWords[TAIL]>>16==(k==2?586:585));
  assert(a->defaults.lifeWords[HIT]==(k==3?586:585));
  if(k==10)cod1SentientByEntity[581]=1;
  if(k==11)cod1ActorByEntity[581]=1;
  if(k==12)a->serial++;
  if(k==13)a->owner.generation++;
  if(k==14)a->activation=-1;
  if(k==15)a->owner.epoch++;
  cod1ActorRecord_t saved=*a;
  retire(&old);
  if(k!=1&&k!=2&&k<10)saved.defaults.pathWords[TAIL]=0x07ff0000|masks[low];
  if(k==0||k==2||k==8){
   saved.defaults.lifeWords[HIT]=2047;
   memset(&saved.contacts.hit,0,sizeof(saved.contacts.hit));
  }
  assert(!memcmp(&saved.defaults,&a->defaults,sizeof(a->defaults)));
  assert(!memcmp(&saved.contacts,&a->contacts,sizeof(a->contacts)));
  if(k==0){
   cod1ActorLease_t fresh=spawn(0,0,585,4,2);
   assert(ActorLeaseValid(&other)&&fresh.serial!=old.serial);
   assert(ActorLeaseValid(&fresh)&&a->defaults.pathWords[TAIL]>>16==2047);
   assert(a->defaults.lifeWords[HIT]==2047&&!a->contacts.hit.actorSerial);
  }
 }
 puts("PASS 64 route releases, detach versus free, high half only, hit provenance and pool reuse");
}
/* Retirement clears an existing yield pair without renewing the deadline.
 * A critical STOP can still own the visit on either side of expiration. */
static void retirementYield(void){
 for(int source=1;source<=3;source++)for(int lag=-1;lag<=2;lag++)for(int delay=-1;delay<=1;delay++){
  cod1ActorLease_t t,x,y;
  cod1ActorRecord_t *p;
  int owned=source!=2 && lag>=0 && lag<=1;
  reset();
  t=spawn(0,0,179,1,1);
  x=spawn(1,1,165,4,2);
  y=spawn(2,2,549,2,1);
  level.time=21350;p=cod1Actors+x.actorIndex;
  p->avoidance778.serial=t.serial;p->avoidance778.owner=t.entity;
  p->avoidance77c.serial=y.serial;p->avoidance77c.owner=y.entity;
  p->turretMount.currentTop=1;p->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  p->scriptedController.selectionSerial=1;p->scriptedController.lastSelectionFrame=100;
  p->scriptedController.currentSource=p->mapPath.source=source;
  p->mapPath.frame=100+lag;p->mapPath.category=7;p->mapPath.timeout=level.time+delay;
  p->favoriteEnemy10f8=t.entity;cod1Sentients[x.sentientIndex].enemy=y.entity;
  retire(&t);
  assert(!p->avoidance778.serial && !p->avoidance77c.serial && !p->favoriteEnemy10f8.epoch);
  assert(ActorRefEqual(&cod1Sentients[x.sentientIndex].enemy,&y.entity));
  assert(p->mapPath.timeout==level.time+delay && p->mapPath.singleWait==(delay>0 || owned));
 }
 puts("PASS 36 yield releases, critical stop ownership, deadlines and independent favorite retirement");
}
/* A target can detach during a critical run. The ordinary reaction timer
 * changes but the live route, action 211, heading override and selected
 * animation all remain owned until the next underlying Think. */
static void releaseDuringTravel(void){
 enum {LEN=0x380/4,START=0x3bc/4};
 for(unsigned k=0;k<8;k++){
  cod1ActorLease_t target,runner;
  cod1ActorRecord_t *a,saved;
  cod1SentientRecord_t *t,*s,expected;
  reset();
  target=spawn(0,0,247,2,1);runner=spawn(1,1,597,2,2);
  a=cod1Actors+runner.actorIndex;s=cod1Sentients+runner.sentientIndex;
  t=cod1Sentients+target.sentientIndex;
  ActorMapCombatTimer(&cod1Actors[0].scriptedController,247000,400);
  ActorMapCombatTimer(&a->scriptedController,247200,211);
  a->mapPath.source=a->scriptedController.currentSource=2;
  a->mapPath.frame=a->scriptedController.lastSelectionFrame=395;
  a->mapPath.category=1;a->scriptedController.selectionSerial=21;
  a->turretMount.currentTop=1;a->turretMount.currentStack[0]=2;
  a->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  a->defaults.pathWords[LEN]=2;a->defaults.pathWords[START]=247200;
  a->defaults.allocation.cell0120=4;a->defaults.allocation.cell0134=1;
  s->enemy=target.entity;s->nativeEnemyDeadline38=248200;
  a->combat.active=1;a->combat.enemy=s->enemy;t->nativeAttackers3c=1;
  a->observations.row[0].word[0]=1;a->observations.row[0].word[6]=247100;
  if(k==1)a->combat.enemy.generation++;
  if(k==2)s->enemy.generation++;
  if(k==3)a->owner.generation++;
  if(k==4)a->serial++;
  if(k==5)a->scriptedController.timer34=248450;
  if(k==6)a->scriptedController.revision=UINT64_MAX;
  if(k==7)s->defaults.team=1;
  saved=*a;expected=*s;
  level.time=cod1Actors[0].scriptedController.timer2c+750;
  assert(level.time==247800);
  if(k!=3&&k!=4){
   saved.observations.row[0].word[0]=0;
   if(k!=2){
    if(k!=1)memset(&saved.combat.enemy,0,sizeof(saved.combat.enemy));
    memset(&expected.enemy,0,sizeof(expected.enemy));expected.nativeEnemyDeadline38=0;
    if(k==6)saved.scriptedController.invalid=1;
    else if(k!=5&&k!=7){
     saved.scriptedController.timer34=248300;
     ++saved.scriptedController.revision;
    }
   }
  }
  ActorDetachSentientRelations(0,0);
  assert(!memcmp(a,&saved,sizeof(saved))&&!memcmp(s,&expected,sizeof(expected)));
  assert(t->nativeAttackers3c==(k>=2&&k<=4));
  ActorDetachSentientRelations(0,0);
  assert(!memcmp(a,&saved,sizeof(saved))&&!memcmp(s,&expected,sizeof(expected)));
 }
 puts("PASS target detach during critical travel, stale generations, timers and independent combat owner");
}
static void delayedImpact(void){
 cod1ActorLease_t source,hurt,ally,replacement,other,dying;
 cod1ActorRecord_t *a=cod1Actors+1,*peer=cod1Actors+2,*b=cod1Actors+3;
 cod1ActorRecord_t *victim=cod1Actors+4;
 C1ImpactNotice live={0},gone={0};
 c1per14Row_t prior;
 reset();
 source=spawn(0,0,164,6,1);
 hurt=spawn(1,1,118,2,2);
 ally=spawn(2,2,119,4,2);
 other=spawn(3,3,121,3,2);
 dying=spawn(4,4,123,1,2);
 cod1Sentients[1].enemyKnown=cod1Sentients[3].enemyKnown=cod1Sentients[4].enemyKnown=1;
 ActorDamageAttacker(a,&source,NULL);
 ActorDamageAttacker(peer,&source,NULL);peer->damageAttacker.owner.generation++;
 ActorDamageAttacker(b,&source,NULL);b->damageAttacker.serial++;
 ActorDamageAttacker(victim,&source,NULL);
 victim->alive=0;victim->damageLocation230=1;victim->damageTaken21c=96;
 victim->turretMount.currentStack[0]=2;victim->critical.stack[0]=6;
 victim->critical.command_count=victim->critical.commands[0].operation=1;
 victim->critical.commands[0].state=6;
 assert(ActorDeathLifetime(victim));
 level.time+=450;
 ActorDetachSentientRelations(0,0);
 assert(a->damageAttacker.serial==source.serial&&victim->damageAttacker.serial==source.serial);
 assert(ActorImpactAudience(&hurt,level.time,1,&live)&&live.target.serial==source.serial&&live.count);
 retire(&source);
 assert(!a->damageAttacker.serial&&ActorRefEqual(&a->damageAttacker.owner,&source.entity));
 assert(!a->damageReportedEpoch&&!a->damageWorldEpoch);
 assert(!victim->damageAttacker.serial&&ActorRefEqual(&victim->damageAttacker.owner,&source.entity));
 assert(ActorDeathLifetime(victim));
 assert(peer->damageAttacker.serial==source.serial&&b->damageAttacker.serial==source.serial+1);
 replacement=spawn(0,0,source.entity.slot,source.entity.generation+1,1);
 prior=peer->observations.row[0];
 level.time+=50;
 assert(!ActorPainRelay(&other,level.time)&&b->damageAttacker.serial);
 victim->turretMount.currentStack[0]=6;victim->critical.command_count=0;
 assert(ActorDeathLifetime(victim)&&ActorImpactAudience(&dying,level.time,0,&gone));
 assert(!gone.count&&!gone.target.serial);
 victim->damageAttacker.owner.generation=0;assert(!ActorDeathLifetime(victim));
 victim->damageAttacker.owner=source.entity;
 assert(ActorPainRelay(&hurt,level.time)&&!a->damageAttacker.owner.epoch&&
        a->damageReportedEpoch==hurt.entity.epoch&&!a->damageWorldEpoch);
 assert(!memcmp(&prior,&peer->observations.row[0],sizeof(prior))&&!peer->observationTargets[0].serial);
 assert(ActorPainRelay(&hurt,level.time)&&!peer->observationTargets[0].serial);
 ActorDamageAttacker(a,&replacement,NULL);
 assert(!a->damageReportedEpoch&&ActorPainRelay(&hurt,level.time));
 assert(ActorLeaseValid(&ally)&&peer->observationTargets[0].serial==replacement.serial);
 puts("PASS delayed pain and lethal hits retain the original entity across attacker retirement and slot reuse");
}
int main(void){
 unsigned j,team,cases=0;
 delayedImpact();
 releaseDuringTravel();
 retirementPath();
 retirementYield();
 for(unsigned p=0;p<2;p++)for(unsigned d=0;d<2;d++)
  for(unsigned w=0;w<12;w++)for(unsigned freeNow=0;freeNow<2;freeNow++)
   formation(p,d,w,freeNow);
 puts("PASS 96 formation transfers, pending destinations, absent or stale successors, anchors and slot reuse");
 for(j=0;j<C1PER14_SLOTS;j++)if(!j||j>5)for(team=1;team<=2;team++){
  chain(j,team,1);chain(j,team,0);competing(j,team);orders(j,team);cases+=3;
 }
 assert(cases==186&&refusals==62*(22*2+1));
 printf("PASS %u spawn and retirement chains, %u atomic refusals, 62 turret order resets, both teams, Actor/player reuse\n",cases,refusals);
 return 0;
}
"""


def source():
    def read(name):
        filename = f"g_cod1_actor_{name}.inc"
        path = HOST / filename
        return (path if path.is_file() else ROOT / "src/game/gsc_host" / filename).read_text(encoding="utf-8")

    def part(text, start, end):
        i = text.index(start)
        return text[i:text.index(end, i)]

    def body(text, start):
        return part(text, start, "\n}") + "\n}\n"

    registry = read("registry")
    observation = read("observation")
    pool = part(registry, "static cod1ActorRecord_t cod1Actors[", "static int32_t cod1ActorCriticalDisabled;")
    pool += part(registry, "typedef struct {int known144,tick;", "static C1AIRecord cod1ActorImmediate[")
    pool += "static C1AIRecord cod1ActorImmediate[COD1_ACTOR_CAPACITY];"
    pool += body(registry, "static int ActorRefEqual(")
    reset = part(registry, "    memset( cod1Actors, 0,", "    memset( cod1SentientByEntity, 0,")
    reset += "    memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));"
    production = [
        body(read("locomotion_select"), "static int ActorMapCriticalStopOwner("),
        body(read("map_route"), "static void ActorMapReleaseYield("),
        part(registry, "static int ActorLeaseRecordsValid(", "/* +40 is an owned"),
        part(registry, "static int32_t ActorRetirementStamp(", "static int ActorMapTreeReserve("),
        body(registry, "static void ActorRetireActor( uint32_t index ) {"),
        part(observation, "static int ActorPerceptionMemberLease(", "extern vmCvar_t g_cod1AIDebugThreat;"),
        body(read("goal"), "static void ActorGoalReleasePoint("),
        body(read("entity_goal"), "static cod1SentientRecord_t *ActorFollowTarget("),
        part(observation, "static int ActorPerceptionTailTeam(", "typedef struct C1MapPerception"),
        body(registry, "static int SentientLeaseForEntity("),
        body(registry, "static int ActorDeathLifetime("),
        body(observation, "static int ActorThreatTimerReady("),
        body(read("damage_finish"), "static void ActorDamageAttacker("),
        part(read("map_death"), "static int ActorImpactRefresh(", "/* GAME 59510."),
        body(read("map_combat"), "static int ActorMapSightFraction("),
        body(read("map_combat"), "static void ActorMapCombatTimer(cod1ActorScriptedController_t*m,"),
        part((ROOT / "src/game/gsc_host/g_cod1_actor_map_turret.inc").read_text(encoding="utf-8"),
             "static int ActorMapTurretOrders(", "static int ActorMapTurretEnter("),
    ]
    return (CHECK.replace("/* pool */", pool).replace("/* reset storage */", reset)
            .replace("/* production */", "\n".join(production)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "history.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                        *flags, "/I", ROOT, "history.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "history.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
