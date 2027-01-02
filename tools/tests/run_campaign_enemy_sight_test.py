"""Exercise combat visibility misses after the ranked scan has used its trace on another actor."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
enum { COD1_SENTIENT_CAPACITY=4, C1PER14_WORDS=16, COD1_ACTOR_LEASE_ACTOR=2 };
typedef struct {uint32_t epoch,slot,generation;} Ref;
typedef struct {Ref owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {Ref entity;uint64_t serial;unsigned sentientIndex,actorIndex,kind;} cod1ActorLease_t;
typedef struct {uint32_t word[C1PER14_WORDS];} c1per14Row_t;
#define Q_stricmp _stricmp
enum { COD1_DOBJ_MODELS_MAX=8 };
typedef struct {char model[128],tag[128];} cod1DObjModel_t;
typedef struct {unsigned descriptorCount;cod1DObjModel_t descriptors[8];} cod1ActorModelComposition_t;
typedef struct {
 struct {int mounted;} turretMount;
 struct {int present,busy;struct {unsigned skippedCount,modelCount;} summary;} dobj;
 cod1ActorModelComposition_t modelComposition;
 Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
 struct {c1per14Row_t row[COD1_SENTIENT_CAPACITY];} observations;
 uint32_t nativeVisibilityQueriesF0,orientWord130;
 int alive;
 int activation,pathPlanning;
 uint64_t pathGraphReceipt,goalGraphReceipt;
 struct {uint64_t assignment;} goal;
 struct {int active,nextPath;Ref enemy;} combat;
 struct {int source,category;} mapPath;
 struct {uint32_t pathWords[256],cell0774;struct {int cell0120,cell0134,defaultsightlatency;} allocation;} defaults;
 struct {int timer28;} scriptedController;
} cod1ActorRecord_t;
typedef struct {
 int enemyKnown;Ref enemy;struct {unsigned team;} defaults;
 uint64_t nearestGraphReceipt;
 uint32_t observation54;
 unsigned char observation58,observation59;
} cod1SentientRecord_t;
enum {C1PN_ACTOR_ROUTE_EMPTY,C1PN_ACTOR_ROUTE_RETAINED,C1PN_ACTOR_ROUTE_BUILT,C1PN_ACTOR_ROUTE_LINKED_CLEAR};
typedef struct {int action;unsigned startQueries;} C1PNActorRouteResult;
typedef struct {
 struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;} frame;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t sentient;
 int cover,interrupt;
} C1MapPathOperation;
typedef struct {C1MapPathOperation*path;} C1MapPerception;
typedef struct {cod1ActorLease_t observer;int frame,now;uint32_t queries;} C1VisibilityPlan;
typedef struct {
 const cod1ActorLease_t *owner;
 cod1ActorRecord_t *actor;
 const cod1SentientRecord_t *member;
 int now;
 C1MapPathOperation *operation;
} C1MapEngagement;
static struct {int time,framenum;} level;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static C1MapPathOperation op;
static cod1ActorLease_t owner,target;
static int cod1Sight,queries,change,validQuest,alive;
static float answer;
#define G_Printf printf
static int ActorRefEqual(const Ref*x,const Ref*y){return !memcmp(x,y,sizeof(*x));}
/* The actual retirement witness is exercised by the history fixture. */
static int reusedRow;
static int ActorObservationReused(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 return reusedRow&&a==cod1Actors&&t->serial==target.serial&&t->sentientIndex==target.sentientIndex;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !memcmp(l,&owner,sizeof(*l))||(alive&&!memcmp(l,&target,sizeof(*l)));
}
static int SentientLeaseForEntity(const Ref*r,cod1ActorLease_t*t){
 if(!alive||!ActorRefEqual(r,&target.entity))return 0;
 *t=target;return 1;
}
static int ActorMapPathSightSame(const C1MapPathOperation*c){
 return c==&op&&ActorLeaseValid(&c->frame.clock.owner.lease)&&validQuest&&
  !memcmp(&c->actor,cod1Actors,sizeof(c->actor))&&!memcmp(&c->sentient,cod1Sentients,sizeof(c->sentient));
}
static int ActorMapPathPlanning(void*ctx){return ActorMapPathSightSame(ctx);}
static int ActorSpawnSight(const C1VisibilityPlan*p,const cod1ActorLease_t*t,char*err,size_t cap,
                           const C1MapPerception*update){
 cod1ActorRecord_t*a=cod1Actors;
 uint32_t*w=a->observations.row[t->sentientIndex].word;
 assert(!queries&&!cod1Sight&&err&&cap&&update->path==&op&&ActorMapPathSightSame(&op));
 assert(ActorLeaseValid(t)&&ActorRefEqual(&target.entity,&t->entity));
 assert(!memcmp(&p->observer,&owner,sizeof(owner))&&p->frame==level.framenum&&p->now==level.time);
 assert(p->queries==a->nativeVisibilityQueriesF0&&a->observations.row[3].word[2]==(uint32_t)level.time);
 ++queries;
 if(change==1)return 0;
 if(change!=9)++a->nativeVisibilityQueriesF0;
 a->observationTargets[t->sentientIndex]=(Cod1ObservationTarget){t->entity,t->serial};
 w[2]=(uint32_t)p->now;memcpy(w+1,&answer,sizeof(answer));
 if(change==2)validQuest=0;
 if(change==3)alive=0;
 if(change==4)w[2]--;
 if(change==5)a->observationTargets[t->sentientIndex].serial++;
 if(change==6)cod1Sight=1;
 if(change==7)op.sentient.enemy.generation++;
 if(change!=8)op.actor=*a;
 return 1;
}
enum { COD1_ACTOR_LEASE_PLAYER=1, YAW=1 };
typedef struct {float viewangles[3],leanf,height;} playerState_t;
typedef struct {playerState_t ps;} Client;
typedef struct {Client*client;struct {float currentOrigin[3];} r;} gentity_t;
typedef struct {int tick,partial;} C1MapEyeRead;
typedef struct {cod1ActorLease_t lease;int valid,tick,direction;float origin[3],forward[3];} C1ActorEyeCache;
static gentity_t g_entities[600];
static C1ActorEyeCache cod1ActorEyes[4];
static int falling;
static int ActorGoalLease(const Ref*r,cod1ActorLease_t*out){
 return !falling&&target.kind==COD1_ACTOR_LEASE_ACTOR&&SentientLeaseForEntity(r,out);
}
static int ActorMapDeathSightLease(const Ref*r,cod1ActorLease_t*out){
 return falling==1&&target.kind==COD1_ACTOR_LEASE_ACTOR&&SentientLeaseForEntity(r,out);
}
static int priorAge,manual;
static int ActorMapEyeRead(const cod1ActorLease_t*t,int now,C1MapEyeRead*f,int verify){
 assert(now==level.time);
 if(verify&&f->tick!=now-priorAge)return 0;
 f->tick=now-priorAge;
 return !manual&&validQuest&&ActorLeaseValid(t);
}
/* The eye suite checks the real suppressed tree and its revision.
 * Here a manual head cannot satisfy an ordinary pose read. */
static int ActorMapShotTargetRead(const cod1ActorLease_t*t,int now,C1MapEyeRead*f,int verify){
 if(manual){
  if(manual!=1||falling!=1||!validQuest||!ActorLeaseValid(t)||
     now!=level.time||(verify&&f->tick!=now))return 0;
  f->tick=now;return 1;
 }
 return ActorMapEyeRead(t,now,f,verify);
}
static const gentity_t*G_Cod1CompletedLocalPlayer(void){return g_entities;}
static float BG_Cod1LeanEyeHeight(const playerState_t*p){return p->height;}
static int C1TeleportFinite(const float*p){return isfinite(p[0])&&isfinite(p[1])&&isfinite(p[2]);}
typedef Ref GscEntityRef;
typedef struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;} C1MapPoseCall;
enum { GSC_ACTOR_LOOK_SHOOT=9,GSC_ACTOR_LOOK_MELEE=15 };
typedef struct { Ref entity; int now_ms,method; char tag[32]; } GscActorLookRequest;
typedef struct { int tick; } C1ActorPoseRead;
typedef struct {
 cod1ActorLease_t lease;C1MapEyeRead eye;
 const C1ActorPoseRead*poseRead;
 Ref entity;
 int mapEye,now;
 size_t bytes;
 void*mapCommand;
 const void*copy;
 int(*current)(void*);
 void*ctx;
} C1ALCall;
static struct {int busy;void*stage;size_t bytes;} cod1ActorLookOperation;
static int refreshFault,refreshReads;
static int ActorMapPublishCurrent(C1MapPoseCall*p){
 return validQuest&&!cod1ActorLookOperation.busy&&ActorLeaseValid(&p->clock.owner.lease);
}
static int ActorMapLookFrameCurrent(void*ctx){return ctx!=NULL;}
static int ActorLookBeginScope(C1ALCall*c,const Ref*r,int now,const void*input,size_t n,
 const void*copy,int(*current)(void*),void*ctx,void*cmd,int eye){
 assert(!cmd&&eye==5&&current==ActorMapLookFrameCurrent&&current(ctx)&&!cod1ActorLookOperation.busy);
 assert(now==level.time&&n==sizeof(*r)&&!memcmp(input,r,n)&&!memcmp(copy,r,n));
 if(refreshFault==1)return 0;
 *c=(C1ALCall){0};
 c->entity=*r;c->now=now;
 c->eye.tick=now-(refreshFault==2?50:priorAge);c->eye.partial=refreshFault==3;
 c->lease=target;if(refreshFault==4)c->lease.serial++;
 cod1ActorLookOperation.busy=1;return 1;
}
static int ActorLookTagMatrix(C1ALCall*c,const char*tag,float*out){
 assert(cod1ActorLookOperation.busy&&!strcmp(tag,"BIP01 HEAD")&&c->eye.tick==level.time-priorAge);
 assert(!!c->poseRead==!!priorAge);
 if(c->poseRead)assert(c->poseRead->tick==c->eye.tick);
 if(c->current){
  assert(c->current(c->ctx)&&ActorRefEqual(&target.entity,&c->entity));
  assert(!memcmp(&c->lease,&target,sizeof(target))&&c->mapEye==2);
  if(refreshFault==27)g_entities[target.entity.slot].r.currentOrigin[0]++;
  if(refreshFault==28)target.entity.generation++;
  if(refreshFault==29)target.serial++;
   if(refreshFault==30)falling=2; /* Sentient detached during the matrix callback. */
 }
 ++refreshReads;memset(out,0,64);out[0]=1;out[12]=-2169.85f;out[13]=6649.8f;out[14]=58.66f;
 if(refreshFault==5)return 0;
 if(refreshFault==6)out[12]=NAN;
 if(refreshFault==7)out[0]=INFINITY;
 if(refreshFault==8)validQuest=0;
 if(refreshFault==9)alive=0;
 if(refreshFault==10)cod1Sentients[0].enemy.slot++;
 if(refreshFault==11)cod1ActorEyes[target.actorIndex].tick++;
 return 1;
}
static int ActorEyeMatrixOrigin(const float*m,float*p){memcpy(p,m+12,12);return refreshFault!=12;}
static int ActorEyeHeading(const float*m,float*p){memcpy(p,m,12);return refreshFault!=13;}
static int ActorLookFence(void*p){
 C1ALCall*c=p;
 return c&&refreshFault!=14&&(!c->current||c->current(c->ctx));
}
enum {C1_POSE_DEATH_SIGHT=2};
static int ActorPoseReadBeginMode(const Ref*r,int now,C1ActorPoseRead*p,int mode){
 assert(ActorRefEqual(r,&target.entity)&&now==level.time);
 assert(mode==(falling?C1_POSE_DEATH_SIGHT:0));
 if(!priorAge)return 0;
 p->tick=now-priorAge;
 return refreshFault!=1;
}
static int ActorPoseReadBegin(const Ref*r,int now,C1ActorPoseRead*p){
 return ActorPoseReadBeginMode(r,now,p,0);
}
typedef struct {
 cod1ActorLease_t target;
 C1MapEyeRead frame;
 C1ActorEyeCache peer;
 int stamp;
 float origin[3];
} C1ActorFire;
/* notice record */
#define C1MMP14_Vec C1TeleportFinite
/* production */
static C1MapEngagement reset(unsigned team,unsigned index,uint32_t stamp){
 cod1ActorRecord_t*a=cod1Actors;
 float half=.5f;
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));memset(&op,0,sizeof(op));
 level.time=250050;level.framenum=4997;
 owner=(cod1ActorLease_t){{7,562,1},111,0,0,COD1_ACTOR_LEASE_ACTOR};
 target=(cod1ActorLease_t){{7,571,4},222,index,1,COD1_ACTOR_LEASE_ACTOR};
 op.frame.clock.owner.lease=owner;
 cod1Sentients[0].enemyKnown=1;cod1Sentients[0].enemy=target.entity;
 cod1Sentients[0].defaults.team=team;cod1Sentients[index].defaults.team=3-team;
 a->nativeVisibilityQueriesF0=UINT32_MAX;
 a->observations.row[3].word[2]=level.time;a->observations.row[3].word[4]=3234;
 if(stamp){
  a->observationTargets[index]=(Cod1ObservationTarget){target.entity,target.serial};
  a->observations.row[index].word[2]=stamp;
  memcpy(a->observations.row[index].word+1,&half,4);
 }
 op.actor=*a;op.sentient=cod1Sentients[0];
 cod1Sight=change=queries=reusedRow=0;validQuest=alive=1;
 return (C1MapEngagement){&owner,a,cod1Sentients,level.time,&op};
}
static void enemyEyes(void){
 Client player={0};
 float got[3],point[3];
 int count=0;
 for(unsigned i=0;i<4;i++)for(unsigned age=0;age<64;age++){
  C1ActorEyeCache*eye=cod1ActorEyes+i;
  cod1ActorLease_t copy;
  reset(1,1,0);target.actorIndex=i;level.time+=(int)age*50;
  copy=target;eye->lease=copy;eye->valid=eye->direction=1;eye->tick=level.time;
  eye->origin[0]=-1919.625f+age;eye->origin[1]=6087.375f;eye->origin[2]=53.125f;
  assert(ActorMapReacquireEye(&copy,got)&&!memcmp(got,eye->origin,12));
  assert(ActorMapReacquirePoint(&copy,point)&&point[0]==got[0]&&point[1]==got[1]&&point[2]==got[2]-16);
#define DENY_EYE(field,value) do{unsigned char prev[sizeof(field)];memcpy(prev,&field,sizeof(field)); \
 field=(value);got[0]=got[1]=got[2]=11;assert(!ActorMapReacquireEye(&copy,got)); \
 assert(got[0]==11&&got[1]==11&&got[2]==11);memcpy(&field,prev,sizeof(field));++count;}while(0)
  DENY_EYE(eye->tick,level.time-50);DENY_EYE(eye->tick,level.time+50);
  DENY_EYE(eye->valid,0);DENY_EYE(eye->direction,0);
  DENY_EYE(eye->origin[2],NAN);DENY_EYE(eye->origin[1],INFINITY);
  DENY_EYE(eye->lease.entity.generation,5);DENY_EYE(eye->lease.serial,0);
  DENY_EYE(eye->lease.sentientIndex,2);DENY_EYE(copy.actorIndex,4);
  DENY_EYE(copy.serial,1111);DENY_EYE(validQuest,0);DENY_EYE(alive,0);
  DENY_EYE(g_entities[571].client,&player);
#undef DENY_EYE
  falling=manual=1;
  assert(ActorMapReacquireEye(&copy,got)&&!memcmp(got,eye->origin,12));
  assert(ActorMapReacquirePoint(&copy,point)&&point[2]==got[2]-16);
  manual=2;assert(!ActorMapReacquirePoint(&copy,point));
  manual=1;falling=2;assert(!ActorMapReacquirePoint(&copy,point));
  falling=1;eye->tick-=50;assert(!ActorMapReacquirePoint(&copy,point));eye->tick+=50;
  eye->lease.serial++;assert(!ActorMapReacquirePoint(&copy,point));eye->lease.serial--;
  falling=manual=0;
 }
 target=(cod1ActorLease_t){{7,0,1},987,0,0,COD1_ACTOR_LEASE_PLAYER};
 g_entities[0].client=&player;g_entities[0].r.currentOrigin[2]=11;player.ps.height=36;
 assert(ActorMapReacquirePoint(&target,point)&&point[2]==31&&point[1]==0);
 player.ps.leanf=1;assert(ActorMapReacquirePoint(&target,point)&&point[2]<31&&point[1]<-19);
 player.ps.leanf=2;assert(!ActorMapReacquirePoint(&target,point));
 g_entities[0].client=NULL;
 printf("PASS 256 current peer eyes and shot offsets, %d invalid peers, player and lean\n",count);
}
static void refreshEyes(void){
 C1MapPoseCall frame={0};
 C1ActorEyeCache*eye=cod1ActorEyes+1,old;
 int count=0;
 for(unsigned step=0;step<64;step++)for(int j=0;j<=20;j++){
  float point[3];
  reset(1,1,0);level.time+=(int)step*50;frame.clock.owner.lease=owner;
  falling=step&1;priorAge=j==2?0:((step>>1)&3)*50;
  memset(eye,0,sizeof(*eye));eye->lease=target;eye->tick=level.time-50;eye->direction=eye->valid=1;
  refreshFault=j;refreshReads=0;
  if(j==15)eye->tick=level.time+50;
  if(j==16)eye->lease.serial++;
  if(j==17)cod1Sentients[0].enemyKnown=0;
  if(j==18)cod1Sentients[0].enemy.generation++;
  if(j==19)alive=0;
  if(j==20)validQuest=0;
  old=*eye;
  if(j){
   point[0]=point[1]=point[2]=-101.f;
   assert(!ActorMapSearchEye(&frame,&target,point)&&!cod1ActorLookOperation.busy);
   assert(point[0]==-101.f&&point[1]==-101.f&&point[2]==-101.f);
   if(j==11)old.tick++;
   assert(!memcmp(eye,&old,sizeof(old)));++count;continue;
  }
  assert(!ActorMapReacquireEye(&target,point));
  assert(ActorMapSearchEye(&frame,&target,point)&&!cod1ActorLookOperation.busy);
  assert(point[0]==-2169.85f&&point[1]==6649.8f&&point[2]==58.66f);
  assert(ActorMapReacquireEye(&target,point)&&point[0]==-2169.85f&&point[1]==6649.8f&&point[2]==58.66f);
  assert(ActorMapRefreshEnemyHead(&frame,&target)&&refreshReads==1);
  assert(!cod1Sight&&!queries&&cod1Actors->nativeVisibilityQueriesF0==UINT32_MAX);
  memset(eye,0,sizeof(*eye));
  assert(ActorMapSearchEye(&frame,&target,point)&&refreshReads==2);
  assert(ActorMapSearchEye(&frame,&target,point)&&refreshReads==2&&point[2]==58.66f);
  falling=2;old=*eye;
  assert(!ActorMapSearchEye(&frame,&target,point)&&!ActorMapReacquireEye(&target,point));
  assert(!memcmp(&old,eye,sizeof(old)));
 }
 priorAge=falling=0;
 printf("PASS refresh 64 stale and empty target caches, %d invalid frames and mutations\n",count);
}
static void shootBeforeTarget(void){
 int count=0,accepted=0;
 for(int melee=0;melee<2;melee++)
 for(int dead=0;dead<2;dead++)for(int age=0;age<=150;age+=50)
 for(int slot=1;slot<4;slot++)for(int initial=0;initial<2;initial++)
 for(int fault=0;fault<=30;fault++){
  int occupied=0;
  C1ActorFire f={0};
  C1ActorEyeCache*eye=cod1ActorEyes+slot,old;
  C1ActorPoseRead muzzle={-123};
  C1ALCall c={0},before;
  GscActorLookRequest q={0};
  reset(1,1,0);target.actorIndex=slot;
  level.time=200650;falling=dead;priorAge=age;refreshFault=fault;refreshReads=0;
  q.method=melee?GSC_ACTOR_LOOK_MELEE:GSC_ACTOR_LOOK_SHOOT;q.entity=owner.entity;q.now_ms=level.time;
  c.entity=owner.entity;c.lease=owner;c.now=level.time;c.mapEye=2;
  c.copy=&q;c.bytes=sizeof(q);c.poseRead=&muzzle;
  f.target=target;f.stamp=level.time;f.frame.tick=level.time-age;
  f.frame.partial=!age&&initial;
  f.origin[0]=-1839;f.origin[1]=6243;f.origin[2]=16;
  g_entities[target.entity.slot].client=NULL;
  memcpy(g_entities[target.entity.slot].r.currentOrigin,f.origin,12);
  memset(eye,0,sizeof(*eye));eye->valid=eye->direction=initial;eye->lease=target;
  eye->tick=level.time-50;eye->origin[0]=777;
  cod1ActorLookOperation.busy=1;
  switch(fault){
   case 1:if(!age)continue;break;
   case 2:c.mapEye=1;break;
   case 3:q.method=2;break;
   case 4:q.tag[0]='x';break;
   case 15:eye->valid=1;eye->tick=level.time+50;break;
   case 16:eye->valid=1;eye->lease.serial++;break;
   case 17:cod1Sentients[0].enemyKnown=0;break;
   case 18:cod1Sentients[0].enemy.generation++;break;
   case 19:alive=0;break;
   case 20:validQuest=0;break;
   case 21:cod1ActorLookOperation.stage=&occupied;break;
   case 22:f.frame.tick--;break;
   case 23:c.mapCommand=&occupied;break;
   case 24:q.entity.generation++;break;
   case 25:q.now_ms--;break;
   case 26:c.lease.sentientIndex=target.sentientIndex;break;
  }
  old=*eye;before=c;
  if(melee&&fault==22)continue; /* The melee helper acquires its own frame. */
  if(fault){
   if(melee){
    C1ActorEyeCache untouched={0};
    assert(!ActorMeleePeerEye(&c,&f.target,&untouched)&&!untouched.valid);
   }else assert(!ActorFirePeerEye(&c,&f));
   if(fault==11)old.tick++;
   assert(!memcmp(&old,eye,sizeof(old)));++count;
  }else{
   if(melee){
    assert(ActorMeleePeerEye(&c,&f.target,&f.peer)&&!memcmp(eye,&f.peer,sizeof(*eye)));
    assert(ActorMeleePeerEye(&c,&f.target,&f.peer)&&refreshReads==1);
   }else assert(ActorFirePeerEye(&c,&f)&&ActorFirePeerCurrent(&f));
   assert(eye->tick==level.time&&eye->origin[0]==-2169.85f&&eye->origin[2]==58.66f);
   assert(ActorFirePeerEye(&c,&f)&&refreshReads==1);
   falling=2;
   assert(!ActorFirePeerCurrent(&f)&&!ActorFirePeerEye(&c,&f));
   if(melee){
    C1ActorEyeCache unchanged={0};
    assert(!ActorMeleePeerEye(&c,&f.target,&unchanged)&&!unchanged.valid);
   }
   ++accepted;
  }
  assert(cod1ActorLookOperation.busy&&!cod1ActorLookOperation.bytes);
  assert(cod1ActorLookOperation.stage==(fault==21?&occupied:NULL));
  cod1ActorLookOperation.stage=NULL;
  assert(!memcmp(&c,&before,sizeof(c))&&muzzle.tick==-123);
 }
 cod1ActorLookOperation.busy=0;priorAge=refreshFault=falling=0;
  assert(accepted==96);
 puts("PASS active and attached death targets, old and new clocks, cache invalid after detach");
 printf("PASS %d shot and melee head refreshes before or during target turn, cache hits, %d rejected changes\n",accepted,count);
}
static void peerShot(void){
 int count=0;
 for(unsigned i=0;i<4;i++)for(unsigned step=0;step<64;step++){
  C1ActorFire f={0};
  Client pc={0};
  C1ActorEyeCache*eye=cod1ActorEyes+i;
  gentity_t*t;
  reset(1,1,0);target.actorIndex=i;level.time+=step*50;
  t=g_entities+target.entity.slot;
  t->client=0;t->r.currentOrigin[0]=step+.25f;
  memset(eye,0,sizeof(*eye));eye->lease=target;eye->tick=level.time;
  eye->valid=eye->direction=1;eye->origin[2]=49.5f;
  f.target=target;f.peer=*eye;f.stamp=f.frame.tick=level.time;
  memcpy(f.origin,t->r.currentOrigin,12);
  assert(ActorFirePeerCurrent(&f));
#define SHOT_DENY(item,value) do{item=value;assert(!ActorFirePeerCurrent(&f));count++;}while(0)
  SHOT_DENY(f.stamp,level.time-50);f.stamp=level.time;
  SHOT_DENY(f.frame.tick,level.time-50);f.frame.tick=level.time;
  SHOT_DENY(f.target.serial,0);f.target=target;
  SHOT_DENY(f.target.entity.generation,5);f.target=target;
  SHOT_DENY(f.target.kind,COD1_ACTOR_LEASE_PLAYER);f.target=target;
  SHOT_DENY(t->client,&pc);t->client=0;
  SHOT_DENY(f.origin[0],0);f.origin[0]=t->r.currentOrigin[0];
  SHOT_DENY(eye->origin[2],49.75f);*eye=f.peer;
  SHOT_DENY(validQuest,0);validQuest=1;
  C1ActorEyeCache saved=*eye;
  SHOT_DENY(eye->tick=f.peer.tick,level.time-50);*eye=f.peer=saved;
  SHOT_DENY(eye->direction=f.peer.direction,0);*eye=f.peer=saved;
  SHOT_DENY(eye->valid=f.peer.valid,0);*eye=f.peer=saved;
  SHOT_DENY(eye->lease.serial=f.peer.lease.serial,123);*eye=f.peer=saved;
  SHOT_DENY(eye->origin[1]=f.peer.origin[1],NAN);*eye=f.peer=saved;
#undef SHOT_DENY
  assert(ActorFirePeerCurrent(&f));
 }
 assert(count==3584);puts("PASS 256 current actor shots and 3584 rejected changes");
}
static void noticed(void){
 const int actions[]={0,100,101,200,202,210,211,214,215,500};
 const float sight[]={0,.001f,.25f,.5f,1.f};
 int count=0;
 for(unsigned team=1;team<3;team++)for(unsigned age=0;age<=500;age+=50)
 for(unsigned i=0;i<10;i++)for(unsigned j=0;j<5;j++){
  C1MapNotice v,before;
  cod1ActorRecord_t*a=cod1Actors;
  reset(team,1,250050-age);a->alive=1;a->mapPath.source=1;
  a->defaults.allocation.cell0120=4;a->scriptedController.timer28=actions[i];
  memcpy(a->observations.row[1].word+1,sight+j,4);
  g_entities[target.entity.slot].r.currentOrigin[1]=1700;
  assert(ActorMapNoticeRead(&owner,a,level.time,&v));
  assert(v.target.serial==target.serial&&v.enemy[1]==1700&&v.action==actions[i]&&v.team==team);
  assert(v.stamp==250050-age&&v.visibility==sight[j]&&v.face==(team==1||actions[i]==211||sight[j]>0));
  before=v;
  assert(ActorMapNoticeRead(&owner,a,level.time,&v)&&!memcmp(&v,&before,sizeof(v)));
#define DENY_NOTICE(edit,restore) do{edit;assert(!ActorMapNoticeRead(&owner,a,level.time,&v)); \
  assert(!memcmp(&v,&before,sizeof(v)));restore;}while(0)
  DENY_NOTICE(a->alive=0,a->alive=1);
  DENY_NOTICE(a->combat.active=1,a->combat.active=0);
  DENY_NOTICE(a->mapPath.source=2,a->mapPath.source=1);
  DENY_NOTICE(a->defaults.allocation.cell0120=3,a->defaults.allocation.cell0120=4);
  DENY_NOTICE(a->defaults.allocation.cell0134=1,a->defaults.allocation.cell0134=0);
  DENY_NOTICE(a->observations.row[1].word[2]=level.time-1001,a->observations.row[1].word[2]=v.stamp);
  DENY_NOTICE(a->observationTargets[1].serial++,a->observationTargets[1].serial--);
  DENY_NOTICE(cod1Sentients[1].defaults.team=team,cod1Sentients[1].defaults.team=3-team);
  DENY_NOTICE(cod1Sentients[0].enemy.generation++,cod1Sentients[0].enemy.generation--);
  DENY_NOTICE(alive=0,alive=1);
  DENY_NOTICE(g_entities[target.entity.slot].r.currentOrigin[1]=INFINITY,g_entities[target.entity.slot].r.currentOrigin[1]=1700);
  assert(ActorMapNoticeRead(&owner,a,level.time,&v)&&!memcmp(&v,&before,sizeof(v)));
  assert(!queries&&!cod1Sight);++count;
 }
 printf("PASS %d stationary enemy selections, both teams, 10 actions and %d rejections\n",count,count*11);
}
static void hiddenHeading(void){
 int count=0;
 for(unsigned age=501;age<=1000;++age)for(int source=1;source<=3;++source){
  C1MapNotice v,before;
  cod1ActorRecord_t*a=reset(2,1,250050-age).actor;
  const float half=.5f;
  a->alive=1;a->mapPath.source=source;a->mapPath.category=source==1?7:1;
  a->defaults.allocation.cell0120=4;a->scriptedController.timer28=500;
  a->observations.row[1].word[1]=0;
  assert(ActorMapNoticeRead(&owner,a,level.time,&v));
  assert(v.target.serial==target.serial&&v.stamp==250050-age&&v.action==500);
  assert(!v.face&&!v.visibility&&v.team==2);
  before=v;
  DENY_NOTICE(a->scriptedController.timer28=211,a->scriptedController.timer28=500);
  DENY_NOTICE((cod1Sentients[0].defaults.team=1,cod1Sentients[1].defaults.team=2),
              (cod1Sentients[0].defaults.team=2,cod1Sentients[1].defaults.team=1));
  DENY_NOTICE(memcpy(a->observations.row[1].word+1,&half,4),a->observations.row[1].word[1]=0);
  DENY_NOTICE(a->observations.row[1].word[2]=level.time-1001,a->observations.row[1].word[2]=v.stamp);
  assert(ActorMapNoticeRead(&owner,a,level.time,&v)&&!memcmp(&v,&before,sizeof(v)));
  assert(!queries&&!cod1Sight);++count;
 }
#undef DENY_NOTICE
 printf("PASS %d retained hidden route headings and %d direct or stale rejections\n",count,count*4);
 for(int source=2;source<=3;++source)for(int category=1;category<=7;category+=6)
 for(int age=0;age<=501;++age){
  C1MapNotice v={0};
  cod1ActorRecord_t*a=reset(2,1,250050-age).actor;
  const float seen=.75f;
  a->alive=1;a->mapPath.source=source;a->mapPath.category=category;
  a->defaults.allocation.cell0120=4;a->scriptedController.timer28=500;
  a->observations.row[1].word[0]=1;
  memcpy(a->observations.row[1].word+1,&seen,4);
  assert(ActorMapNoticeRead(&owner,a,level.time,&v)==(age<=500));
  if(age<=500)assert(v.face&&v.visibility==seen&&v.target.serial==target.serial);
  ++a->observationTargets[1].serial;
  assert(!ActorMapNoticeRead(&owner,a,level.time,&v));
  assert(!queries&&!cod1Sight);
 }
 puts("PASS 2008 visible walk/run observations with expiry and target changes");
}
static void firstTeamTravel(void){
 int count=0;
 for(int source=2;source<=3;++source)for(int category=1;category<=7;category+=6)
 for(unsigned age=0;age<=501;++age)for(int visible=0;visible<=1;++visible){
  C1MapNotice v={0},before;
  cod1ActorRecord_t*a=reset(1,1,250050-age).actor;
  const float sight=visible?.75f:0;
  a->alive=1;a->mapPath.source=source;a->mapPath.category=category;
  a->defaults.allocation.cell0120=4;a->scriptedController.timer28=500;
  a->observations.row[1].word[0]=visible;
  memcpy(a->observations.row[1].word+1,&sight,4);
  assert(ActorMapNoticeRead(&owner,a,level.time,&v)==(age<=500));
  if(age>500)continue;
  assert(v.face&&v.team==1&&v.visibility==sight&&v.stamp==250050-age);
  assert(v.target.serial==target.serial&&v.action==500);
  before=v;
#define BAD_TRAVEL(edit,restore) do{edit;assert(!ActorMapNoticeRead(&owner,a,level.time,&v)); \
  assert(!memcmp(&v,&before,sizeof(v)));restore;}while(0)
  BAD_TRAVEL(a->mapPath.category=2,a->mapPath.category=category);
  BAD_TRAVEL(a->mapPath.source=4,a->mapPath.source=source);
  BAD_TRAVEL(a->combat.active=1,a->combat.active=0);
  BAD_TRAVEL(a->defaults.allocation.cell0134=1,a->defaults.allocation.cell0134=0);
  BAD_TRAVEL(++a->observationTargets[1].serial,--a->observationTargets[1].serial);
  BAD_TRAVEL(++cod1Sentients[0].enemy.generation,--cod1Sentients[0].enemy.generation);
  BAD_TRAVEL(cod1Sentients[1].defaults.team=1,cod1Sentients[1].defaults.team=2);
  BAD_TRAVEL(a->observations.row[1].word[2]=level.time+1,a->observations.row[1].word[2]=v.stamp);
#undef BAD_TRAVEL
  assert(ActorMapNoticeRead(&owner,a,level.time,&v)&&!memcmp(&v,&before,sizeof(v)));
  assert(!queries&&!cod1Sight);++count;
 }
 assert(count==4008);puts("PASS 4008 recent team-one travel observations, including zero visibility");
}
static void goalCombat(void){
 const int age[]={0,1,249,250,251,500,700,4000};
 const float values[]={0,.01f,.75f,1};
 int count=0,routes=0;
 for(unsigned team=1;team<=2;++team)for(int j=0;j<8;++j)
 for(int k=0;k<4;++k)for(int passed=0;passed<2;++passed)for(int future=0;future<2;++future){
  C1MapEngagement c=reset(team,1,250050-age[j]);
  cod1ActorRecord_t*a=c.actor;
  uint32_t*w=a->observations.row[1].word;
  int enter=-1,ask=team==2&&age[j]>250;
  a->alive=1;a->defaults.allocation.cell0120=4;a->defaults.allocation.defaultsightlatency=250;
  a->scriptedController.timer28=500;
  w[0]=passed;memcpy(w+1,values+k,4);w[7]=future?INT_MAX:level.time;
  answer=values[k^1];op.actor=*a;
  assert(ActorMapGoalCombat(&c,&enter)&&enter==(team==1||(ask?answer:values[k])>0));
  assert(queries==ask&&ActorMapPathPlanning(&op)&&!a->combat.active);
  assert(ActorRefEqual(&target.entity,&c.member->enemy)&&w[7]==(future?INT_MAX:level.time));
  assert(ActorMapGoalCombat(&c,&enter)&&queries==ask);
  if(!enter){
   for(int source=2;source<=3;++source)for(int category=1;category<=7;category+=6){
    C1MapNotice v={0};
    a->mapPath.source=source;a->mapPath.category=category;
    assert(ActorMapNoticeRead(&owner,a,level.time,&v)&&!v.face&&v.team==2&&!v.visibility);
    assert(v.target.serial==target.serial&&v.action==500);
    ++a->observationTargets[1].serial;
    assert(!ActorMapNoticeRead(&owner,a,level.time,&v));--a->observationTargets[1].serial;
    ++routes;
   }
  }
  ++count;
 }
 for(int j=0;j<10;j++){
  C1MapEngagement c=reset(2,1,249650);int enter=-1;
  c.actor->defaults.allocation.defaultsightlatency=250;
  if(j==0)c.actor->combat.active=1;
  if(j==1)cod1Sentients[0].enemyKnown=0;
  if(j==2)cod1Sentients[0].enemy.epoch=0;
  if(j==3)cod1Sentients[0].defaults.team=3;
  if(j==4)cod1Sentients[1].defaults.team=2;
  if(j==5)cod1Sentients[0].enemy.generation++;
  op.actor=*c.actor;op.sentient=cod1Sentients[0];
  if(j==6)++op.actor.activation;
  if(j==7)alive=0;
  if(j==8)change=1;
  if(j==9)change=2;
  assert(!ActorMapGoalCombat(&c,&enter)&&enter==-1&&queries==(j>=8));
 }
 for(int player=0;player<=1;player++)for(int j=0;j<11;j++){
  C1MapEngagement c=reset(player?1:2,1,249650);int enter=-1;C1MapNotice notice;
  cod1Sentients[0].defaults.team=3;
  if(player){
   target.kind=COD1_ACTOR_LEASE_PLAYER;target.entity.slot=0;
   cod1Sentients[0].enemy=target.entity;
   c.actor->observationTargets[1].owner=target.entity;
  }
  c.actor->alive=1;c.actor->goal.assignment=1;c.actor->goalGraphReceipt=9;
  c.actor->defaults.allocation.cell0120=4;c.actor->mapPath.category=1;
  c.actor->mapPath.source=2;c.actor->scriptedController.timer28=500;
  memset(&c.actor->observations,0,sizeof(c.actor->observations));
  if(j==1)c.actor->alive=0;
  if(j==2)c.actor->goal.assignment=0;
  if(j==3)c.actor->goalGraphReceipt=0;
  if(j==4)cod1Sentients[0].enemy.generation++;
  if(j==5)target.sentientIndex=owner.sentientIndex;
  if(j==6)target.kind=player?0:COD1_ACTOR_LEASE_PLAYER;
  if(j==7)alive=0;
  if(j==8)c.actor->combat.active=1;
  if(j==9)c.actor->observationTargets[1].serial++;
  if(j==10)c.actor->observationTargets[1].owner.generation++;
  op.actor=*c.actor;op.sentient=cod1Sentients[0];
  assert(ActorMapGoalCombat(&c,&enter)==(j==0)&&enter==(j?-1:0));
  assert(ActorMapNoticeRead(&owner,c.actor,level.time,&notice)==(j==0));
  if(!j)assert(notice.team==3&&!notice.face&&!notice.visibility&&!notice.stamp&&notice.target.serial==target.serial);
  assert(!queries&&!memcmp(&op.sentient,cod1Sentients,sizeof(op.sentient))&&
     !memcmp(&op.actor,c.actor,sizeof(op.actor)));
 }
 assert(count==256&&routes==128);
 printf("PASS %d script goal decisions, %d hidden route headings and 10 rejected transitions\n",count,routes);
}
static void deadline(void){
 int count=0,negative=0;
 for(unsigned team=1;team<=2;team++)for(int variant=0;variant<2;variant++){
  for(int age=0;age<=2050;age+=50){
   const int now=208450;
   C1MapEngagement c=reset(team,1,now-age);
   cod1ActorRecord_t*a=c.actor;
   cod1ActorLease_t result;
   float out=-1.f;
   level.time=c.now=now;
   a->observations.row[3].word[2]=now;
   a->combat.active=1;a->combat.nextPath=now-1;a->scriptedController.timer28=203;
   a->activation=variant?now:now-50;
   op.actor=*a;answer=0;
   assert(ActorMapCombatTarget(&c,2000,&result,&out));
   assert(ActorMapCombatNextPath(&c,1)==0&&a->combat.nextPath==now-1);
   assert(ActorMapCombatNextPath(&c,0)==1&&a->combat.nextPath==now+(variant?50:2999));
   assert(!ActorMapCombatNextPath(&c,0)&&ActorMapPathSightSame(&op));
   assert(ActorMapCombatTarget(&c,250,&result,&out));
   assert(queries==(age>250)&&out==(age>250?0:.5f));
   assert(ActorMapPathSightSame(&op));++count;
  }
 }
 for(int action=0;action<4;++action)for(unsigned nearest=0;nearest<2;++nearest){
  for(int fault=0;fault<=9;++fault){
   C1MapEngagement c=reset(1,1,249750);
   cod1ActorRecord_t*a=c.actor;
   C1PNActorRouteResult r={action,nearest};
   cod1ActorLease_t result;
   float out;
   assert(ActorMapCombatNextPath(&c,0)==1);
   op.actor.pathPlanning=1;
   if(action!=C1PN_ACTOR_ROUTE_RETAINED){
    a->defaults.pathWords[57]=35;a->defaults.cell0774=112;
    a->pathGraphReceipt=action==C1PN_ACTOR_ROUTE_BUILT?48:0;
   }
   if(nearest){
    cod1Sentients[0].nearestGraphReceipt=48;cod1Sentients[0].observation54=38;
    cod1Sentients[0].observation58=cod1Sentients[0].observation59=1;
   }
   switch(fault){
   case 1: a->nativeVisibilityQueriesF0=22;break;
   case 2: ++cod1Sentients[0].enemy.generation;break;
   case 3: ++a->combat.nextPath;break;
   case 4: ++a->scriptedController.timer28;break;
   case 5: op.actor.pathPlanning=0;break;
   case 6: a->pathPlanning=1;break;
   case 7: validQuest=0;break;
   case 8: if(nearest)continue;++cod1Sentients[0].observation58;break;
   case 9: if(action!=C1PN_ACTOR_ROUTE_RETAINED)continue;++a->defaults.cell0774;break;
   }
   assert(ActorMapCombatPathDone(&c,&r)==!fault);
   if(fault){++negative;assert(!queries);continue;}
   assert(ActorMapCombatTarget(&c,250,&result,&out)&&queries==1);
   assert(ActorMapPathSightSame(&op));++count;
  }
 }
 C1MapEngagement c=reset(1,1,0);
 c.actor->combat.nextPath=c.now;op.actor=*c.actor;
 assert(!ActorMapCombatNextPath(&c,0));
 c.now=INT_MAX-2998;assert(ActorMapCombatNextPath(&c,0)==-1);
 c.now=level.time+1;assert(ActorMapCombatNextPath(&c,-1)==-1);
 ++op.sentient.enemy.generation;
 assert(ActorMapCombatNextPath(&c,0)==-1&&c.actor->combat.nextPath==level.time);
 printf("PASS %d deadline and path publications before short sight, %d rejected changes\n",count,negative);
}
static void emptyHands(void){
 cod1ActorRecord_t a={0};
 a.alive=a.dobj.present=1;
 a.modelComposition.descriptorCount=a.dobj.summary.modelCount=2;
 strcpy(a.modelComposition.descriptors[0].model,"xmodel/body");
 strcpy(a.modelComposition.descriptors[1].model,"xmodel/gear");
 assert(ActorMapEmptyHands(&a));
 strcpy(a.modelComposition.descriptors[1].tag,"TAG_WEAPON_RIGHT");assert(!ActorMapEmptyHands(&a));
 strcpy(a.modelComposition.descriptors[1].tag,"tag_weapon_left");assert(!ActorMapEmptyHands(&a));
 a.modelComposition.descriptors[1].tag[0]=0;
 a.dobj.busy=1;assert(!ActorMapEmptyHands(&a));a.dobj.busy=0;
 a.turretMount.mounted=1;assert(!ActorMapEmptyHands(&a));a.turretMount.mounted=0;
 a.dobj.summary.skippedCount=1;assert(!ActorMapEmptyHands(&a));a.dobj.summary.skippedCount=0;
 a.dobj.summary.modelCount=1;assert(!ActorMapEmptyHands(&a));
}
int main(void){
 emptyHands();
 goalCombat();
 deadline();
 noticed();hiddenHeading();firstTeamTravel();
 peerShot();
 shootBeforeTarget();
 refreshEyes();
 enemyEyes();
 int total=0,bad=0,travel=0;
 int ages[]={-1,0,1,249,250,251,1999,2000,2001,250050};
 int duration[]={0,250,2000};
 float values[]={0,.25f,.7f,1};
 for(unsigned team=1;team<=2;team++)for(unsigned j=1;j<=2;j++){
  cod1ActorLease_t result;
  C1MapEngagement c;
  float out;
  for(unsigned k=0;k<10;k++)for(int l=0;l<3;l++)for(int m=0;m<4;m++){
   int age=ages[k],latency=duration[l],ask=age>latency;
   c=reset(team,j,250050-age);answer=values[m];out=-1;
   assert(ActorMapCombatTarget(&c,latency,&result,&out)==(age>=0));
   assert(queries==ask&&out==(age<0?-1:ask?answer:.5f));
   assert(c.actor->nativeVisibilityQueriesF0==(ask?0:UINT32_MAX));
   assert(c.actor->observations.row[3].word[4]==3234);
   if(ask){
    assert(ActorMapCombatTarget(&c,latency,&result,&out)&&out==answer&&queries==1);
    assert(result.serial==target.serial&&ActorRefEqual(&result.entity,&target.entity));
   }
   ++total;
  }
  /* The 214/215 route can outlive the one-second heading sample.
   * Read the target before movement changes the controller selection.
   * Neither the broad decision nor a repeated heading read retraces. */
  for(int age=950;age<=2050;age+=50)for(int mode=0;mode<=3;mode++)for(int k=0;k<4;k++){
   c=reset(team,j,250050-age);answer=values[k];out=-1;
   c.actor->defaults.allocation.cell0134=mode;op.actor=*c.actor;
   assert(ActorMapCombatTarget(&c,2000,&result,&out));
   assert(queries==(age>2000)&&out==(age>2000?answer:.5f));
   assert(ActorMapCombatTravelSight(&c,&result)&&ActorMapCombatTravelSight(&c,&result));
   int fresh=team==2&&!mode,expected=age>(fresh?1000:2000);
   assert(queries==expected&&ActorMapPathSightSame(&op));
   assert(ActorMapSightFraction(c.actor,&result,c.now,fresh?1000:2000,&out));
   assert(out==(expected?answer:.5f)&&c.actor->observations.row[3].word[4]==3234);
   ++travel;
  }
  if(team==2){
   for(int fault=0;fault<=10;fault++){
    c=reset(team,j,250050-1050);answer=.25f;
    c.actor->combat.active=1;c.actor->combat.enemy=target.entity;
    c.actor->defaults.allocation.cell0120=4;c.actor->scriptedController.timer28=215;
    switch(fault){
    case 1:c.actor->combat.active=0;break;
    case 2:c.actor->defaults.allocation.cell0120=2;break;
    case 3:c.actor->defaults.allocation.cell0134=3;break;
    case 4:c.actor->scriptedController.timer28=211;break;
    case 5:cod1Sentients[0].enemy=(Ref){0};c.actor->combat.enemy=(Ref){0};break;
    case 6:++c.actor->combat.enemy.generation;break;
    case 7:cod1Sentients[0].enemyKnown=0;break;
    case 8:alive=0;break;
    case 9:change=3;break;
    case 10:change=8;break;
    }
    op.actor=*c.actor;op.sentient=cod1Sentients[0];
    assert(ActorMapRetainedHeadingSight(&c)==(fault<6));
    assert(queries==(!fault||fault>=9));
    if(!fault)assert(ActorMapRetainedHeadingSight(&c)&&queries==1&&
       ActorMapSightFraction(c.actor,&target,c.now,1000,&out)&&out==answer);
   }
   for(int fault=1;fault<=8;fault++){
    c=reset(team,j,250050-1050);answer=.25f;
    assert(ActorMapCombatTarget(&c,2000,&result,&out)&&!queries);
    change=fault;
    assert(!ActorMapCombatTravelSight(&c,&result)&&queries==1);
   }
   c=reset(team,j,250050-1050);result=target;++result.serial;
   assert(!ActorMapCombatTravelSight(&c,&result)&&!queries);
   result=target;++result.entity.generation;
   assert(!ActorMapCombatTravelSight(&c,&result)&&!queries);
   result=target;++op.sentient.enemy.generation;
   assert(!ActorMapCombatTravelSight(&c,&result)&&!queries);
  }
  /* A general threat decision and a search action can have different
   * latency budgets on one tick. Only a genuinely expired row may trace. */
  for(int age=0;age<=2050;age+=50)for(int m=0;m<4;m++){
   cod1ActorLease_t first;
   c=reset(team,j,250050-age);answer=values[m];out=-1;
   assert(ActorMapCombatTarget(&c,2000,&first,&out));
   assert(queries==(age>2000)&&out==(age>2000?answer:.5f));
   out=-1;
   assert(ActorMapCombatTarget(&c,250,&result,&out));
   assert(ActorRefEqual(&first.entity,&result.entity)&&first.serial==result.serial);
   assert(queries==(age>250)&&out==(age>250?answer:.5f));
   assert(c.actor->observations.row[3].word[4]==3234);
  }
  for(int age=0;age<=2000;age+=50){
   c=reset(team,j,250050-age);answer=.25f;out=-1;
   memset(c.actor->observationTargets+j,0,sizeof(c.actor->observationTargets[j]));
   op.actor=*c.actor;
   assert(!ActorMapCombatTarget(&c,2000,&result,&out)&&!queries&&out==-1);
   reusedRow=1;
   assert(ActorMapCombatTarget(&c,2000,&result,&out)&&out==answer&&queries==1);
   assert(c.actor->observationTargets[j].serial==target.serial);
   assert(ActorMapCombatTarget(&c,2000,&result,&out)&&out==answer&&queries==1);
  }
  for(int i=1;i<=9;i++){
   c=reset(team,j,0);answer=0;out=-1;change=i;
   assert(ActorMapCombatTarget(&c,250,&result,&out)==(i==9));
   assert(queries==1&&out==(i==9?0:-1));
   if(i==9)assert(c.actor->nativeVisibilityQueriesF0==UINT32_MAX);
   else ++bad;
  }
#define DENY(expr) do{c=reset(team,j,0);out=-1;expr;assert(!ActorMapCombatTarget(&c,250,&result,&out)); \
 assert(!queries&&out==-1);++bad;}while(0)
  DENY(op.cover=1);DENY(op.interrupt=1);DENY(c.now++);DENY(cod1Sight=1);
  DENY(op.frame.clock.owner.lease.entity.generation++);
  DENY(validQuest=0);DENY(alive=0);DENY(op.sentient.enemy.generation++);
  DENY(c.actor->observationTargets[j].serial=99;op.actor=*c.actor);
  DENY(c.actor->observationTargets[j].owner=target.entity;op.actor=*c.actor);
  DENY(c.actor->observations.row[j].word[4]=1;op.actor=*c.actor);
  DENY(c.actor->observationTargets[j].owner=target.entity;c.actor->observationTargets[j].serial=target.serial;
       c.actor->observations.row[j].word[1]=0x7fc00000;op.actor=*c.actor);
  if(team==2){DENY(cod1Sentients[j].defaults.team=2);DENY(target.kind=1);}
#undef DENY
 }
 assert(travel==1472);
 printf("PASS %d route and heading sight checks, stale targets and interrupted refresh\n",travel);
 printf("PASS %d combat sight cases, %d refusals, empty and expired rows, reuse, trace wrap and no trace\n",total,bad);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    combat = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    binding = (GAME / "gsc_host/g_cod1_actor_observation.inc").read_text(encoding="utf-8")
    sight = (ROOT / "src/game/gsc_host/g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    eyes = (GAME / "gsc_host/g_cod1_actor_look_host.inc").read_text(encoding="utf-8")
    spawn = (ROOT / "src/game/gsc_host/g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    shoot = (GAME / "gsc_host/g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    search = (ROOT / "src/game/gsc_host/g_cod1_actor_reacquire.inc").read_text(encoding="utf-8")
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    notice = step[step.index("typedef struct C1MapNotice {"):step.index("} C1MapNotice;") + len("} C1MapNotice;")]
    code = []
    for source, name in [(binding, "ActorVisibilityBinding"), (combat, "ActorMapSightFraction"),
                         (sight, "ActorMapEnemySight"), (combat, "ActorMapCombatTarget"),
                         (combat, "ActorMapCombatTravelSight"), (combat, "ActorMapRetainedHeadingSight"),
                         (combat, "ActorMapGoalCombat"),
                         (combat, "ActorMapCombatNextPath"), (combat, "ActorMapCombatPathDone"),
                         (eyes, "ActorMapOpponentLease"), (eyes, "ActorMapOpponentPrior"),
                         (spawn, "ActorSightPlayer"), (eyes, "ActorMapReacquireEye"),
                         (eyes, "ActorMapReacquirePoint"), (eyes, "ActorMapEmptyHands"), (eyes, "ActorMapRefreshEnemyHead"),
                         (shoot, "ActorFirePeerBound"), (shoot, "ActorFirePeerCurrent"), (search, "ActorMapSearchEye"),
                         (step, "ActorMapNoticeRead")]:
        start = source.index("static int " + name + "(")
        code.append(source[start:source.index("\n}", start) + 2])
    code.append(shoot[shoot.index("typedef struct {\n C1ALCall*shooter;"):shoot.index("static int ActorFireTargetCurrent(")])
    action = (ROOT / "src/game/gsc_host/g_cod1_actor_action.inc").read_text(encoding="utf-8")
    code.append(action[action.index("static int ActorMeleePeerEye("):action.index("static int ActorMelee(")])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(CHECK.replace("/* notice record */", notice).replace("/* production */", "\n".join(code)), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
