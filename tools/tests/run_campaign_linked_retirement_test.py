"""Exercise the GAME lifetime of an actor animated relative to another entity."""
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
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <math.h>
#include "bg_cod1_path_follow.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "bg_cod1_entity_link_math.h"
#include "bg_cod1_scripted_link.h"
enum {COD1_ACTOR_CAPACITY=2,GSC_ENTITY_LINK_ATTACH=2,GSC_ENTITY_UNLINK=3,C1GA_COUNT=12};
static struct {int framenum,time,previousTime,spawning,restarted;} level={15,750,700};
static struct {int integer;} g_debugMove;
#define G_Printf(...) ((void)0)
enum {MAX_GENTITIES=32,FRESH_LINK_ATTACHED=2,FRESH_LINK_UNATTACHED=1,FRESH_PREFIX_UNUSED=0,
      FRESH_AUX_OWNED=2,FRESH_AUX_EMPTY=1,FRESH_PREFIX_QUEUE_COMMITTED=1};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned actorIndex;uint64_t serial;unsigned sentientIndex;} cod1ActorLease_t;
typedef struct {
 GscEntityRef child;int operation,now_ms;GscEntityRef parent;int explicit_offsets;char tag[16];
 int argc;float origin[3],angles[3];
} GscEntityLinkRequest;
typedef struct {
 uint64_t epoch,receipt,transaction;unsigned row;GscEntityRef entity;cod1ActorLease_t lease;
 GscEntityRef occupiedGun;
 uint64_t scriptedSelection,scriptedAuxRevision,preparedFrame,preparedIdentity;
} cod1ActorDeleteReceipt_t;
typedef struct {
 int (*candidate)(const GscEntityRef*,cod1ActorLease_t*);
 int (*admit)(const GscEntityRef*,const cod1ActorLease_t*,cod1ActorDeleteReceipt_t*);
 int (*notified)(const cod1ActorDeleteReceipt_t*);
 int (*current)(const cod1ActorDeleteReceipt_t*);
 int (*commit)(const cod1ActorDeleteReceipt_t*);
 void (*fail)(const cod1ActorDeleteReceipt_t*);
} cod1ActorDeleteOwnerHooks_t;
typedef struct {GscEntityRef owner,parent;uint32_t next;int named;uint64_t actorSerial,actorBinding;float local[12];} C1EntityLink;
typedef struct {int model;} C1LinkTag;
typedef struct {uint64_t actorSerial,revision;int prefix,record,link;} cod1ActorScriptedAux_t;
typedef struct {int cursor,descendant;unsigned token;} Flag;
typedef struct {float goalWeight,rate;} Node;
typedef struct {uint64_t generation,registrationGeneration;Node server;Flag flag;} c1XAnimRow_t;
typedef struct {
 uint64_t ownerIdentity,serial,generation[C1GA_COUNT];
 Flag flags[C1GA_COUNT];int pending[C1GA_COUNT],pendingTick[C1GA_COUNT],nameCount;
} Notes;
typedef struct {
 uint64_t runtime,catalog;int used;Node*nodes;Notes*notify;cod1ActorLease_t lease;
 uint64_t revision;char (*names)[64];
} C1GARecord;
typedef struct {uint64_t revision;} c1XAnimTree_t;
static Notes notes={28};
static Node nodes[C1GA_COUNT];
static char names[C1GA_COUNT][64];
static struct {unsigned children;} cod1GenericDefinitions[C1GA_COUNT];
static c1XAnimRow_t row;
static c1XAnimTree_t tree={6};
static struct {unsigned order[C1GA_COUNT];} cod1GenericSourceOrder;
@RECORD@
typedef struct {int invalid,currentSource,entered,initialized,initTask,force250,resumed4,nativeClass268,timer28;
 int timer2c,timer34,base_entered_ms;
 uint64_t actorSerial,selectionSerial,runtime,catalog,lastSelectionFrame;} cod1ActorScriptedController_t;
typedef struct {
 int alive,pathPlanning,stationaryGoal,modelBusy,modelMethodBusy;
 struct {struct {uint32_t nativeContents;}entity;} nativeData;
 struct {GscEntityRef enemy;int active;} combat;
 struct {int busy;} grenadePreparation;
 uint64_t pathGraphReceipt,goalGraphReceipt;
 uint64_t serial;
 GscEntityRef owner;
 struct {uint64_t selection;}customReturn;
 struct {int source,kind;uint64_t frame,goal,releasedQueueFrame;
     uint64_t releasedAux,releasedTree,releasedLeaf,releasedSlot,releasedSelection,releasedSerial;
     uint64_t releasedFrame,directInit,directTree;GscEntityRef releasedParent;}mapPath;
 struct {uint64_t assignment;}goal;
 struct {uint32_t pathWords[C1PF_BYTES/4];}defaults;
 struct {int linked,busy;} spatial;
 struct {int present,busy;} dobj;
 struct {int active,busy,model;} motion;
 struct {uint64_t operation,program;} spawnCompletion;
 struct {int mounted,claimedNode40;GscEntityRef requestedGun,occupiedGun;int currentTop;} turretMount;
 cod1ActorScriptedController_t scriptedController;
 cod1ActorScriptedAux_t scriptedAux;
} cod1ActorRecord_t;
typedef struct {struct {int linked;float currentOrigin[3],currentAngles[3];}r;} gentity_t;
static cod1ActorLease_t live;
static GscEntityRef parent={1,4,43},child={1,8,90};
static int cod1EntityDeleteBusy=1,cod1EntityLinkBusy,cod1FaceFrameOperation,retired,poses;
static uint64_t cod1EntityEpoch=1;
static struct {int busy;} cod1NormalOperation,cod1NormalUpdate,actorStop,cod1ControllerOperation,cod1ControllerAnimation,cod1GenericOperation;
static int cod1EntityLinkCancelled,cod1MapActorCall,fault,explicitUnlink;
typedef struct {uint64_t aux,record,selection,frame;unsigned detached;} C1MapQueued;
static struct {int poseBusy,moving,closing;struct {int used;}deferred[2];struct {uint64_t tree,record;C1MapQueued queued;}projection[2];} cod1MapTrees;
#define ActorMapQueuedRebind(l,a,r,n) ((a)->scriptedAux.prefix==1&&cod1MapTrees.projection[(l)->actorIndex].queued.selection==7)
typedef struct {uint64_t program,epoch;} MapOwner;
static MapOwner cod1GenericMapOwner={33,1};
static struct {uint64_t revision;}cod1ScriptedResources={11};
static struct {uint64_t identity;}cod1ActorXAnim[2];
static gentity_t g_entities[MAX_GENTITIES];
static uint32_t cod1EntityLinkHeads[MAX_GENTITIES];
static GscEntityRef cod1EntityLinkParents[MAX_GENTITIES];
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
static C1LinkTag cod1LinkTags[MAX_GENTITIES];
static C1GARecord cod1GenericActors[2];
static C1NormalRecord*cod1NormalRecords[2];
static cod1ActorRecord_t cod1Actors[2];
@EQUAL@
static int G_Cod1EntitySameAllocation(const GscEntityRef *r){return !retired&&(EntityLinkSame(r,&child)||(explicitUnlink&&EntityLinkSame(r,&parent)));}
enum {CONTENTS_CORPSE=0x4000000,COD1_SPATIAL_ACTOR_CONTENTS=0x4000};
static int deathSource;
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){*l=live;return G_Cod1EntitySameAllocation(r);}
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*l){
 return ActorClockLease(r,l)&&cod1Actors[l->actorIndex].alive;
}
static int DeleteTransactionShape(const GscEntityRef*r,const cod1ActorLease_t*l){
 return G_Cod1EntitySameAllocation(r)&&!memcmp(&live,l,sizeof(live));
}
static int DeleteTransactionTopology(const GscEntityRef*r,const cod1ActorLease_t*l){
 return DeleteTransactionShape(r,l)&&cod1Actors[l->actorIndex].alive;
}
static int ActorHiddenTopology(const cod1ActorLease_t*l,int busy,int death){
 return death&&!busy&&!cod1Actors[l->actorIndex].alive&&!cod1Actors[l->actorIndex].dobj.busy;
}
static int ActorMapDeathSource(const cod1ActorRecord_t*a){
 return deathSource&&!a->alive&&a->mapPath.source==GSC_MAP_DEATH&&a->mapPath.goal==a->goal.assignment;
}
static int RuntimeActorDeleteIdle(void){return 1;}
static int ActorFactoryCompletedTarget(const cod1ActorLease_t*l,uint64_t r,uint64_t c){
 return l->serial==42&&r==81&&c==72&&cod1Actors[1].spawnCompletion.operation==99;
}
static const c1XAnimTree_t*ActorMapTreeForLease(const cod1ActorLease_t*l){return l->actorIndex==1?&tree:NULL;}
static int G_Cod1ScriptFrameEntered(void){return explicitUnlink;}
static int EntityLinkCapable(const GscEntityRef*c){return EntityLinkSame(c,&child)&&!retired;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return !memcmp(l,&live,sizeof(live));}
static int EntityLinkParentFrame(const GscEntityRef*c,const GscEntityRef*p,const C1LinkTag*t,uint64_t turn,float f[12]){
 assert(EntityLinkSame(c,&child)&&EntityLinkSame(p,&parent)&&!turn);
 if(t&&t->model==2){
  float pos[3]={90,0,0};return C1EL_Frame(pos,g_entities[p->slot].r.currentAngles,f);
 }
 assert(!!t==!!cod1EntityLinks[c->slot].named);
 return C1EL_Frame(g_entities[p->slot].r.currentOrigin,g_entities[p->slot].r.currentAngles,f);
}
static int EntityLinkLookup(const GscEntityLinkRequest*q,C1LinkTag*t){
 if(strcmp(q->tag,"seat"))return 0;
 t->model=2;return 1;
}
static int EntityLinkModelCurrent(const GscEntityRef*p,const C1LinkTag*t){return (t->model==1||t->model==2)&&fault!=9;}
static int EntityLinkContext(const GscEntityLinkRequest*q,int(*cb)(void*),void*ctx){
 return q->now_ms==level.time&&cb(ctx)==1&&!cod1EntityLinkCancelled;
}
static const c1XAnimRow_t*C1XAnimGet(const c1XAnimTree_t*t,unsigned n){return t==&tree&&n==4?&row:NULL;}
static int ActorMapFaceTrack(const C1GARecord*r,unsigned n,uint64_t reg){return 0;}
#define ActorGenericName(r,n) ((r)->names[n])
static cod1ActorScriptedAux_t*EntityLinkActorAux(const GscEntityRef*r,uint64_t serial){
 return G_Cod1EntitySameAllocation(r)&&live.serial==serial?&cod1Actors[1].scriptedAux:NULL;
}
static int EntityLinkScripted(const cod1ActorRecord_t*a){
 if(a->scriptedAux.link==FRESH_LINK_UNATTACHED)return !cod1EntityLinks[child.slot].actorSerial;
 return EntityLinkActorAux(&child,cod1EntityLinks[child.slot].actorSerial)==&a->scriptedAux;
}
static int EntityLinkDetachRecord(const GscEntityRef*r,const C1EntityLink*link){
    (void)r;(void)link;assert(!"actor passed to model detach");return 0;
}
static int EntityLinkPublishPose(const GscEntityRef*r,gentity_t*e,const float*o,const float*a,int i){
 assert(EntityLinkSame(r,&child));
 assert(e==g_entities+child.slot&&o==e->r.currentOrigin&&a==e->r.currentAngles&&!i);
 if(explicitUnlink)assert(cod1NormalRecords[1]&&cod1Actors[1].scriptedAux.record==FRESH_AUX_OWNED);
 else assert(!cod1NormalRecords[1]&&cod1Actors[1].scriptedAux.record==FRESH_AUX_EMPTY);
 ++poses;return 1;
}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*r,const cod1ActorLease_t*l){
 return retired&&EntityLinkSame(r,&child)&&!memcmp(l,&live,sizeof(live));
}
typedef struct {unsigned node;} C1AC14Node;
typedef struct {uint64_t claimGraph;struct {unsigned node0040;}rawGoal;struct {unsigned team;}defaults;
 GscEntityRef enemy;int enemyKnown;unsigned nativeAttackers3c;}cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[2];
