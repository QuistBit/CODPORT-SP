"""Spawn a script model in one GSC module and operate on it in a second one."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import GAME, routine, extract
from run_campaign_sound_blend_test import support
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

SERVICES = r"""
#include <stdarg.h>
static int calls,mode;
void G_SetAngle(gentity_t*e,vec3_t v){VectorCopy(v,e->r.currentAngles);}
int G_Cod1GscTestCarbineSpawnAllowed(const char*s){return 0;}
static int G_Cod1ItemLifecycleSetAngles(const GscEntityRef*r,const float*o,char*e,size_t n){abort();return 0;}
static uint64_t scriptModelSerial;
static int g_cod1MapEntities=1,g_cod1ScriptModelCacheRetired,g_cod1ScriptModelCacheEpoch=1;
static char g_cod1ScriptModelPaths[MAX_MODELS][MAX_QPATH];
static int warnings,warningFault,unlinked;
static GscEntityRef warningOwner;
vmCvar_t g_debugMove;
int VectorCompare(const vec3_t a,const vec3_t b){return !memcmp(a,b,sizeof(vec3_t));}
void trap_UnlinkEntity(gentity_t *e){assert(e->r.linked);e->r.linked=qfalse;unlinked++;}

@PLACED@
@BRUSH@

/* The fixture starts at the typed dispatch record, then runs the actual
 * constructors. A model without a path projection can still own a thread. */
static void bspOwner(const GscEntityRef*q,int kind){
 gentity_t*e=g_entities+q->slot;
 C1PathEntityRecord*r=cod1PathEntities+q->slot;
 memset(r,0,sizeof(*r));r->birth=2;r->kind=kind==1?7:1;r->entity=*q;
 e->r.linked=qtrue;
 level.spawning=qtrue;
 if(kind==1)Cod1PathEntityModelBorn(e,q);
 else Cod1PathEntityOriginBorn(e,q);
 level.spawning=qfalse;
 assert(r->modelThread==kind&&G_Cod1PlacedModelThreadCurrent(q,q->generation));
}
static void bspSpawn(int kind){
 gentity_t*e=G_Spawn();
 GscEntityRef q={cod1EntityEpoch,SLOT,cod1EntityGeneration[SLOT]};
 e->classname=kind==1?"script_model":"script_origin";
 e->targetname="sample";
 e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
 if(kind==1){
  e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
  e->model="xmodel/probe";e->s.modelindex=7;
  strcpy(g_cod1ScriptModelPaths[7],e->model);
  VectorSet(e->s.angles2,1,1,1);
 }
 bspOwner(&q,kind);
 assert(cod1PathEntities[SLOT].birth==3);
}
static int G_Cod1ScriptFrameEntered(void){return 1;}
static int EntityVisibilityPlaced(const GscEntityRef*r){return 0;}
typedef struct {GscEntityRef entity;} cod1ActorLease_t;
static GscEntityRef liveActor;
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*out){
 out->entity=*r;
 return r->epoch==liveActor.epoch&&r->slot==liveActor.slot&&r->generation==liveActor.generation;
}
static int liveVehicle,retainedVehicle;
#define G_Cod1VehicleThreadRead(r,c) (liveVehicle&&(r)->slot==SLOT)
#define G_Cod1VehicleBodyPublished(r) (retainedVehicle&&(r)->slot==SLOT)
static int ScriptItemSetVisible(const GscEntityRef*r,int visible){return 0;}
static void ActorNativeStaticInvalidateSource(const GscEntityRef*r){assert(EntityValidate(NULL,r));calls++;}
#define G_Cod1VehicleSetModel(...) (abort(),0)
#define G_Cod1TurretFactoryOwns(q) 0
#define G_Cod1TurretFactoryMovable(q) 0
#define G_Cod1TurretFactoryMove(q,o,a,i) 0
static int G_Cod1TurretFactorySetModel(const GscEntityRef*r,const char*path,char*error,size_t n){return -1;}
#define EntityPlayerAngles(...) (abort(),0)
#define EntityBrushPose(...) (abort(),0)
static int ScriptModelFilePresent(const char *path){return !strcmp(path,"xmodel/probe");}
static int starting,preparedModels,prepareFault;
int G_Cod1MapModelStarting(uint64_t epoch){return starting&&epoch==cod1EntityEpoch;}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t *request){
 assert(starting&&request->version==COD1_PRECACHE_VERSION&&request->bytes==sizeof(*request));
 assert(!strcmp(request->name,"xmodel/probe")&&scriptModelThreads[SLOT].loading);
 ++preparedModels;
 if(prepareFault==1)return 0;
 if(prepareFault==2)return COD1_PRECACHE_MODELS+1;
 if(prepareFault==3)starting=0;
 if(prepareFault==4)level.time++;
 if(prepareFault==5)cod1EntityGeneration[SLOT]++;
 return COD1_PRECACHE_MODELS;
}
static int G_Cod1ScriptModelResolve(const char*path,const char**out){
 assert(!strcmp(path,"xmodel/probe"));*out="xmodel/probe";return 7;
}
/* Stand in only for the server topology registration. Use production
 * allocation, model, tree ownership, VM, role checks and deletion. */
