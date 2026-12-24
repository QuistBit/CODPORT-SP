/* The native type-10 due handler belongs to the entity visit, after VM
 * advancement. A budget break resumes at the next owner in g_main. */
#include "../bg_cod1_turret_initial_pose14.h"
typedef struct {
 C1TRecord *live,gun;
 C1TARecord animation;
 gentity_t body;
 uint64_t program,bank,epoch;
 int now,frame,previous;
} C1TMapTurn;
static int TurretTurnScope(const C1TMapTurn*t){
 return t->epoch&&cod1TurretFrameBusyEpoch==t->epoch&&t->epoch==cod1EntityEpoch&&
   cod1EntityReady&&!level.spawning&&!level.restarted&&level.framenum==t->frame&&
   t->now==level.time&&t->previous==level.previousTime&&t->program==cod1GenericMapOwner.program&&
   t->bank==cod1GenericMapPeer&&TurretMapGunSelected()&&cod1TurretResourceEpoch==t->epoch&&
   !cod1TurretBusy&&!cod1TurretAnimationOperation.busy&&TurretFind(&t->gun.owner)==t->live;
}
static void TurretTurnRead(C1TMapTurn*t){
 t->gun=*t->live;
 t->body=g_entities[t->gun.owner.slot];
 t->animation=cod1TurretAnimations[t->live-cod1Turrets];
}
static int TurretTurnCurrent(void*ctx){
 const C1TMapTurn*t=ctx;
 return TurretTurnScope(t)&&!memcmp(t->live,&t->gun,sizeof(t->gun))&&
   !memcmp(g_entities+t->gun.owner.slot,&t->body,sizeof(t->body))&&
   !memcmp(cod1TurretAnimations+(t->live-cod1Turrets),&t->animation,sizeof(t->animation));
}
/* GAME22630 sees tag_aim first, then tag_butt, on the same prepared
 * local skeleton. Missing tags end the scheduled turn before tracing. */
static int TurretTurnRestPlan(const C1TMapTurn*t,C1TI14Plan*plan){
 const c1tpStaticPose_t*p=&t->gun.pose;
 int pair[2]={-1,-1};
 if(t->gun.poseTick!=t->now||p->bones!=13||p->bones!=cod1TurretModel.skeleton.boneCount)return -1;
 for(unsigned j=0;j<2;j++){
  const char*name=j?"tag_butt":"tag_aim";
  for(unsigned i=0;i<p->bones;i++)if(!strcmp(cod1TurretModel.skeleton.boneName[i],name)){
   if(pair[j]>=0)return -1;
   pair[j]=(int)i;
  }
  if(pair[j]<0)return 0;
 }
 return C1TI14_Prepare(t->body.r.currentOrigin,t->body.r.currentAngles,
          p->p[pair[0]],p->p[pair[1]],plan)?1:-1;
}
static int TurretTurnFirst(C1TMapTurn*t){
 C1TI14Plan plan;
 cod1SpatialTraceQuery_t q={0},sent;
 trace_t hit;
 int state=TurretTurnRestPlan(t,&plan);
 if(state<=0)return !state&&TurretTurnCurrent(t);
 q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.contentsMask=0x11;q.passEntity[0]=(int)t->gun.owner.slot;q.passEntity[1]=ENTITYNUM_NONE;
 memcpy(q.start,plan.start,12);
 for(int i=0;i<31;i++){
  if(!TurretTurnCurrent(t))return 0;
  memcpy(q.end,plan.end[i],12);sent=q;
  memset(&hit,0xff,sizeof(hit));
  if(trap_Cod1SpatialPointTrace(&sent,&hit)!=COD1_SPATIAL_OK||
     !TurretTurnCurrent(t)||memcmp(&sent,&q,sizeof(q))||
     !(hit.fraction>=0&&hit.fraction<=1))return 0;
  if(hit.fraction<1){
   t->live->restPitch=plan.pitch[i]; /* Includes the negative zero at i=0. */
   return 1;
  }
 }
 return 1;
}
static int TurretPlacedDue(C1TRecord*r,int next,int handler){
 C1TMapTurn turn;
 int ok;
 turn.live=r;turn.epoch=r->owner.epoch;turn.now=level.time;
 turn.previous=level.previousTime;turn.frame=level.framenum;
 turn.program=cod1GenericMapOwner.program;turn.bank=cod1GenericMapPeer;
 cod1TurretFrameBusyEpoch=turn.epoch;
 r->due=next;r->handler=handler;
 ok=TurretPrepare(r,turn.now);
 if(ok){
  TurretTurnRead(&turn);
  ok=TurretTurnCurrent(&turn)&&TurretTurnFirst(&turn)&&TurretTurnScope(&turn);
 }
 if(cod1TurretFrameBusyEpoch==turn.epoch)cod1TurretFrameBusyEpoch=0;
 return ok;
}
int G_Cod1TurretPlacedTurn(gentity_t*e){
 C1TRecord*r;
 GscEntityRef ref;
 unsigned contents;
 int next,handler,ready;
 if(!e||!e->classname||e->s.eType!=ET_GENERAL||
    (Q_stricmp(e->classname,"misc_mg42")&&Q_stricmp(e->classname,"misc_turret"))||
    !TurretMapGunSelected())return 1;
 if(!G_Cod1EntityCapture(e,&ref))return 0;
 r=TurretFind(&ref);
 if(!r)return 1; /* Dynamic spawns have their own owner and clock. */
 if(r->handler==12)return 1;
 ready=C1TI14_Schedule(level.time,r->due,r->handler,&next,&handler);
 if(ready<=0)return !ready;
 if(cod1TurretFrameBusyEpoch||!G_Cod1TurretNavigationMask(&ref,&contents)||contents!=0x200004u||
    !TurretMapGunSelected()||r!=TurretFind(&ref)||r->handler!=13)return 0;
 return TurretPlacedDue(r,next,handler);
}