typedef struct {int open,done,tick,count,nextNote;uint64_t identity,frame;
 int suppressed,gameFrame,selected;cod1ActorLease_t lease;int poisoned;}C1FaceFrame;
static C1FaceFrame cod1FaceFrames[2];
static int cod1ActorGoalBusy,cod1ActorGoalCancelled;
static int ActorGenericMapMatches(const MapOwner*m){return m->program==33;}
static int ActorMapFaceBound(unsigned i){return i==1&&cod1FaceFrames[i].identity==28;}
static int ActorLocomotionControllerCurrent(const cod1ActorRecord_t*a,uint64_t serial){
 return a->scriptedController.actorSerial==serial&&a->scriptedController.entered;
}
static int ActorMapControllerStack(const cod1ActorRecord_t*a){return a->scriptedController.initialized;}
static int selectedEdge;
static int ActorMapTraverseSource(const cod1ActorRecord_t*a){
 return selectedEdge&&a->mapPath.kind==1&&a->mapPath.source==GscMapTraverseKey(1)&&
    a->mapPath.goal==a->goal.assignment;
}
static int ActorMapStoredGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorLeaseValid(l)&&a->goal.assignment==2;
}
#define GSC_FRAME_NATIVE 1
typedef struct {uint64_t epoch,program,id;}cod1ActorBankOwner_t;
typedef struct {uint64_t epoch,program;}GscEntityClock;
typedef struct {uint64_t epoch;int (*current)(void);}GscMapExecutionCertificate;
@CLOCK_TYPES@
static struct {int stage,sessionId;C1MCCursor mapClock;}gscFrameCursor;
static int gscMapClockCall,gscTestId=12,gscTestCompleted,gscTestStopRequested;
static C1MCBinding gscMapClockBinding={{1,2,3,4,5,6},{1,33,9},{1,33}};
static uint64_t gscVehicleBankEpoch=1;
static int GscCampaignProgramCurrent(void){return 1;}
static uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
C1MCResources G_Cod1ActorMapClockResources(void){return gscMapClockBinding.resources;}
static int GscMapReceiverScope(const cod1ActorBankOwner_t*b,GscMapExecutionCertificate m){
 return b->epoch==m.epoch&&m.current();
}
static int retained;
static int ActorLeaseRecordsValid(const cod1ActorLease_t*l){return retained&&ActorLeaseValid(l);}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return EntityLinkSame(a,b);}
static const GscEntityRef enemyRef={1,0,9};
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*l){
 if(ActorRefEqual(ref,&child)){*l=live;return 1;}
 if(!ActorRefEqual(ref,&enemyRef))return 0;
 *l=(cod1ActorLease_t){*ref,0,67,1-live.sentientIndex};
 return 1;
}
@CLOCK_PARTIAL@
@CLOCK_STATE@
@CLOCK_RETIRE@
@ROUTE_OWNER@
static int ActorMapFirstVisit(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return ActorLeaseValid(l)&&a->alive&&a->spawnCompletion.operation&&m->initialized&&m->entered&&
     !m->currentSource&&!m->selectionSerial&&!m->lastSelectionFrame&&!a->mapPath.frame&&
     !a->mapPath.source&&!a->mapPath.goal&&!a->pathGraphReceipt&&!a->motion.model&&
     !cod1MapTrees.projection[l->actorIndex].queued.selection&&ActorMapFaceBound(l->actorIndex);
}
static int ActorClaimRead(const cod1ActorLease_t*l,int now,C1AC14Node*out){
 assert(ActorLeaseValid(l)&&now==level.time);
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 out->node=s->rawGoal.node0040;
 return s->claimGraph==100&&out->node==48&&cod1Actors[l->actorIndex].turretMount.claimedNode40;
}
static int ActorCustomLinked(const cod1ActorRecord_t*a){return 0;}
typedef struct {GscEntityRef owner,actor;} C1TRecord;
typedef struct {GscEntityRef entity;int kind;} GscTurretReply;
enum {GSC_TURRET_RESULT_OWNER_RELEASED=2};
static C1TRecord gun;
static int cod1TurretBusy,cod1TurretFrameBusyEpoch,cod1TurretMountBusyEpoch,cod1TurretShotBusyEpoch;
static int cod1TurretFitBusyEpoch,cod1TurretMountedBusyEpoch,gunStops;
static struct {int busy;}cod1TurretAnimationOperation;
static C1TRecord*TurretFind(const GscEntityRef*r){return ActorRefEqual(r,&gun.owner)?&gun:NULL;}
static int ActorMapTurretStack(const cod1ActorRecord_t*a){
 return a->turretMount.mounted==1&&ActorRefEqual(&a->turretMount.occupiedGun,&a->turretMount.requestedGun);
}
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){
 return ActorLeaseValid(l)&&ActorRefEqual(&gun.actor,&l->entity)&&
     TurretFind(&cod1Actors[l->actorIndex].turretMount.occupiedGun)!=NULL;
}
static int TurretActorStop(const cod1ActorLease_t*l,int now,GscTurretReply*out){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 assert(now==level.time&&ActorMapMountedPhysical(l)&&ActorMapTurretStack(a));
 out->kind=GSC_TURRET_RESULT_OWNER_RELEASED;out->entity=gun.owner;
 memset(&gun.actor,0,sizeof(gun.actor));memset(&a->turretMount,0,sizeof(a->turretMount));
 ++gunStops;return 1;
}
@OWNERS@
static int changedRoute(void*ctx){++cod1Actors[1].scriptedController.selectionSerial;return FactoryRetireCurrent(ctx);}
static int current(void *context){return FactoryRetireCurrent(context);}
static int changed(void *context){++cod1NormalRecords[1]->revision;return current(context);}
static void start(unsigned index,int named){
 cod1ActorRecord_t*a=cod1Actors+1;
 C1NormalRecord*n=calloc(1,sizeof(*n));assert(n);cod1NormalRecords[1]=n;
 memset(a,0,sizeof(*a));retired=poses=0;
 live=(cod1ActorLease_t){child,1,42};
 a->alive=a->spatial.linked=a->dobj.present=g_entities[child.slot].r.linked=1;
 a->spawnCompletion.operation=99;a->spawnCompletion.program=33;
 a->scriptedController.actorSerial=42;a->scriptedController.currentSource=4;
 a->scriptedController.selectionSerial=n->mapSelection=5;
 a->scriptedController.runtime=n->runtime=81;a->scriptedController.catalog=n->catalog=72;
 a->scriptedAux=(cod1ActorScriptedAux_t){42,13,0,2,2};
 n->lease=live;n->revision=17;n->parent=parent;n->present=1;n->resources=11;
 n->mapIdentity=cod1ActorXAnim[1].identity=28;
 cod1GenericActors[1]=(C1GARecord){81,72,1,nodes,&notes,live,8,names};
 notes=(Notes){28,92};notes.nameCount=1;notes.generation[4]=92;
 notes.flags[4]=(Flag){-1,0,5};memcpy(names[4],"end",sizeof("end"));
 nodes[4]=(Node){1,1};row=(c1XAnimRow_t){71,92,nodes[4],notes.flags[4]};
 cod1EntityLinkParents[parent.slot]=parent;
 cod1EntityLinkHeads[parent.slot]=7;
 for(unsigned i=6;i<=10;i++){
  C1EntityLink*e=cod1EntityLinks+i;
  e->owner=(GscEntityRef){1,i,12};e->parent=parent;e->next=i==10?0:i+2;
  if(i==index){e->owner=child;e->actorSerial=42;e->named=named;cod1LinkTags[i].model=named;}
 }
}
static int review(void*context){
 GscEntityLinkRequest*input=context;
 switch(fault){
 case 1:return 0;
 case 2:++cod1NormalRecords[1]->revision;break;
 case 3:++cod1Actors[1].scriptedAux.revision;break;
 case 4:++g_entities[parent.slot].r.currentOrigin[0];break;
 case 5:++g_entities[child.slot].r.currentAngles[0];break;
 case 6:++cod1EntityLinks[child.slot].actorSerial;break;
 case 7:++input->now_ms;break;
 case 8:++cod1LinkTags[child.slot].model;break;
 case 10:++level.framenum;break;
 case 11:++cod1Actors[1].scriptedController.selectionSerial;break;
 case 12:cod1EntityLinkCancelled=1;break;
 case 13:retired=1;break;
 }
 return 1;
}
/* A passenger jumps between moving vehicles. The first unlink has
 * already put the old animation in world space. Bind the new local seat
 * separately and preserve both vehicles' other passengers. */