static int ScriptTreeRefresh(const GscEntityRef*r,ScriptModelThreadOwner*m){
 const gentity_t*e=g_entities+r->slot;
 assert(C1SM_DroneShape(e)&&m->tree.key.lease&&e->s.modelindex==7);
 m->tree.topology=13;m->tree.revision++;return 1;
}
static int G_Cod1DisableGrenadeBounce(const GscEntityRef*r){abort();return 0;}
static int G_Cod1EnableGrenadeTouchDamage(const GscEntityRef*r){abort();return 0;}
#include "gsc_host/g_cod1_model_flags.inc"
"""

CHECK = r"""
static int cert(uint64_t e){return e==cod1EntityEpoch;}
void QDECL G_DPrintf(const char*fmt,...){
 char s[160];va_list ap;
 va_start(ap,fmt);vsnprintf(s,sizeof(s),fmt,ap);va_end(ap);
 assert(strstr(s,"solid/notsolid")&&strstr(s,g_entities[SLOT].classname));
 warnings++;
 if(warningFault==1)g_entities[SLOT].flags^=FL_NODRAW;
 if(warningFault==2)
  assert(!G_Cod1R200CollisionHost()->solid(NULL,&warningOwner,0,NULL,0,lease,&active));
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 assert(!strcmp(a,"sample")&&!strcmp(b,"targetname")&&g_entities[SLOT].inuse);
 *e=cod1PathEntities[SLOT].entity;*f=1;return 1;
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int k,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int emit(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int hud(void*u,const GscHudElemRequest*q,GscHudElemResult*r,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int check(void*u,const GscHudElemRef*r,int t,int*a,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int retire(void*u,uint64_t id,char*e,size_t n){return 1;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/group.gsc")){
  text="main(){d=spawn(\"script_model\",(0,0,0));maps\\flight::deploy(d);d delete();}";
  if(mode==1)text="main(){d=spawn(\"script_origin\",(0,0,0));maps\\flight::deploy(d);}";
  if(mode==4||mode==5)text="main(){d=getent(\"sample\",\"targetname\");maps\\flight::deploy(d);}";
 }
 if(!strcmp(path,"maps/flight.gsc")){
  text="deploy(d){d lockLightVis();d makeFakeAI();d setModel(\"xmodel/probe\");"
       "d hide();d notsolid();d.angles=(0,53,0);d setOrigin((2,3,4));wait .05;d solid();d unlockLightVis();d show();d makeFakeAI();wait .05;}";
  if(mode==3)text="deploy(d){d MakeFakeAI(mark(d));wait .05;}mark(d){d lockLightVis(4);return 3;}";
  if(mode==4||mode==5)text="deploy(d){d hide();d notsolid();wait .05;d solid();d show();wait .05;}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,EntitySetOrigin,EntityValidate,EntitySpawn,EntitySpawnWithFlags};
 GscEntityAccessHost access={NULL,EntitySetModel,EntityGetOrigin,EntityGetAngles,EntitySetAngles};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,emit,emit};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={cod1EntityEpoch,cert};
 GscHudElemHost h={NULL,hud,check,retire};
 GscEntityDeleteHost del={NULL,EntityDeleteInvoke};
 GscEntityCollisionHost collision=*G_Cod1R200CollisionHost();
 GscSession*s;
 uint64_t id=0;
 int ok;
 gentity_t*e=g_entities+SLOT;
 ScriptModelThreadOwner*r=scriptModelThreads+SLOT;
 starting=1;preparedModels=prepareFault=0;
 mode=bad;calls=linked=unlinked=freed=fault=warnings=warningFault=0;level.time=700;
 if(bad==4||bad==5)bspSpawn(bad-3);
 controls.setorigin=EntitySetOrigin;controls.setvisible=EntitySetVisible;
 if(bad==2)collision.make_fake_ai=NULL;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d case=%d calls=%d %s\n",#call,stack,bad,calls,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r198_entity_operations(s,&del,error,sizeof(error)));
 MUST(gsc_session_select_startup_hud(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_r200_entity_collision(s,&collision,error,sizeof(error)));
 MUST(gsc_session_select_connectpaths(s,collision.notsolid));
 MUST(gsc_session_select_disconnectpaths(s,collision.notsolid));
 MUST(gsc_session_load(s,"maps/group.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 if(bad==4||bad==5){
  const int kind=bad-3;
  const C1PathEntityRecord*p=cod1PathEntities+SLOT;
  MUST(ok&&warnings==1&&(e->flags&FL_NODRAW)&&!linked&&!unlinked&&!calls);
  MUST(e->r.linked&&!e->r.contents&&!e->s.solid&&!e->s.eFlags);
  MUST(p->modelThread==kind&&p->nativeContents==(kind==1?C1SM_MODEL_CONTENTS:0));
  MUST(G_Cod1PlacedModelThreadCurrent(&p->entity,p->entity.generation));
  level.time+=50;MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
  MUST(warnings==2&&!(e->flags&FL_NODRAW)&&!linked&&!unlinked&&!calls);
  MUST(!memcmp(&e->r,&p->shape,sizeof(e->r))||kind==2);
  MUST(p->modelThread==kind&&p->nativeContents==(kind==1?C1SM_MODEL_CONTENTS:0));
  MUST(G_Cod1PlacedModelThreadCurrent(&p->entity,p->entity.generation));
  level.time+=50;MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
  G_FreeEntity(e);
 }else if(bad==1||bad==2){
  MUST(!ok&&strstr(error,"makeFakeAI")&&!calls&&!linked&&!e->r.contents);
  MUST(e->s.eFlags==C1SM_LOCK_LIGHT_VIS);
  G_FreeEntity(e);
 }else{
  MUST(ok&&C1SM_DroneShape(e)&&e->s.eFlags==(C1SM_LOCK_LIGHT_VIS|C1SM_FAKE_AI));
  MUST(!e->client&&!e->aiCharacter&&!e->takedamage&&G_Cod1RuntimeScriptContents(&r->owner)==0xa080);
  if(!bad){
   MUST(preparedModels==1&&warnings==1&&linked==4&&e->r.currentAngles[1]==53&&calls==2&&e->s.modelindex==7&&e->flags&FL_NODRAW);
   MUST(G_Cod1ScriptTreeCurrent(&r->owner,&r->tree)&&e->r.currentOrigin[2]==4);
   level.time+=50;MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
   MUST(e->inuse&&C1SM_DroneShape(e)&&e->s.eFlags==C1SM_FAKE_AI&&!(e->flags&FL_NODRAW));
   MUST(warnings==2&&linked==5&&calls==3&&G_Cod1ScriptTreeCurrent(&r->owner,&r->tree));
  }else MUST(linked==1&&calls==1);
  level.time+=50;MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
  MUST(freed==1&&!e->inuse&&!EntityValidate(NULL,&r->owner));
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 starting=0;
}
static void precacheGuards(void){
 char why[256];
 const float zero[3]={0};
 gentity_t*e=g_entities+SLOT;
 ScriptModelThreadOwner*r=scriptModelThreads+SLOT;
 GscEntityRef q={0};
 GscEntityWorldAction make=G_Cod1R200CollisionHost()->make_fake_ai;
 for(prepareFault=0;prepareFault<=5;prepareFault++){
  fault=linked=calls=preparedModels=0;
  starting=prepareFault!=0;
  assert(EntitySpawn(NULL,"script_model",zero,&q,why,sizeof(why)));
  assert(make(NULL,&q,9,why,sizeof(why),lease,&active));
  assert(EntitySetModel(NULL,&q,"xmodel/probe",why,sizeof(why))==!prepareFault);
  assert(preparedModels==!!prepareFault&&!r->loading);
  if(prepareFault)assert(!r->tree.key.lease&&!e->model&&!e->s.modelindex&&linked==1);
  else assert(r->tree.key.lease&&e->model&&e->s.modelindex==7&&linked==2);
  G_FreeEntity(e);
 }
 starting=prepareFault=preparedModels=0;
 puts("PASS startup model bank, ordinary runtime model, failed acquisition, expired startup and changed owners");
}
static int change(void*p){
 GscEntityRef*ref=p;
 if(mode==1)return 0;
 if(mode==2)level.time++;
 if(mode==3)cod1EntityGeneration[SLOT]++;
 if(mode==4)g_entities[SLOT].r.currentOrigin[1]++;
 if(mode==5)assert(!G_Cod1ModelWorldAction(GSC_LOCK_LIGHT_VIS_METHOD,ref,1,NULL,0,lease,&active));
 if(mode==6)ref->generation++;
 return 1;
}
static void guards(void){
 char why[256];
 const float zero[3]={0};
 gentity_t*e=g_entities+SLOT;
 ScriptModelThreadOwner*r=scriptModelThreads+SLOT;
 GscEntityRef q={0},old={0};
 GscEntityWorldAction make=G_Cod1R200CollisionHost()->make_fake_ai;
 int i;
 for(i=0;i<25;i++){
  fault=linked=calls=0;
  assert(EntitySpawn(NULL,"script_model",zero,&q,why,sizeof(why)));
  assert(!make(NULL,&old,9,why,sizeof(why),lease,&active));old=q;
  e->s.eFlags=0x200;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
  if(i<7){
   mode=i;
   if(!i)r->loading=1;
   assert(!make(NULL,&q,9,why,sizeof(why),change,&q)&&!linked&&!calls&&!e->r.contents);
  }else if(i==7){
   fault=3;
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&linked==1&&!r->broken);
  }else if(i==8){
   r->born=0;
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&!linked&&!calls);
   bspOwner(&q,1);
   assert(make(NULL,&q,9,why,sizeof(why),lease,&active)&&linked==1&&!r->born);
   ScriptModelThreadBorn(&q);assert(!r->born);
  }else if(i<12){
   if(i==9)r->editing=1;
   if(i==10)r->releasing=1;
   if(i==11)e->r.contents=0xa080;
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&!linked&&!calls);
  }else{
   assert(make(NULL,&q,9,why,sizeof(why),lease,&active)&&C1SM_DroneShape(e));
   assert(e->s.eFlags==0x210&&e->r.svFlags==SVF_USE_CURRENT_ORIGIN&&linked==1);
   if(i<15)e->r.mins[i-12]++;
   else if(i<18)e->r.maxs[i-15]--;
   else if(i==18)e->r.contents=0x2080;
   else if(i==19)e->s.eFlags&=~C1SM_FAKE_AI;
   else if(i==20)e->s.solid=1;
   else if(i==21)e->r.bmodel=1;
   else if(i==22)e->s.density=0;
   else if(i==23)e->r.svFlags|=SVF_BOT;
   else r->nativeContents=0x2080u;
   if(i!=24)assert(!C1SM_ScriptHull(e));
   assert(G_Cod1RuntimeScriptContents(&q)==-1&&r->broken);
   assert(!make(NULL,&q,9,why,sizeof(why),lease,&active)&&linked==1);
  }
  G_FreeEntity(e);
 }
 puts("PASS 25 model transitions, changed leases, invalid shapes, ownership and slot reuse");
}
static void solidityGuards(void){
 const GscEntityCollisionHost*h=G_Cod1R200CollisionHost();
 const float zero[3]={0};
 gentity_t *e=g_entities+SLOT,before;
 ScriptModelThreadOwner*r=scriptModelThreads+SLOT;
 GscEntityRef q={0},old={0};
 char why[256];
 for(int i=0;i<24;i++){
  warnings=warningFault=fault=linked=unlinked=calls=0;
  assert(EntitySpawn(NULL,i==1?"script_origin":"script_model",zero,&q,why,sizeof(why)));
  assert(!h->solid(NULL,&old,0,why,sizeof(why),lease,&active));old=q;
  before=*e;warningOwner=q;mode=i-1;
  if(i<2){
   assert(h->notsolid(NULL,&q,0,why,sizeof(why),lease,&active));
   assert(h->solid(NULL,&q,0,why,sizeof(why),lease,&active));
   assert(warnings==2&&!memcmp(&before,e,sizeof(before)));
   assert(G_Cod1RuntimeScriptContents(&q)==(i?0:C1SM_MODEL_CONTENTS));
  }else if(i<=7){
   assert(!h->notsolid(NULL,&q,0,why,sizeof(why),change,&q)&&!warnings);
  }else{
   if(i==8)r->loading=1;
   if(i==9)r->editing=1;
   if(i==10)r->releasing=1;
   if(i==11)r->born=0;
   if(i==12)r->nativeContents=0;
   if(i==13)e->s.density=0;
   if(i==14)cod1ActorByEntity[SLOT]=1;
   if(i==15)cod1SentientByEntity[SLOT]=1;
   if(i==16)e->classname="script_vehicle";
   if(i==17)e->r.bmodel=qtrue;
   if(i==18)e->s.solid=SOLID_BMODEL;
   if(i==19)level.restarted=qtrue;
   if(i==20)level.spawning=qtrue;
   if(i==21)r->broken=1;
   if(i>=22)warningFault=i-21;
   assert(!h->solid(NULL,&q,0,why,sizeof(why),lease,&active)&&warnings==(i>=22));
   cod1ActorByEntity[SLOT]=cod1SentientByEntity[SLOT]=0;
   level.restarted=level.spawning=qfalse;
  }
  assert(!linked&&!unlinked&&!calls);G_FreeEntity(e);
 }
 warnings=warningFault=0;
 for(int kind=1;kind<=2;kind++){
  bspSpawn(kind);
  q=cod1PathEntities[SLOT].entity;
  cod1PathEntities[SLOT].entity.generation++;
  assert(!h->notsolid(NULL,&q,0,why,sizeof(why),lease,&active));
  cod1PathEntities[SLOT].entity=q;
  cod1PathEntities[SLOT].modelThread=kind==1?2:1;
  assert(!h->solid(NULL,&q,0,why,sizeof(why),lease,&active));
  assert(!warnings&&!linked&&!unlinked);G_FreeEntity(e);
 }
 assert(G_Spawn()==e);q.generation=cod1EntityGeneration[SLOT];
 e->classname="script_brushmodel";e->s.eType=ET_MOVER;e->r.bmodel=qtrue;
 e->model="*9";e->s.modelindex=9;e->s.solid=SOLID_BMODEL;e->r.contents=CONTENTS_SOLID;
 e->flags=FL_NODRAW;
 assert(!h->notsolid(NULL,&q,0,why,sizeof(why),lease,&active)&&!linked&&!unlinked);
 e->r.linked=qtrue;
 assert(h->notsolid(NULL,&q,0,why,sizeof(why),lease,&active));
 assert(G_Cod1ScriptBrushNonsolidOwned(&q)&&linked==1&&unlinked==1);
 assert(h->solid(NULL,&q,0,why,sizeof(why),lease,&active));
 assert(e->r.contents==CONTENTS_SOLID&&!e->s.eFlags&&e->flags==FL_NODRAW);
 assert(linked==2&&unlinked==1&&!warnings);G_FreeEntity(e);
 puts("PASS solid/notsolid dynamic and placed roles, stale leases, warning reentry and brush mutation");
}
static void vehicleVisibility(void){
 gentity_t*e=G_Spawn();
 GscEntityRef q={cod1EntityEpoch,SLOT,cod1EntityGeneration[SLOT]},stale=q;
 assert(e==g_entities+SLOT);
 e->classname="script_vehicle";e->r.contents=0x2080;e->r.linked=qtrue;
 assert(!EntitySetVisible(NULL,&q,0,NULL,0)&&!(e->flags&FL_NODRAW));
 liveVehicle=1;stale.generation++;
 assert(!EntitySetVisible(NULL,&stale,0,NULL,0));
 assert(EntitySetVisible(NULL,&q,0,NULL,0)&&(e->flags&FL_NODRAW));
 assert(e->r.linked&&e->r.contents==0x2080&&!(e->s.eFlags&EF_NODRAW));
 e->classname="script_vehicle_corpse";liveVehicle=0;
 assert(!EntitySetVisible(NULL,&q,1,NULL,0)&&(e->flags&FL_NODRAW));
 retainedVehicle=1;
 assert(EntitySetVisible(NULL,&q,1,NULL,0)&&!(e->flags&FL_NODRAW));
 retainedVehicle=0;G_FreeEntity(e);
 puts("PASS vehicle and retained body visibility, stale allocation and unchanged collision");
}
int main(void){
 int i,j;
 g_gametype.integer=GT_SINGLE_PLAYER;level.num_entities=SLOT+1;
 for(i=0;i<2;i++){
  for(j=0;j<6;j++)trial(i,j);
  printf("PASS stack=%d linked spawn, flags, model, visibility, origin, waits, delete and refusal\n",i);
 }
 precacheGuards();guards();
 solidityGuards();
 vehicleVisibility();
 {
  gentity_t*e=G_Spawn(),expected;
  GscEntityRef q={cod1EntityEpoch,SLOT,cod1EntityGeneration[SLOT]},stale=q;
  int beforeLinks=linked,beforeUnlinks=unlinked;
  e->classname="actor_ally_infantry";e->r.contents=CONTENTS_BODY;e->r.linked=qtrue;
  e->health=1;e->flags=FL_GODMODE;e->s.modelindex=17;
  expected=*e;
  assert(!EntitySetVisible(NULL,&q,0,NULL,0));
  liveActor=q;stale.generation++;
  e->r.bmodel=qtrue;assert(!EntitySetVisible(NULL,&q,0,NULL,0));e->r.bmodel=qfalse;
  e->client=(gclient_t*)1;assert(!EntitySetVisible(NULL,&q,0,NULL,0));e->client=NULL;
  ++e->s.number;assert(!EntitySetVisible(NULL,&q,0,NULL,0));--e->s.number;
  assert(!EntitySetVisible(NULL,&stale,0,NULL,0)&&!EntitySetVisible(NULL,&q,2,NULL,0));
  assert(!memcmp(e,&expected,sizeof(*e)));
  assert(EntitySetVisible(NULL,&q,0,NULL,0)&&EntitySetVisible(NULL,&q,0,NULL,0));
  expected.flags|=FL_NODRAW;
  assert(!memcmp(e,&expected,sizeof(*e)));
  liveActor.generation++;assert(!EntitySetVisible(NULL,&q,1,NULL,0));liveActor=q;
  assert(!memcmp(e,&expected,sizeof(*e)));
  assert(EntitySetVisible(NULL,&q,1,NULL,0)&&EntitySetVisible(NULL,&q,1,NULL,0));
  expected.flags&=~FL_NODRAW;
  assert(!memcmp(e,&expected,sizeof(*e))&&beforeLinks==linked&&beforeUnlinks==unlinked);
  memset(&liveActor,0,sizeof(liveActor));G_FreeEntity(e);
  puts("PASS same live Actor hide and show, unchanged body, state, links and snapshot flags");
 }
 return 0;
}
"""


def source():
    host = GAME / "gsc_host/g_cod1_entity_host.c"
    model = GAME / "gsc_host/g_cod1_script_model_thread.inc"
    collision = ROOT / "src/game/gsc_host/g_cod1_r200_collision_host.inc"
    registry = GAME / "g_cod1_path_entity_registry.inc"
    shared = ROOT / "src/game"
    owner = shared / "gsc_host/g_cod1_r200_collision_owner.inc"
    placed = "\n".join((
        extract(registry, "typedef struct {", "static int Cod1PathProjectionActive("),
        routine(registry, "static C1PathEntityRecord*Cod1PathEntityPending("),
        routine(registry, "static void Cod1PathEntityOriginBorn("),
        routine(registry, "static void Cod1PathEntityModelBorn("),
        routine(registry, "int G_Cod1PlacedModelThreadCurrent("),
    ))
    brush = "\n".join((
        routine(shared / "g_cod1_r200_collision.h", "static int R200BrushShape("),
        extract(owner, "static GscEntityRef r200NonsolidOwner", "int G_Cod1ScriptBrushNonsolidCommit("),
        routine(owner, "int G_Cod1ScriptBrushNonsolidCommit("),
        extract(shared / "g_cod1_r200_collision.inc", "static int R200BrushLease(", "\n#endif"),
    ))
    return "\n".join((
        support(), SERVICES.replace("@PLACED@", placed).replace("@BRUSH@", brush),
        routine(host, "static int EntitySpawn( void"),
        routine(host, "static int EntityGetPose("),
        routine(host, "static int EntityGetOrigin("),
        routine(host, "static int EntityGetAngles("),
        routine(host, "static int EntitySetAngles("),
        routine(host, "static int EntityVisibilityActor("),
        routine(host, "static int EntitySetVisible("),
        routine(model, "static int ScriptTreeOwnerCurrent("),
        routine(model, "int G_Cod1ScriptTreeCurrent("),
        routine(model, "static int ScriptTreeBeginLease("),
        routine(host, "static int ScriptSetModelReady("),
        routine(host, "static int ScriptTreeSetModel("),
        routine(host, "static int EntitySetModel("),
        extract(collision, "static int R200CollisionNotSolid(", "static int GscTestConnectPaths("),
        CHECK,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "flags.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "flags.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "flags.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