static void transferCase(unsigned index,C1NormalRecord*n){
 GscEntityRef previous=parent;
 uint32_t previousHead=cod1EntityLinkHeads[previous.slot];
 C1NormalRecord before=*n;
 C1EntityLink *edge=cod1EntityLinks+index,*sibling=cod1EntityLinks+11;
 cod1ActorScriptedAux_t *aux=&cod1Actors[1].scriptedAux;
 GscEntityLinkRequest q,input;
 float expected[12],frame[12],world[12],local[12],angles[3]={0},pos[3]={60},zero[3]={0};
 parent=(GscEntityRef){1,5,74};
 memset(cod1EntityLinks+parent.slot,0,sizeof(*edge));
 memset(g_entities+parent.slot,0,sizeof(*g_entities));
 *sibling=(C1EntityLink){{1,11,45},parent};
 cod1EntityLinkHeads[parent.slot]=12;cod1EntityLinkParents[parent.slot]=parent;
 q=(GscEntityLinkRequest){child,GSC_ENTITY_LINK_ATTACH,750,parent,1,"seat",4};
 if(index!=6){
  q.origin[0]=(float)index;q.origin[1]=-7;q.origin[2]=3;
  q.angles[1]=90;q.angles[2]=15;
 }
 for(int cause=0;cause<8;cause++){
  GscEntityLinkRequest bad=q;
  switch(cause){
   case 0:bad.argc=3;break;
   case 1:bad.explicit_offsets=2;break;
   case 2:bad.origin[2]=NAN;break;
   case 3:bad.angles[1]=360001;break;
   case 4:++bad.parent.generation;break;
   case 5:bad.tag[0]=0;break;
   case 6:fault=7;break;
   case 7:fault=9;break;
  }
  input=bad;
  assert(!ActorMapUnlinkRecord(&input,&bad,review,&input));fault=0;
  assert(!memcmp(n,&before,sizeof(before))&&!edge->owner.epoch&&poses==1);
  assert(aux->revision==14&&aux->link==FRESH_LINK_UNATTACHED);
  assert(cod1EntityLinkHeads[parent.slot]==12&&cod1EntityLinkHeads[previous.slot]==previousHead);
 }
 input=q;
 assert(ActorMapUnlinkRecord(&input,&q,review,&input)&&poses==1);
 assert(EntityLinkOwner(&child)&&EntityLinkSame(&edge->parent,&parent)&&edge->named);
 assert(edge->actorSerial==live.serial&&edge->actorBinding==15&&cod1LinkTags[index].model==2);
 assert(aux->revision==15&&aux->link==FRESH_LINK_ATTACHED&&aux->record==FRESH_AUX_OWNED);
 assert(cod1EntityLinkHeads[previous.slot]==previousHead&&cod1EntityLinkHeads[parent.slot]==index+1);
 assert(edge->next==12&&EntityLinkSame(&sibling->parent,&parent)&&!sibling->next);
 assert(C1EL_Frame(q.origin,q.angles,expected)&&!memcmp(edge->local,expected,sizeof(expected)));
 assert(C1EL_Frame((float[3]){90},zero,frame)&&C1EL_Multiply(edge->local,frame,world));
 assert(world[9]==90+q.origin[0]&&world[10]==q.origin[1]&&world[11]==q.origin[2]);
 before.parent=parent;++before.revision;
 assert(C1EL_Inverse(frame,before.bindInverse)&&!memcmp(n,&before,sizeof(before)));
 assert(C1EL_Frame((float[3]){120},zero,frame)&&C1EL_Record(n->bindInverse,frame,pos,angles,local));
 assert(pos[0]==90&&local[9]==-30&&g_entities[index].r.currentOrigin[0]==75);
 /* A later seat adjustment on that same vehicle uses the same local
  * convention but must remove the old edge before inserting its replacement. */
 q.origin[0]=-8;q.angles[1]=-45;input=q;
 assert(ActorMapUnlinkRecord(&input,&q,review,&input)&&poses==2);
 assert(C1EL_Frame(q.origin,q.angles,expected)&&!memcmp(edge->local,expected,sizeof(expected)));
 assert(cod1EntityLinkHeads[parent.slot]==index+1&&edge->next==12&&!sibling->next);
 assert(n->revision==20&&n->value.clip==4&&n->value.origin[0]==60&&n->bindInverse[9]==-90);
 assert(edge->actorBinding==17&&aux->revision==17&&aux->link==FRESH_LINK_ATTACHED);
 memset(edge,0,sizeof(*edge));memset(cod1LinkTags+index,0,sizeof(*cod1LinkTags));
 memset(sibling,0,sizeof(*sibling));cod1EntityLinkHeads[parent.slot]=0;
 memset(cod1EntityLinkParents+parent.slot,0,sizeof(parent));parent=previous;
}
static void unlinkCase(unsigned index,int cause,int deleting){
 const float origin[]={10,30,4},zero[3]={0};
 float bind[12];
 GscEntityLinkRequest input,q;
 cod1ActorRecord_t*a=cod1Actors+1;
 C1NormalRecord*n;
 c1asr14Record_t before;
 explicitUnlink=cod1EntityLinkBusy=1;cod1EntityDeleteBusy=cod1EntityLinkCancelled=0;
 fault=cause;child.slot=index;start(index,cause==8||cause==9||index%2);
 memset(g_entities[child.slot].r.currentAngles,0,12);
 g_entities[child.slot].r.currentOrigin[0]=75;
 g_entities[parent.slot].r.currentOrigin[0]=60;
 level.framenum=15;input=q=(GscEntityLinkRequest){child,GSC_ENTITY_UNLINK,750};
 n=cod1NormalRecords[1];
 n->mapRegistration=92;n->mapSlot=71;n->created=100;n->updated=deleting==7?level.previousTime:level.time;
 n->clipNative=cod1GenericSourceOrder.order[4]=23;
 memset(&cod1MapTrees.projection[1].queued,0,sizeof(C1MapQueued));
 cod1MapTrees.projection[1].tree=6;cod1MapTrees.projection[1].record=8;
 a->scriptedController.initialized=a->scriptedController.entered=1;
 assert(C1ASR14_NormalBasis(&n->value,4,0,origin,zero));
 n->value.firstUpdate=1;n->value.positionCorrection[0]=5;
 assert(C1EL_Frame(origin,zero,bind)&&C1EL_Inverse(bind,n->bindInverse));
 switch(cause){
 case 14:++n->mapRegistration;break;
 case 15:++n->mapSlot;break;
 case 16:++n->mapSelection;break;
 case 17:++n->parent.generation;break;
 case 18:++n->lease.serial;break;
 case 19:++n->resources;break;
 case 20:++n->clipNative;break;
 case 21:++cod1MapTrees.projection[1].tree;break;
 case 22:g_entities[parent.slot].r.currentOrigin[0]=NAN;break;
 case 23:cod1EntityLinks[10].next=7;break;
 case 24:cod1EntityLinks[10].next=MAX_GENTITIES+1;break;
 case 25:cod1NormalRecords[1]=NULL;break;
 case 26:cod1Actors[1].scriptedAux.revision=UINT64_MAX;break;
 case 27:++cod1EntityLinkParents[parent.slot].generation;break;
 case 28:++n->mapIdentity;break;
 case 29:cod1EntityLinkHeads[parent.slot]=0;break;
 case 30:n->value.clip=0;break;
 case 31:n->endFrame=11;break;
 case 32:n->value.clip=C1GA_COUNT;break;
 }
 before=n->value;
 assert(!EntityLinkDetach(&child,1));
 if(deleting==4||deleting==5||deleting==6){
  a->scriptedAux.prefix=1;
  cod1MapTrees.projection[1].queued=(C1MapQueued){13,17,7,23};
 }
 if(deleting==3||deleting==4){
  q.operation=GSC_ENTITY_LINK_ATTACH;q.parent=parent;strcpy(q.tag,"seat");
  if(!cause){
   ++q.parent.generation;input=q;assert(!ActorMapUnlinkRecord(&input,&q,review,&input));
   q.parent=parent;q.explicit_offsets=1;input=q;assert(!ActorMapUnlinkRecord(&input,&q,review,&input));
   q.explicit_offsets=0;strcpy(q.tag,"missing");input=q;assert(!ActorMapUnlinkRecord(&input,&q,review,&input));
   strcpy(q.tag,"seat");
  }
  input=q;
 }else if(deleting==7){
  GscEntityLinkRequest direct={child,GSC_ENTITY_LINK_ATTACH,750,{1,5,74},1,"seat",4};
  input=direct;assert(!ActorMapUnlinkRecord(&input,&direct,review,&input));
  assert(!poses&&EntityLinkOwner(&child)&&!memcmp(&before,&n->value,sizeof(before)));
  input=q;
 }else if(deleting&&deleting!=6){
  cod1ActorLease_t lease=n->lease;lease.serial=a->scriptedAux.actorSerial;
  assert(!ActorMapRetireLinkedRecord(&lease,0));
  cod1EntityLinkBusy=0;
   if(deleting==5){
    C1MapQueued*pending=&cod1MapTrees.projection[1].queued;
    assert(!ActorMapRetireLinkedRecord(&lease,0));
    ++pending->selection;
    assert(!ActorMapDetachDyingRecord(&lease,0));--pending->selection;
    a->mapPath.releasedQueueFrame=23;assert(!ActorMapDetachDyingRecord(&lease,0));
    a->mapPath.releasedQueueFrame=0;
    assert(ActorMapDetachDyingRecord(&lease,0)==(!cause||cause==23||cause==24||cause==27||cause==29));
    assert(pending->selection==7&&a->scriptedAux.prefix==1);
   }else if(!cause){
   assert(ActorMapRetireLinkedRecord(&lease,0));
   assert(cod1NormalRecords[1]==n&&EntityLinkOwner(&child)&&a->scriptedAux.revision==13);
  }
  if(deleting==1){
   cod1EntityDeleteBusy=1;
   assert(!ActorMapDetachDyingRecord(&lease,1));
   assert(ActorMapRetireLinkedRecord(&lease,1)==!cause);
  }else{
   assert(!ActorMapRetireLinkedRecord(&lease,1));
   assert(ActorMapDetachDyingRecord(&lease,1)==!cause);
   if(deleting==5){
    assert(cod1MapTrees.projection[1].queued.selection==(cause?7:0));
    assert(a->mapPath.releasedQueueFrame==(cause?0:23));
    assert(a->scriptedAux.prefix==(cause?FRESH_PREFIX_QUEUE_COMMITTED:FRESH_PREFIX_UNUSED));
   }
   if(!cause){
    assert(cod1NormalRecords[1]==n&&a->scriptedAux.record==FRESH_AUX_OWNED);
    assert(!memcmp(&before,&n->value,sizeof(before))&&!ActorMapDetachDyingRecord(&lease,1));
    ActorNormalReleaseOwned(1,&a->scriptedAux);
   }
  }
  assert(!cod1EntityLinkBusy&&poses==!cause);
  if(cause){
   assert(a->scriptedAux.record==FRESH_AUX_OWNED&&a->scriptedAux.link==FRESH_LINK_ATTACHED);
   assert(EntityLinkOwner(&child)&&!memcmp(&before,&n->value,sizeof(before)));
   cod1NormalRecords[1]=NULL;free(n);
  }else{
   unsigned cursor=cod1EntityLinkHeads[parent.slot];
   assert(!EntityLinkOwner(&child)&&!cod1LinkTags[index].model);
   assert(!cod1NormalRecords[1]&&a->scriptedAux.record==FRESH_AUX_EMPTY);
   assert(a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->scriptedAux.revision==15);
   for(unsigned i=6;i<=10;i++)if(i!=index){
    assert(cursor==i+1);cursor=cod1EntityLinks[i].next;
   }
   assert(!cursor);
  }
  return;
 }
 assert(ActorMapUnlinkRecord(&input,&q,review,&input)==!cause);
 assert(a->scriptedAux.record==FRESH_AUX_OWNED);
 if(deleting==6){
  C1MapQueued*pending=&cod1MapTrees.projection[1].queued;
  assert(pending->record==(cause?17:18)&&pending->aux==(cause?13:14));
  assert(pending->selection==7&&pending->frame==23&&a->scriptedAux.prefix==1);
  assert(pending->detached==!cause);
 }
 if(cause){
  assert(!poses&&EntityLinkOwner(&child)&&a->scriptedAux.link==FRESH_LINK_ATTACHED);
  assert(!memcmp(&before,&n->value,sizeof(before))&&EntityLinkSame(&cod1EntityLinks[index].parent,&parent));
 }else{
  if(deleting==3||deleting==4){
   if(deleting==4){
    C1MapQueued*pending=&cod1MapTrees.projection[1].queued;
    assert(pending->record==18&&pending->aux==15&&pending->selection==7&&!pending->detached);
    memset(pending,0,sizeof(*pending));
   }
   assert(poses==1&&EntityLinkOwner(&child)&&cod1LinkTags[index].model==2);
   assert(cod1NormalRecords[1]==n&&n->revision==18&&EntityLinkSame(&n->parent,&parent));
   assert(n->value.clip==4&&n->mapRegistration==92&&n->value.origin[0]==60);
   assert(n->bindInverse[9]==-90&&cod1EntityLinks[index].local[9]==-15);
   assert(a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->scriptedAux.revision==15);
   unsigned count=0;
   for(unsigned p=cod1EntityLinkHeads[parent.slot];p;p=cod1EntityLinks[p-1].next)assert(++count<=5);
   assert(count==5&&cod1EntityLinkHeads[parent.slot]==index+1);
   cod1NormalRecords[1]=NULL;free(n);return;
  }
  unsigned cursor=cod1EntityLinkHeads[parent.slot];
  assert(poses==1&&!EntityLinkOwner(&child)&&!cod1LinkTags[index].model);
  assert(cod1NormalRecords[1]==n&&n->revision==18&&!n->parent.epoch&&n->mapRegistration==92);
  assert(!memcmp(n->bindInverse,(float[12]){0},48));
  assert(n->value.clip==4&&n->value.firstUpdate==1&&n->value.positionCorrection[0]==5);
  assert(n->value.origin[0]==60&&n->value.origin[1]==0&&n->value.origin[2]==0);
  assert(a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->scriptedAux.revision==14);
  assert(g_entities[index].r.currentOrigin[0]==75);
  for(unsigned i=6;i<=10;i++)if(i!=index){
   assert(cursor==i+1);cursor=cod1EntityLinks[i].next;
  }
  assert(!cursor&&!ActorMapUnlinkRecord(&input,&q,review,&input));
  if(deleting==7)transferCase(index,n);
  if(!deleting){
   /* Real unlink above converted the moving world pose to an unbound
    * record. A later delete must release it without another detach. */
   const cod1ActorDeleteOwnerHooks_t*h=&factoryRetireHooks;
   cod1ActorDeleteReceipt_t r;
   C1EntityLink*e=cod1EntityLinks+index;
   cod1EntityLinkBusy=0;cod1EntityDeleteBusy=1;
   assert(h->admit(&child,&live,&r)&&h->notified(&r)&&h->current(&r));
   assert(r.row==2*MAX_GENTITIES+1&&r.transaction==18&&r.scriptedSelection==5&&r.scriptedAuxRevision==14);
#define UNBOUND_STALE(x) do{++(x);assert(!h->current(&r));--(x);assert(h->current(&r));}while(0)
   UNBOUND_STALE(a->scriptedAux.link);UNBOUND_STALE(a->scriptedAux.revision);
   UNBOUND_STALE(n->parent.epoch);UNBOUND_STALE(n->parent.slot);UNBOUND_STALE(n->parent.generation);
   for(int j=0;j<12;j++)UNBOUND_STALE(n->bindInverse[j]);
   UNBOUND_STALE(e->owner.epoch);UNBOUND_STALE(e->owner.slot);UNBOUND_STALE(e->owner.generation);
   UNBOUND_STALE(e->parent.epoch);UNBOUND_STALE(e->parent.slot);UNBOUND_STALE(e->parent.generation);
   UNBOUND_STALE(e->actorSerial);UNBOUND_STALE(e->next);UNBOUND_STALE(e->named);
   UNBOUND_STALE(cod1MapTrees.projection[1].queued.selection);UNBOUND_STALE(cod1EntityLinkHeads[index]);
   UNBOUND_STALE(n->mapIdentity);UNBOUND_STALE(n->revision);UNBOUND_STALE(n->lease.serial);
   UNBOUND_STALE(n->catalog);UNBOUND_STALE(n->runtime);UNBOUND_STALE(n->resources);
   UNBOUND_STALE(r.row);UNBOUND_STALE(r.scriptedSelection);UNBOUND_STALE(r.scriptedAuxRevision);
#undef UNBOUND_STALE
   ++n->mapSelection;++a->scriptedController.selectionSerial;
   assert(!h->current(&r));--n->mapSelection;--a->scriptedController.selectionSerial;
   assert(!FactoryRetireQuiesce(&child,&live,changed,&r)&&cod1NormalRecords[1]==n&&poses==1);
   --n->revision;
   assert(FactoryRetireQuiesce(&child,&live,current,&r)&&!h->current(&r));
   assert(!cod1NormalRecords[1]&&!EntityLinkOwner(&child)&&poses==1);
   assert(a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.revision==15);
   assert(!FactoryRetireQuiesce(&child,&live,current,&r)&&poses==1);
   return;
  }
 }
 cod1NormalRecords[1]=NULL;free(n);
}
static void firstLinkCase(unsigned index,int cause,int ended){
 const float origin[]={10,30,4},zero[3]={0};
 GscEntityLinkRequest q,input;
 cod1ActorRecord_t*a=cod1Actors+1;
 C1NormalRecord*n,before;
 C1FaceFrame*f=cod1FaceFrames+1;
 C1EntityLink*e=cod1EntityLinks+index;
 unsigned head;
 explicitUnlink=cod1EntityLinkBusy=1;cod1EntityDeleteBusy=cod1EntityLinkCancelled=0;
 memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));memset(cod1LinkTags,0,sizeof(cod1LinkTags));
 fault=cause;child.slot=index;start(index,1);
 level.framenum=15;g_entities[index]=(gentity_t){0};g_entities[index].r.linked=1;
 g_entities[index].r.currentOrigin[0]=75;g_entities[parent.slot].r.currentOrigin[0]=60;
 n=cod1NormalRecords[1];n->created=100;n->updated=ended?level.time:level.previousTime;
 n->mapRegistration=92;n->mapSlot=71;n->clipNative=cod1GenericSourceOrder.order[4]=23;
 memset(&cod1MapTrees.projection[1].queued,0,sizeof(C1MapQueued));
 cod1MapTrees.projection[1].tree=6;cod1MapTrees.projection[1].record=8;
 a->scriptedController.initialized=a->scriptedController.entered=1;
 assert(C1ASR14_NormalBasis(&n->value,4,0,origin,zero));
 n->value.firstUpdate=1;n->value.positionCorrection[0]=5;
 /* Start either with a free parent or with four other passengers. */
 assert(EntityLinkDetachChecked(&child,1,&a->scriptedAux)&&poses==1);
 memset(&n->parent,0,sizeof(n->parent));poses=0;
 if(index==6){
  memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));
  memset(cod1EntityLinkParents+parent.slot,0,sizeof(parent));cod1EntityLinkHeads[parent.slot]=0;
 }
 *f=(C1FaceFrame){0,1,n->updated,0,0,28,5};
 if(ended){
  n->value.clip=0;n->endOrdinal=4;n->endFrame=5;n->endTree=28;
  n->endSlot=71;n->endSelection=5;n->endRegistration=92;
  notes.nameCount=0;notes.generation[4]=row.registrationGeneration=0;
  names[4][0]=0;notes.flags[4].token=row.flag.token=0;
 }
 q=(GscEntityLinkRequest){child,GSC_ENTITY_LINK_ATTACH,750,parent};memcpy(q.tag,"seat",sizeof("seat"));
 switch(cause){
 case 14:q.explicit_offsets=1;break;
 case 15:q.tag[0]=0;break;
 case 16:memcpy(q.tag,"absent",sizeof("absent"));break;
 case 17:++n->parent.generation;break;
 case 18:++n->bindInverse[9];break;
 case 19:e->next=1;break;
 case 20:a->scriptedAux.link=FRESH_LINK_ATTACHED;break;
 case 21:a->scriptedAux.prefix=1;cod1MapTrees.projection[1].queued.selection=7;break;
 case 22:++n->mapIdentity;break;
 case 23:++n->mapSlot;break;
 case 24:++n->mapRegistration;break;
 case 25:--n->updated;break;
 case 26:++n->lease.serial;break;
 case 27:++n->clipNative;break;
 case 28:++cod1EntityLinkParents[parent.slot].generation;break;
 case 29:cod1EntityLinks[10].next=7;break;
 case 30:cod1EntityLinks[10].next=MAX_GENTITIES+1;break;
 case 31:cod1EntityLinks[parent.slot].owner=parent;cod1EntityLinks[parent.slot].parent=child;break;
 case 32:q.parent=child;break;
 case 33:++q.parent.generation;break;
 case 34:n->value.firstUpdate=0;break;
 case 35:++n->endTree;break;
 case 36:++n->endSelection;break;
 case 37:++n->endFrame;break;
 case 38:++n->endRegistration;break;
 case 39:++n->endSlot;break;
 case 40:++n->endOrdinal;break;
 case 41:++row.registrationGeneration;break;
 case 42:++notes.pendingTick[4];break;
 case 43:++row.generation;break;
 case 44:++row.server.rate;break;
 case 45:++f->poisoned;break;
 case 46:++f->identity;break;
 case 47:--f->tick;break;
 case 48:++notes.flags[4].cursor;break;
 case 49:n->endOrdinal=0;break;
 case 50:n->revision=2;break;
 }
 head=cod1EntityLinkHeads[parent.slot];input=q;before=*n;
 assert(ActorMapUnlinkRecord(&input,&q,review,&input)==!cause);
 assert(!poses&&cod1NormalRecords[1]==n&&g_entities[index].r.currentOrigin[0]==75);
 if(cause){
  if(cause==2)++before.revision;
  assert(!memcmp(&before,n,sizeof(before))&&!e->owner.epoch&&cod1EntityLinkHeads[parent.slot]==head);
  assert(a->scriptedAux.revision==14+(cause==3));
 }else{
  float pos[3]={75},angles[3]={0},moved[3]={120},frame[12],local[12];
  unsigned count=0;
  assert(EntityLinkOwner(&child)&&EntityLinkSame(&e->parent,&parent)&&e->named&&cod1LinkTags[index].model==2);
  assert(e->actorSerial==live.serial&&e->actorBinding==15&&e->next==head&&e->local[9]==-15);
  assert(a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->scriptedAux.revision==15);
  assert(cod1EntityLinkHeads[parent.slot]==index+1&&EntityLinkSame(cod1EntityLinkParents+parent.slot,&parent));
  for(unsigned p=index+1;p;p=cod1EntityLinks[p-1].next)assert(++count<=5);
  assert(count==(head?5:1)&&n->bindInverse[9]==-90);
  assert(C1EL_Frame(moved,zero,frame)&&C1EL_Record(n->bindInverse,frame,pos,angles,local));
  assert(pos[0]==105&&local[9]==-15);
  before.parent=parent;++before.revision;memcpy(before.bindInverse,n->bindInverse,sizeof(n->bindInverse));
  assert(!memcmp(&before,n,sizeof(before)));
 }
 cod1NormalRecords[1]=NULL;free(n);
}
static void passenger(unsigned index,int named,int dying){
 const cod1ActorDeleteOwnerHooks_t*h=&factoryRetireHooks;
 cod1ActorLease_t l;cod1ActorDeleteReceipt_t r;
 cod1ActorRecord_t*a=cod1Actors+1;
 C1EntityLink*e=cod1EntityLinks+index;
 child.slot=index;start(index,named);
 assert(h->candidate(&child,&l)&&h->admit(&child,&l,&r));
 ActorNormalReleaseOwned(1,&a->scriptedAux);
 assert(!h->current(&r)&&!cod1NormalRecords[1]&&a->scriptedAux.revision==14);
 a->owner=child;a->serial=l.serial;
 cod1FaceFrames[1]=(C1FaceFrame){0,1,700,0,0,28,5};
 a->scriptedController.entered=a->scriptedController.initialized=a->scriptedController.initTask=1;
 a->scriptedController.lastSelectionFrame=a->mapPath.frame=5;
 a->mapPath.goal=a->goal.assignment=2;a->goalGraphReceipt=100;
 a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_COMBAT;
 a->scriptedController.selectionSerial=9;
 a->mapPath.releasedAux=14;a->mapPath.releasedTree=28;a->mapPath.releasedLeaf=4;
 a->mapPath.releasedSlot=71;a->mapPath.releasedSelection=5;a->mapPath.releasedSerial=92;
 a->mapPath.releasedFrame=4;a->mapPath.releasedParent=parent;
 if(dying){
  C1EntityLink before[MAX_GENTITIES];
  C1NormalRecord foreign={0};
  cod1ActorRecord_t saved;
  cod1ActorLease_t stale=l;
  const uint64_t runtime=a->scriptedController.runtime;
  assert(cod1EntityDeleteBusy&&!cod1EntityLinkBusy&&!explicitUnlink);
  e->actorBinding=9;
  assert(!ActorMapDetachDyingPassenger(&l,runtime,1));
  cod1EntityDeleteBusy=0;
  memcpy(before,cod1EntityLinks,sizeof(before));
  memcpy(&saved,a,sizeof(saved));
  assert(ActorMapDetachDyingPassenger(&l,runtime,0)&&!poses);
  ++stale.entity.generation;
  assert(!ActorMapDetachDyingPassenger(&stale,runtime,1));
  stale=l;++stale.serial;assert(!ActorMapDetachDyingPassenger(&stale,runtime,1));
  stale=l;stale.actorIndex=0;assert(!ActorMapDetachDyingPassenger(&stale,runtime,1));
  assert(!ActorMapDetachDyingPassenger(&l,runtime+1,1));
#define REJECT(field,value) do{unsigned char prev[sizeof(field)];memcpy(prev,&(field),sizeof(field));\
  (field)=(value);assert(!ActorMapDetachDyingPassenger(&l,runtime,0));\
  assert(!ActorMapDetachDyingPassenger(&l,runtime,1));memcpy(&(field),prev,sizeof(field));\
  assert(ActorMapDetachDyingPassenger(&l,runtime,0)&&!poses);}while(0)
  REJECT(a->alive,0);REJECT(a->turretMount.currentTop,1);REJECT(a->scriptedController.invalid,1);
  REJECT(a->serial,43);REJECT(a->owner.generation,91);REJECT(a->scriptedAux.actorSerial,43);
  REJECT(a->scriptedAux.revision,UINT64_MAX);REJECT(a->scriptedAux.revision,15);
  REJECT(a->scriptedAux.link,FRESH_LINK_UNATTACHED);REJECT(a->scriptedAux.record,FRESH_AUX_OWNED);
  REJECT(a->scriptedAux.prefix,FRESH_PREFIX_QUEUE_COMMITTED);REJECT(cod1NormalRecords[1],&foreign);
  REJECT(a->mapPath.releasedParent.generation,42);REJECT(a->mapPath.releasedAux,0);
  REJECT(cod1MapTrees.projection[1].queued.selection,1);REJECT(cod1EntityLinkBusy,1);
  REJECT(cod1EntityLinkCancelled,1);REJECT(e->actorBinding,0);REJECT(e->actorBinding,15);
  REJECT(e->owner.generation,91);REJECT(e->actorSerial,43);REJECT(e->parent.generation,44);
  REJECT(cod1EntityLinkHeads[index],1);REJECT(cod1EntityLinkHeads[parent.slot],0);
  REJECT(cod1EntityLinkParents[parent.slot].generation,44);REJECT(cod1EntityLinks[10].next,7);
  REJECT(cod1EntityLinks[10].parent.generation,44);
#undef REJECT
  assert(!memcmp(before,cod1EntityLinks,sizeof(before))&&!memcmp(&saved,a,sizeof(saved)));
  assert(ActorMapDetachDyingPassenger(&l,runtime,1)&&poses==1);
  assert(!cod1EntityLinkBusy&&!cod1NormalRecords[1]&&!EntityLinkOwner(&child)&&!cod1LinkTags[index].model);
  assert(a->alive&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->scriptedAux.revision==15);
  assert(!a->mapPath.releasedAux&&!a->mapPath.releasedParent.epoch&&a->mapPath.releasedLeaf==4);
  assert(!ActorMapDetachDyingPassenger(&l,runtime,1)&&poses==1);
  if(index>6)before[index-1].next=before[index].next;
  memset(before+index,0,sizeof(before[index]));
  assert(!memcmp(before,cod1EntityLinks,sizeof(before)));
  assert(cod1EntityLinkHeads[parent.slot]==(index==6?8:7));
  cod1EntityDeleteBusy=1;
  return;
 }
 assert(h->admit(&child,&l,&r)&&r.row==MAX_GENTITIES+1+parent.slot&&h->notified(&r));
#define ALTER(field) do{++(field);assert(!h->current(&r));--(field);assert(h->current(&r));}while(0)
 ALTER(a->scriptedAux.revision);ALTER(a->mapPath.releasedAux);ALTER(a->scriptedAux.record);
 ALTER(a->mapPath.releasedParent.generation);ALTER(e->owner.generation);ALTER(e->actorSerial);
 ALTER(cod1EntityLinkHeads[index]);ALTER(cod1EntityLinkParents[parent.slot].generation);
 ALTER(cod1FaceFrames[1].count);ALTER(a->goal.assignment);ALTER(r.row);ALTER(r.transaction);
 ALTER(a->customReturn.selection);ALTER(cod1MapTrees.projection[1].queued.selection);
#undef ALTER
 cod1EntityLinks[10].next=7;assert(!h->current(&r));cod1EntityLinks[10].next=0;
 assert(!FactoryRetireQuiesce(&child,&l,changedRoute,&r)&&!poses&&EntityLinkOwner(&child));
 --a->scriptedController.selectionSerial;
 assert(FactoryRetireQuiesce(&child,&l,current,&r)&&!h->current(&r));
 assert(poses==1&&!EntityLinkOwner(&child)&&!cod1LinkTags[index].model);
 assert(a->scriptedAux.revision==15&&a->scriptedAux.link==FRESH_LINK_UNATTACHED);
 unsigned cursor=cod1EntityLinkHeads[parent.slot];
 for(unsigned i=6;i<=10;i++)if(i!=index){
  assert(cursor==i+1&&EntityLinkSame(&cod1EntityLinks[i].parent,&parent));
  cursor=cod1EntityLinks[i].next;
 }
 assert(!cursor&&!FactoryRetireQuiesce(&child,&l,current,&r));
}
int main(void){
 const cod1ActorDeleteOwnerHooks_t*h=&factoryRetireHooks;
 for(unsigned index=6;index<=10;index++)for(int named=0;named<=1;named++){
  cod1ActorLease_t l;cod1ActorDeleteReceipt_t r;
  child.slot=index;
  passenger(index,named,1);
  passenger(index,named,0);
  start(index,named);
  cod1ActorRecord_t*a=cod1Actors+1;
  C1NormalRecord*n=cod1NormalRecords[1];C1EntityLink*e=cod1EntityLinks+index;
  assert(h->candidate(&child,&l)&&h->admit(&child,&l,&r)&&h->notified(&r));
  assert(h->current(&r)&&!h->commit(&r));
#define STALE(field) do{++(field);assert(!h->current(&r));--(field);assert(h->current(&r));}while(0)
  STALE(r.lease.serial);STALE(r.lease.entity.generation);STALE(r.epoch);STALE(r.receipt);STALE(r.transaction);STALE(r.row);
  STALE(n->parent.generation);STALE(n->mapSelection);STALE(n->mapIdentity);STALE(n->resources);
  STALE(a->spawnCompletion.program);STALE(a->spawnCompletion.operation);STALE(a->scriptedAux.link);STALE(a->scriptedAux.record);
  STALE(a->motion.active);STALE(a->turretMount.mounted);STALE(cod1NormalUpdate.busy);STALE(cod1EntityLinkBusy);
  STALE(e->owner.generation);STALE(e->actorSerial);STALE(e->parent.generation);STALE(cod1EntityLinkParents[parent.slot].generation);
  STALE(cod1EntityLinkHeads[child.slot]);
  unsigned tail=cod1EntityLinks[10].next;
  cod1EntityLinks[10].next=7;assert(!h->current(&r));
  cod1EntityLinks[10].next=MAX_GENTITIES+1;assert(!h->current(&r));
  cod1EntityLinks[10].next=tail;
  assert(!EntityLinkDetach(&child,1));
  assert(!FactoryRetireQuiesce(&child,&l,changed,&r)&&cod1NormalRecords[1]==n&&EntityLinkOwner(&child)&&!poses);
  --n->revision;
  assert(FactoryRetireQuiesce(&child,&l,current,&r)&&!h->current(&r));
  assert(!EntityLinkOwner(&child)&&!cod1NormalRecords[1]&&!cod1LinkTags[index].model);
  assert(poses==1&&a->scriptedAux.revision==15&&!FactoryRetireQuiesce(&child,&l,current,&r));
  unsigned cursor=cod1EntityLinkHeads[parent.slot];
  for(unsigned i=6;i<=10;i++)if(i!=index){
   assert(cursor==i+1&&EntityLinkSame(&cod1EntityLinks[i].parent,&parent));
   cursor=cod1EntityLinks[i].next;
  }
  assert(!cursor&&!h->commit(&r));
  /* Same allocation after its real detach, new native MAIN, no heap.
   * Neither the old receipt nor a stale child edge grants deletion. */
  cod1FaceFrames[1]=(C1FaceFrame){0,1,700,0,0,28,5};
  a->scriptedController.entered=a->scriptedController.initialized=a->scriptedController.initTask=1;
  {
   cod1ActorDeleteReceipt_t initial;
   cod1FaceFrames[1].tick=level.time;
   a->scriptedController.selectionSerial=0;a->scriptedController.currentSource=0;
   assert(h->admit(&child,&l,&initial)&&h->notified(&initial)&&h->current(&initial));
   assert(initial.row==MAX_GENTITIES&&initial.transaction==1&&initial.receipt==99);
   assert(FactoryRetireQuiesce(&child,&l,current,&initial)&&!h->commit(&initial));
#define STALE_INIT(x) do{++(x);assert(!h->current(&initial));--(x);assert(h->current(&initial));}while(0)
   STALE_INIT(a->scriptedController.initTask);STALE_INIT(a->scriptedController.selectionSerial);
   STALE_INIT(a->scriptedController.currentSource);STALE_INIT(a->mapPath.frame);
   STALE_INIT(cod1FaceFrames[1].tick);STALE_INIT(cod1FaceFrames[1].count);
   STALE_INIT(cod1FaceFrames[1].nextNote);STALE_INIT(cod1FaceFrames[1].open);
   STALE_INIT(cod1FaceFrames[1].suppressed);STALE_INIT(cod1ActorGoalBusy);
   STALE_INIT(cod1EntityLinkHeads[index]);STALE_INIT(cod1MapTrees.projection[1].queued.selection);
   STALE_INIT(cod1Sentients[l.sentientIndex].claimGraph);STALE_INIT(a->turretMount.claimedNode40);
   STALE_INIT(a->scriptedAux.record);STALE_INIT(a->motion.model);STALE_INIT(initial.row);
#undef STALE_INIT
   a->scriptedController.initTask=0;assert(!h->current(&initial));a->scriptedController.initTask=1;
   /* A note can force another spawn after PREPARE and before the
    * first MAIN of the victim. Only the matching unconsumed row is
    * eligible, and its receipt must not survive the end of STEP. */
   {
    C1FaceFrame*f=cod1FaceFrames+1,saved=*f;
    C1MCCursor*w=&gscFrameCursor.mapClock;C1MCRequest*q=&w->q;
    cod1ActorDeleteReceipt_t prepared;
    f->selected=1;f->lease=l;f->tick=level.time;f->gameFrame=level.framenum;
    f->open=1;f->done=0;f->frame=9;
    gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
    w->next=0;w->count=2;w->owners[1]=(C1MCPrepared){l,28};
    w->owners[0]=w->owners[1];w->owners[0].identity=17;w->owners[0].lease.entity.slot=4;
    q->stage=C1MC_STEP;q->generation=9;q->now=level.time;q->previous=level.previousTime;
    q->gameFrame=level.framenum;q->binding=gscMapClockBinding;
    q->expected=w->owners[0];q->slot=4;
    assert(!h->admit(&child,&l,&prepared));
    gscMapClockBucket=w;
    assert(h->admit(&child,&l,&prepared)&&h->notified(&prepared)&&h->current(&prepared));
    assert(!h->current(&initial)&&prepared.preparedFrame==9&&prepared.preparedIdentity==28);
    assert(FactoryRetireQuiesce(&child,&l,current,&prepared));
#define BAD_PREP(field) do{++(field);assert(!h->current(&prepared));--(field);assert(h->current(&prepared));}while(0)
    BAD_PREP(f->tick);BAD_PREP(f->gameFrame);BAD_PREP(f->frame);BAD_PREP(f->identity);
    BAD_PREP(f->count);BAD_PREP(f->nextNote);BAD_PREP(f->done);BAD_PREP(f->open);
    BAD_PREP(f->suppressed);BAD_PREP(w->owners[1].identity);BAD_PREP(w->owners[1].lease.serial);
    BAD_PREP(w->owners[1].body);BAD_PREP(w->owners[1].lease.entity.generation);
    BAD_PREP(a->scriptedController.selectionSerial);BAD_PREP(a->mapPath.frame);
    BAD_PREP(gscMapClockCall);BAD_PREP(q->generation);BAD_PREP(q->previous);BAD_PREP(q->expected.identity);
    BAD_PREP(gscFrameCursor.sessionId);BAD_PREP(gscTestStopRequested);BAD_PREP(cod1ActorGoalBusy);
    BAD_PREP(prepared.preparedFrame);BAD_PREP(prepared.preparedIdentity);
#undef BAD_PREP
    f->selected=0;assert(!h->current(&prepared));f->selected=1;
    f->open=0;assert(!h->current(&prepared));f->open=1;
    ++f->frame;++q->generation;assert(!h->current(&prepared));--f->frame;--q->generation;
    w->next=1;q->expected=w->owners[1];q->slot=(int)child.slot;
    assert(h->current(&prepared));
    gscMapClockBucket=NULL;assert(!h->current(&prepared));
    memset(&gscFrameCursor,0,sizeof(gscFrameCursor));*f=saved;
    assert(!h->current(&prepared)&&h->current(&initial));
   }
   cod1FaceFrames[1].tick=level.previousTime;
    {
     C1FaceFrame*prior=&cod1FaceFrames[1];
     C1FaceFrame saved=*prior;
     cod1ActorDeleteReceipt_t nextBucket;
     assert(!h->current(&initial));
     prior->gameFrame=level.framenum-1;prior->selected=1;prior->done=0;
     assert(h->admit(&child,&l,&nextBucket)&&h->notified(&nextBucket)&&h->current(&nextBucket));
     assert(FactoryRetireQuiesce(&child,&l,current,&nextBucket));
#define BAD_PRIOR(field) do{++(field);assert(!h->current(&nextBucket));--(field);assert(h->current(&nextBucket));}while(0)
     BAD_PRIOR(prior->gameFrame);BAD_PRIOR(prior->tick);BAD_PRIOR(prior->open);
     BAD_PRIOR(prior->count);BAD_PRIOR(prior->nextNote);BAD_PRIOR(prior->suppressed);
     BAD_PRIOR(level.framenum);BAD_PRIOR(level.previousTime);
     BAD_PRIOR(a->scriptedController.selectionSerial);BAD_PRIOR(a->mapPath.frame);
     BAD_PRIOR(cod1MapTrees.projection[1].queued.selection);
#undef BAD_PRIOR
     prior->selected=0;assert(!h->current(&nextBucket));prior->selected=1;
     prior->done=1;assert(!h->current(&nextBucket));*prior=saved;
    }
  }
  a->scriptedController.lastSelectionFrame=a->mapPath.frame=5;
  a->mapPath.goal=a->goal.assignment=2;
  a->goalGraphReceipt=100;
  a->mapPath.source=a->scriptedController.currentSource=named?GSC_MAP_COMBAT:2;
  a->scriptedController.selectionSerial=r.transaction;
  assert(!h->current(&r));
  assert(h->admit(&child,&l,&r)&&r.row==child.slot&&h->notified(&r));
  STALE(a->scriptedAux.actorSerial);STALE(a->scriptedAux.link);STALE(a->scriptedAux.record);
  STALE(a->scriptedAux.prefix);STALE(a->scriptedController.selectionSerial);
  STALE(e->owner.epoch);STALE(e->parent.epoch);STALE(e->next);STALE(e->actorSerial);STALE(e->named);
  STALE(cod1EntityLinkHeads[index]);STALE(cod1MapTrees.deferred[1].used);
  STALE(cod1FaceFrames[1].open);STALE(a->turretMount.claimedNode40);
  cod1FaceFrames[1].done=0;assert(!h->current(&r));cod1FaceFrames[1].done=1;
  STALE(a->mapPath.frame);STALE(a->mapPath.kind);STALE(a->mapPath.source);
  STALE(a->scriptedController.force250);STALE(a->scriptedController.resumed4);
  STALE(cod1MapTrees.projection[1].queued.selection);STALE(cod1GenericMapOwner.epoch);
  STALE(cod1FaceFrames[1].identity);STALE(cod1FaceFrames[1].count);STALE(cod1FaceFrames[1].nextNote);
  STALE(cod1ActorGoalBusy);STALE(a->motion.model);STALE(a->stationaryGoal);
  STALE(a->pathGraphReceipt);STALE(a->goal.assignment);
  a->mapPath.goal=3;assert(!h->current(&r)&&!strcmp(FactoryRetireProblem(&child,&l),"goal assignment"));
  a->mapPath.goal=2;
   {
    const cod1ActorRecord_t saved=*a;
    cod1ActorDeleteReceipt_t edge;
    a->scriptedController.currentSource=a->mapPath.source=GscMapTraverseKey(1);
    a->mapPath.kind=a->scriptedController.nativeClass268=1;
    assert(!h->admit(&child,&l,&edge));
    selectedEdge=1;
    assert(h->admit(&child,&l,&edge)&&h->notified(&edge)&&h->current(&edge));
    ++a->scriptedController.currentSource;assert(!h->current(&edge));--a->scriptedController.currentSource;
    ++a->mapPath.goal;assert(!h->current(&edge));--a->mapPath.goal;
    ++a->scriptedController.lastSelectionFrame;assert(!h->current(&edge));--a->scriptedController.lastSelectionFrame;
    ++cod1FaceFrames[1].count;assert(!h->current(&edge));--cod1FaceFrames[1].count;
    assert(h->current(&edge));selectedEdge=0;assert(!h->current(&edge));
    *a=saved;assert(h->current(&r));
   }
  {
   const cod1ActorRecord_t saved=*a;
   cod1ActorDeleteReceipt_t mounted;
   gun.owner=(GscEntityRef){1,6,9};gun.actor=child;gunStops=0;
   a->scriptedController.currentSource=a->mapPath.source=GSC_MAP_TURRET_FIRST;
   a->turretMount.requestedGun=gun.owner;assert(!h->admit(&child,&l,&mounted));
   a->turretMount.occupiedGun=gun.owner;a->turretMount.mounted=1;
   assert(h->admit(&child,&l,&mounted)&&h->notified(&mounted)&&!h->current(&r));
   assert(ActorRefEqual(&mounted.occupiedGun,&gun.owner));
   ++gun.actor.generation;assert(!FactoryRetireQuiesce(&child,&l,current,&mounted));--gun.actor.generation;
   ++a->turretMount.requestedGun.generation;assert(!h->current(&mounted));--a->turretMount.requestedGun.generation;
   ++cod1TurretShotBusyEpoch;assert(!h->current(&mounted));--cod1TurretShotBusyEpoch;
   ++cod1TurretAnimationOperation.busy;assert(!h->current(&mounted));--cod1TurretAnimationOperation.busy;
   ++a->turretMount.claimedNode40;assert(!h->current(&mounted));--a->turretMount.claimedNode40;
   ++mounted.occupiedGun.generation;assert(!h->current(&mounted));--mounted.occupiedGun.generation;
   assert(!gunStops&&h->current(&mounted)&&FactoryRetireQuiesce(&child,&l,current,&mounted));
   assert(gunStops==1&&!gun.actor.epoch&&!a->turretMount.mounted&&!h->current(&mounted));
   assert(!FactoryRetireQuiesce(&child,&l,current,&mounted)&&gunStops==1);
   *a=saved;assert(h->current(&r));
  }
  /* The spawner reclaims a detached corpse long after the damage
   * notification. The selected death MAIN outlives its old goal. */
  {
   cod1ActorRecord_t saved=*a;
   cod1ActorDeleteReceipt_t route=r;
   cod1SentientRecord_t*s=cod1Sentients+l.sentientIndex;
   a->alive=0;
   assert(!h->candidate(&child,&l)&&!h->current(&route));
   a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_DEATH;
   deathSource=1;a->scriptedController.timer28=400;
   a->nativeData.entity.nativeContents=CONTENTS_CORPSE;
   assert(!h->candidate(&child,&l));
   /* A second forced spawn can take a fallen combat owner before
    * its death timer detaches the enemy, path or team. */
   {
    C1FaceFrame*f=cod1FaceFrames+1;
    cod1ActorScriptedController_t*m=&a->scriptedController;
    cod1SentientRecord_t*enemy=cod1Sentients+1-l.sentientIndex;
    cod1SentientRecord_t before=*s,peer=*enemy;
    cod1ActorDeleteReceipt_t dying;
    unsigned char*p=(unsigned char*)a->defaults.pathWords;
    int previous=level.previousTime,now=level.time;
    s->enemyKnown=s->defaults.team=1;
    level.time=109400;level.previousTime=f->tick=109350;
    m->base_entered_ms=109150;m->timer2c=109200;m->timer34=109700;
    a->nativeData.entity.nativeContents=COD1_SPATIAL_ACTOR_CONTENTS;
    a->combat.active=1;a->combat.enemy=s->enemy=enemyRef;
    enemy->nativeAttackers3c=1;
    a->pathGraphReceipt=a->goalGraphReceipt;
    C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,4);
    assert(h->candidate(&child,&l)&&h->admit(&child,&l,&r)&&h->notified(&r));
    assert(!h->current(&route)&&r.row==2*MAX_GENTITIES+3);
    STALE(a->nativeData.entity.nativeContents);STALE(m->timer28);STALE(m->timer2c);
    STALE(m->timer34);STALE(m->base_entered_ms);STALE(f->tick);STALE(f->frame);
    STALE(m->lastSelectionFrame);STALE(a->pathGraphReceipt);STALE(a->grenadePreparation.busy);
    STALE(a->turretMount.claimedNode40);STALE(s->rawGoal.node0040);STALE(s->claimGraph);
    STALE(a->combat.enemy.generation);STALE(s->enemy.slot);STALE(r.lease.serial);STALE(r.row);
    s->enemyKnown=0;assert(!h->current(&r));s->enemyKnown=1;
    s->defaults.team=4;assert(!h->candidate(&child,&l));s->defaults.team=1;
    enemy->nativeAttackers3c=0;assert(!h->current(&r));enemy->nativeAttackers3c=1;
    a->combat.enemy=s->enemy=child;assert(!h->current(&r));
    a->combat.enemy=s->enemy=enemyRef;++s->enemy.generation;++a->combat.enemy.generation;
    assert(!h->current(&r));a->combat.enemy=s->enemy=enemyRef;
    C1PFSetShort(p,0x380,5);assert(!h->current(&r));C1PFSetShort(p,0x380,2);
    C1PFSetShort(p,0x382,33);assert(!h->current(&r));C1PFSetShort(p,0x382,4);
    assert(FactoryRetireQuiesce(&child,&l,current,&r)&&h->current(&r));
    assert(ActorRefEqual(&s->enemy,&enemyRef)&&ActorRefEqual(&a->combat.enemy,&enemyRef));
    assert(enemy->nativeAttackers3c==1&&C1PFShort(p,0x380)==2);
    a->dobj.present=0;
    assert(FactoryRetireTopology(&child,&l)&&!h->current(&r));
    a->dobj.present=1;dying=r;
    a->combat.active=0;a->combat.enemy=s->enemy=(GscEntityRef){0};
    C1PFSetShort(p,0x380,0);C1PFSetShort(p,0x382,0);a->pathGraphReceipt=0;
    for(int age=-1;age<=800;age++){
     level.previousTime=f->tick=m->base_entered_ms+age;
     level.time=f->tick+50;
     a->nativeData.entity.nativeContents=COD1_SPATIAL_ACTOR_CONTENTS;
     assert(h->candidate(&child,&l)==(age>=0&&age<500));
     a->nativeData.entity.nativeContents=CONTENTS_CORPSE;
     assert(h->candidate(&child,&l)==(age>=500&&age<800));
    }
    m->timer28=401;s->defaults.team=4;
    assert(h->candidate(&child,&l)&&!h->current(&dying));
    assert(h->admit(&child,&l,&r)&&h->current(&r));
    m->timer28=400;s->defaults.team=1;--level.previousTime;--f->tick;
    assert(h->candidate(&child,&l)&&!h->current(&r));
    *enemy=peer;*s=before;level.time=now;level.previousTime=f->tick=previous;
   }
   a->scriptedController.timer28=401;assert(!h->candidate(&child,&l));
   s->defaults.team=4;
   assert(h->candidate(&child,&l)&&!h->current(&route));
   assert(h->admit(&child,&l,&r)&&r.row==2*MAX_GENTITIES+2&&h->notified(&r));
   assert(!DeleteTransactionTopology(&child,&l)&&FactoryRetireTopology(&child,&l));
   STALE(a->nativeData.entity.nativeContents);STALE(a->scriptedController.timer28);
   STALE(a->mapPath.source);STALE(a->scriptedController.currentSource);STALE(a->mapPath.goal);
   STALE(a->scriptedController.selectionSerial);STALE(a->scriptedController.lastSelectionFrame);
   STALE(a->modelBusy);STALE(a->modelMethodBusy);STALE(a->motion.model);STALE(a->dobj.busy);
   STALE(a->stationaryGoal);STALE(a->pathGraphReceipt);STALE(a->combat.enemy.epoch);
   STALE(s->defaults.team);STALE(s->enemy.epoch);STALE(s->rawGoal.node0040);STALE(s->claimGraph);
   STALE(a->turretMount.claimedNode40);STALE(a->turretMount.mounted);
   STALE(a->scriptedAux.record);STALE(a->scriptedAux.link);STALE(e->owner.epoch);
   STALE(cod1EntityLinkHeads[index]);STALE(cod1MapTrees.projection[1].queued.selection);
   STALE(cod1FaceFrames[1].frame);STALE(cod1FaceFrames[1].count);STALE(cod1FaceFrames[1].nextNote);
   STALE(cod1FaceFrames[1].open);STALE(cod1ActorGoalBusy);STALE(cod1GenericMapOwner.epoch);
   C1PFSetShort((unsigned char*)a->defaults.pathWords,0x380,1);assert(!h->current(&r));
   C1PFSetShort((unsigned char*)a->defaults.pathWords,0x380,0);
   deathSource=0;assert(!h->current(&r));deathSource=1;
   assert(FactoryRetireQuiesce(&child,&l,current,&r)&&h->current(&r));
   a->dobj.present=0;
   assert(FactoryRetireTopology(&child,&l)&&!h->current(&r));
   ++l.serial;assert(!FactoryRetireTopology(&child,&l));--l.serial;
   *a=saved;s->defaults.team=0;deathSource=0;
   assert(!h->current(&r)&&h->current(&route));r=route;
  }
  /* Goal radius can resume delete before the last path segment is consumed. */
  unsigned char*p=(unsigned char*)a->defaults.pathWords;
  a->pathGraphReceipt=100;
  C1PFSetShort(p,0x382,4);
  for(int count=1;count<=2;count++){
   C1PFSetShort(p,0x380,count);
   assert(h->current(&r));
   C1PFSetShort(p,0x386,count);assert(!h->current(&r));C1PFSetShort(p,0x386,0);
   STALE(a->pathGraphReceipt);
  }
  assert(!FactoryRetireProblem(&child,&l));
  cod1EntityLinkHeads[index]=2;
  assert(!strcmp(FactoryRetireProblem(&child,&l),"route child links"));
  cod1EntityLinkHeads[index]=0;
  C1NormalRecord stray={0};cod1NormalRecords[1]=&stray;assert(!h->current(&r));cod1NormalRecords[1]=NULL;
  int savedSource=a->scriptedController.currentSource;
  a->scriptedController.currentSource=4;assert(!h->current(&r));
  a->scriptedController.currentSource=GSC_MAP_DEATH;assert(!h->current(&r));
  a->scriptedController.currentSource=GSC_MAP_TURRET_FIRST;assert(!h->current(&r));
  a->scriptedController.currentSource=savedSource;
  cod1SentientRecord_t*s=cod1Sentients+l.sentientIndex;
  s->claimGraph=100;assert(!h->current(&r)&&!strcmp(FactoryRetireProblem(&child,&l),"route stale claim"));
  s->rawGoal.node0040=48;assert(!h->current(&r));
  a->turretMount.claimedNode40=1;assert(h->current(&r));
  STALE(s->claimGraph);STALE(s->rawGoal.node0040);
  /* A resumed goal waiter can be the yielding actor or a later row.
   * Only the active bucket owns either prepared clock. */
  C1MCCursor*w=&gscFrameCursor.mapClock;C1MCRequest*q=&w->q;
  C1FaceFrame*f=cod1FaceFrames+1;
  f->selected=1;f->lease=l;f->tick=level.time;f->gameFrame=level.framenum;
  f->open=1;f->done=0;f->frame=6;
  gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
  w->next=0;w->count=2;w->owners[1]=(C1MCPrepared){l,28};
  w->owners[0]=w->owners[1];w->owners[0].identity=17;w->owners[0].lease.entity.slot=4;
  q->stage=C1MC_STEP;q->generation=6;q->now=level.time;q->previous=level.previousTime;
  q->gameFrame=level.framenum;q->binding=gscMapClockBinding;
  q->expected=w->owners[0];q->slot=4;
  assert(!h->current(&r));
  gscMapClockBucket=w;
  assert(h->current(&r)&&ActorMapPreparedState(&w->owners[1])==1);
  STALE(f->tick);STALE(f->gameFrame);STALE(f->frame);STALE(f->suppressed);
  STALE(f->count);STALE(f->nextNote);STALE(f->done);STALE(f->open);
  STALE(gscMapClockCall);STALE(w->owners[1].identity);STALE(w->owners[1].lease.serial);
  STALE(w->owners[1].lease.entity.generation);STALE(w->owners[1].body);
  STALE(q->binding.resources.look);STALE(gscFrameCursor.sessionId);
  STALE(q->expected.identity);STALE(q->generation);STALE(q->previous);STALE(gscTestStopRequested);
  if(named){w->next=1;q->expected=w->owners[1];q->slot=(int)child.slot;}
  assert(h->current(&r));
  /* A delayed death waiter can wake on either the current or a later
   * prepared row. It owns neither an expired bucket nor a pending note. */
  {
   cod1ActorRecord_t saved=*a;
   cod1ActorDeleteReceipt_t route=r;
   cod1SentientRecord_t living=*s;
   memset(s,0,sizeof(*s));s->defaults.team=4;
   a->alive=0;deathSource=1;a->scriptedController.timer28=401;
   a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_DEATH;
   a->nativeData.entity.nativeContents=CONTENTS_CORPSE;
   a->turretMount.claimedNode40=0;a->pathGraphReceipt=0;
   C1PFSetShort(p,0x380,0);C1PFSetShort(p,0x382,0);
   assert(!h->current(&route)&&h->admit(&child,&l,&r)&&h->current(&r));
   STALE(f->tick);STALE(f->gameFrame);STALE(f->frame);STALE(f->suppressed);
   STALE(f->count);STALE(f->nextNote);STALE(f->done);STALE(f->open);
   STALE(gscMapClockCall);STALE(w->owners[1].identity);STALE(w->owners[1].lease.serial);
   STALE(w->owners[1].body);STALE(q->generation);STALE(q->binding.resources.look);
   STALE(a->scriptedController.timer28);STALE(s->defaults.team);STALE(a->pathGraphReceipt);
   gscMapClockBucket=NULL;assert(!h->current(&r));gscMapClockBucket=w;
   assert(FactoryRetireQuiesce(&child,&l,current,&r)&&h->current(&r));
   /* An open clock at age 500 still has the previous 450 ms body.
    * Only the owner of the prepared row can retire it. */
   a->scriptedController.timer28=400;
   a->scriptedController.base_entered_ms=250;
   a->scriptedController.timer2c=300;a->scriptedController.timer34=800;
   s->defaults.team=2;s->enemyKnown=1;
   assert(!h->candidate(&child,&l));
   a->nativeData.entity.nativeContents=COD1_SPATIAL_ACTOR_CONTENTS;
   assert(h->candidate(&child,&l)&&!h->current(&r));
   assert(h->admit(&child,&l,&r)&&h->current(&r));
   STALE(w->owners[1].lease.serial);STALE(f->tick);STALE(f->gameFrame);
   STALE(q->generation);STALE(f->nextNote);STALE(f->count);STALE(f->suppressed);
   assert(FactoryRetireQuiesce(&child,&l,current,&r)&&h->current(&r));
   *a=saved;*s=living;deathSource=0;r=route;
   assert(h->current(&r));
  }
  assert(!FactoryRetireQuiesce(&child,&l,changedRoute,&r));
  --a->scriptedController.selectionSerial;
  assert(FactoryRetireQuiesce(&child,&l,current,&r)&&h->current(&r));
  assert(poses==1&&a->scriptedAux.revision==15&&s->rawGoal.node0040==48&&!h->commit(&r));
  memset(s,0,sizeof(*s));
  retired=1;assert(!h->commit(&r));cod1GenericActors[1].used=0;
  assert(!h->commit(&r));cod1ActorXAnim[1].identity=0;assert(h->commit(&r));
  gscMapClockBucket=NULL;retained=1;
  ActorFaceFrameRetire(1,&parent);
  assert(f->identity==28&&ActorMapPreparedState(&w->owners[1])==-1);
  ActorFaceFrameRetire(1,&child);
  assert(f->identity==0&&ActorMapPreparedState(&w->owners[1])==-1);
  retained=0;
  assert(!ActorMapPreparedState(&w->owners[1]));
  f->identity=99;assert(!ActorMapPreparedState(&w->owners[1]));
  f->identity=28;assert(ActorMapPreparedState(&w->owners[1])==-1);
 }
 for(unsigned i=6;i<=10;i++)for(int cause=0;cause<=32;cause++){
   unlinkCase(i,cause,0);unlinkCase(i,cause,3);if(!cause)unlinkCase(i,cause,4);
   if(cause<14||cause==17||cause==23||cause==24||cause==27||cause==29)unlinkCase(i,cause,6);
   if(!cause||cause==17||cause==21||cause==23||cause==24||cause==26||cause==27||cause==29)
    unlinkCase(i,cause,5);
   if(!cause||(cause>=14&&cause!=22)){
    unlinkCase(i,cause,1);unlinkCase(i,cause,2);
   }
 }
 for(unsigned i=6;i<=10;i++)unlinkCase(i,0,7);
 puts("PASS 5 vehicle transfers, 5 seat adjustments, zero and nonzero offsets, 40 failed attaches and 5 missing unlinks");
 for(int ended=0;ended<=1;ended++){
  for(unsigned i=6;i<=10;i++)firstLinkCase(i,0,ended);
  for(int cause=1;cause<=(ended?50:44);cause++)firstLinkCase(8,cause,ended);
 }
 puts("PASS 10 first passenger links, live and completed records, 94 failures and one parent delta");
 puts("PASS explicit unlink retains world pose and animation across 5 list positions and 160 failures");
 puts("PASS current and later clock rows, drained notes, 190 invalidations, retired actor and reused index");
 puts("PASS 10 routed Actor retirements, stale selections, busy frames, stray links and cover ownership");
 puts("PASS death retirement before and after Sentient detach, 500/800 ms limits, retained enemy and path, open clocks");
 puts("PASS 10 linked Actor retirements, stale records, parent lists and real release before detach");
 puts("PASS 5 unbound MAIN retirements after real unlink, stale bindings and callback changes");
 puts("PASS 10 attached passengers after POP, parent revision and receipt changes, sibling preservation");
 puts("PASS 10 lethal hits after POP, empty record, exact parent and sibling preservation");
 puts("PASS 5 fatal queued replacements, 35 failed unlinks preserve the pending record");
 puts("PASS 5 explicit queued unlinks, 90 failed unlinks preserve both revisions");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    links = (HOST / "g_cod1_entity_links.inc").read_text(encoding="utf-8")
    records = (HOST / "g_cod1_actor_scripted_record.inc").read_text(encoding="utf-8")
    owner = (HOST / "g_cod1_entity_delete_factory_actor.inc").read_text(encoding="utf-8")

    def routine(source, name):
        start = source.index("\nstatic " + name + "(") + 1
        return source[start:source.index("\n}", start) + 2]

    eq = links[links.index("static int EntityLinkSame("):links.index("static int ScriptMotionParent(")]
    record_type = records[records.index("typedef struct {"):records.index("} C1NormalRecord;") + len("} C1NormalRecord;")]
    host = ROOT / "src/game/gsc_host"
    mapping = (host / "g_cod1_actor_map_record.inc").read_text(encoding="utf-8")
    update = (host / "g_cod1_actor_map_update.inc").read_text(encoding="utf-8")
    queued = (host / "g_cod1_actor_map_queued.inc").read_text(encoding="utf-8")
    custom = (host / "g_cod1_actor_custom_select.inc").read_text(encoding="utf-8")
    code = CHECK.replace("@RECORD@", record_type).replace("@EQUAL@", eq).replace("@OWNERS@", "\n".join([
        routine(links, "int EntityLinkDetachChecked"), routine(links, "int EntityLinkDetach"),
        routine(update, "int ActorMapRecordTracks"), routine(queued, "int ActorMapDisarmedLeaf"),
        routine(update, "int ActorMapRegisteredLeaf"), routine(update, "int ActorMapLiveRecord"),
        routine(mapping, "int ActorMapFirstParent"), routine(mapping, "int ActorMapFirstRecord"),
        routine(mapping, "int ActorMapUnlinkOwner"),
        routine(mapping, "int ActorMapUnlinkRecord"), routine(records, "void ActorNormalReleaseOwned"),
        routine(mapping, "int ActorMapReleaseRecordEdge"), routine(mapping, "int ActorMapRetireLinkedRecord"),
        routine(mapping, "int ActorMapDetachDyingRecord"), routine(custom, "int ActorLinkedBaseCurrent"), owner,
        routine(mapping, "int ActorMapDetachDyingPassenger")]))
    ready = (host / "g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    code = code.replace("@ROUTE_OWNER@", routine(ready, "const char*ActorMapRunningGoalProblem"))
    header = (host / "g_cod1_map_clock.h").read_text(encoding="utf-8")
    driver = (host / "g_cod1_map_clock_driver.inc").read_text(encoding="utf-8")
    clock = (host / "g_cod1_actor_map_clock.inc").read_text(encoding="utf-8")
    face = (HOST / "g_cod1_actor_face_frame.inc").read_text(encoding="utf-8")
    code = code.replace("@CLOCK_TYPES@", header[header.index("typedef struct {"):header.index("int G_Cod1BodyNoteCurrent(")])
    code = code.replace("@CLOCK_PARTIAL@", driver[driver.index("static const C1MCCursor *gscMapClockBucket"):
                                                   driver.index("static int GscMapRunCurrentBucket(")])
    code = code.replace("@CLOCK_STATE@", routine(clock, "int ActorMapPreparedState"))
    code = code.replace("@CLOCK_RETIRE@", routine(face, "void ActorFaceFrameRetire"))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cases.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/I", HOST.parent,
                        "/I", ROOT / "src/game", *flags,
                        "cases.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cases.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
