"""Run linked filter calls through both VMs, Session, GAME and the real radius/LOS path."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

# Exercise the physical query on isolated copies of both live VM layouts.
# Training binds its epoch through the turret program, with no WORLD host
# or script toggle. Do not mutate the running ordinary map for these probes.
TRAINING_VM = r"""
#include "gsc_fixture.c"
#include <assert.h>
void trainingRuntime(GscRuntime **out,GscProgram **program,int fault){
 GscRuntime *r=malloc(sizeof(*r));
 GscProgram *p=malloc(sizeof(*p));
 assert(r&&p);
 *r=**out;*p=**program;r->program=p;
 p->training_opening_selected=fault!=1;
 p->blast_filter_selected=fault==2;
 r->native_turret_events_enabled=fault!=3;
 r->blast_world_enabled=fault==4;
 r->blast_ignore_player=fault==5;
 r->advancing=fault==6;
 if(fault==7)r->world_epoch=42;
 *out=r;*program=p;
}
"""

TRAINING_SESSION = r"""
#include "gsc_session.c"
#include <assert.h>
void trainingRuntime(GscRuntime **,GscProgram **,int);
static int trainingPlan(void *p,uint64_t epoch,uint64_t receipt){
 return epoch==41&&receipt==3;
}
void trainingFilter(const GscSession *source,uint64_t id){
 GscSession *s=malloc(sizeof(*s));
 assert(s);
 for(int fault=0;fault<=18;++fault){
  *s=*source;
  s->root_map_enabled=fault==8;
  s->blast_world_enabled=fault==9;
  s->blast_filter_enabled=fault==10;
  s->training_opening_enabled=fault!=11;
  s->turret_program_enabled=fault!=12;
  s->turret_program_admitted=fault!=13;
  s->turret_program.epoch=fault==14?42:41;
  s->turret_program.current=fault==15?NULL:trainingPlan;
  s->turret_program.receipt=fault==16?0:3;
  s->native_turret_events_enabled=fault!=17;
  s->abort_requested=fault==18;
  trainingRuntime(&s->runtime,&s->program,fault);
  assert(gsc_session_blast_player_filter(s,id,41)==(fault?-1:0));
  assert(gsc_session_blast_player_filter(s,id,s->turret_program.epoch+1)<0);
  assert(gsc_session_blast_player_filter(s,id+1,41)<0);
  s->busy=1;assert(gsc_session_blast_player_filter(s,id,41)<0);
  free(s->runtime);free(s->program);
 }
 free(s);
 puts("PASS Training physical radius, idle Session, current epoch and 18 invalid profiles");
}
"""

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_world_event.h"
#include "g_cod1_entity_host.h"
void trainingFilter(const GscSession *,uint64_t);

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
enum { ACTOR_SLOT=MAX_CLIENTS+1 };
static uint64_t actorSerial;
static int heads,physical,receiver,lost,legacy,brushCalls,vehicleCalls;
static GscEntityRef launcher={41,100,1},missile={41,101,1};
static int fault,live,eyes,probes[MAX_GENTITIES],hits[MAX_GENTITIES],entered,ended,active,load;
static uint64_t gscTestId;
static GscSession *gscTestSession;
static int gscTestCompleted,gscTestStopRequested,gscTestEntityMode=43;
#include "g_cod1_gsc_combat.h"
static int gscTestBusy=1,cod1EntityActive=1,cod1EntityReady=1;
static uint64_t cod1EntityEpoch=41;
static struct {int nativeThreads,selected;}gscTestTurret;
static int gscVehicleFramesSelected=1,gscOrdinaryBspSelected=1;
static void GscNativeTurretCapture(gentity_t*v,gentity_t*a,GscCombatEventTicket*t){}
static int GscNativeTurretCombat(const GscCombatEventTicket*t,const GscCombatEventTicket*s,int n,int d){return 0;}
static int GscTestEnter(void){assert(fault==35&&!gscTestBusy);gscTestBusy=1;return 1;}
static void GscTestLeave(void){assert(fault==35&&gscTestBusy);gscTestBusy=0;}
static int serialChecks;
uint64_t G_Cod1ActorDamageIdentity(GscEntityRef ref){
 if(ref.slot==ACTOR_SLOT)return actorSerial;
 if(fault>=18)return 0;
 serialChecks++;return fault==17&&serialChecks>1?10:9;
}
int G_Cod1DamageTableCurrent(uint64_t epoch){return epoch==41;}
static int cert(uint64_t n){return n==41&&live;}
static int GscTestModuleReadCurrent(void){return live;}
static void GscTestError(char*e,size_t cap,const char*m){if(cap)snprintf(e,cap,"%s",m);}
#include "gsc_host/g_cod1_damage_source.inc"
#define GSC_TEST_MAP_COMBAT 1
#include "gsc_host/g_cod1_combat_capture.inc"
#undef GSC_TEST_MAP_COMBAT
#include "gsc_host/g_cod1_blast_events.inc"
int G_Cod1VehicleAfterDeath(const GscEntityRef*r){return 1;}
static int GscTurretFactoryDamage(const GscEntityRef*r,gentity_t*e,int n){return 1;}
#include "gsc_host/g_cod1_combat_events.inc"
static int checked_begin(uint64_t id,uint64_t epoch,int ms,char*e,size_t cap){
 GscSessionSnapshot view;
 assert(!active&&id==gscTestId&&epoch==41&&gsc_session_snapshot(gscTestSession,&view));
 assert(view.busy&&view.state==GSC_SESSION_RUNNING&&view.logical_ms==ms);
 assert(ms==level.time-700);
 if(!GscTestBlastEventsBegin(id,epoch,ms,e,cap))return 0;
 active=1;entered++;return 1;
}
static int checked_end(char*e,size_t cap){
 assert(active);active=0;ended++;return GscTestBlastEventsEnd(e,cap);
}
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static gclient_t client;
vmCvar_t g_gametype;
qboolean G_Cod1MapEntities(void){return qtrue;}
uint64_t G_Cod1EntityMapEpoch(void){return 41;}
int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*r){
 assert(e==g_entities||e==g_entities+2||e==g_entities+ACTOR_SLOT);
 r->epoch=41;r->generation=1;r->slot=e->s.number;return 1;
}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r&&r->epoch==41&&r->generation==1&&(!physical||r->slot!=(unsigned)lost);
}
#include "g_cod1_player_lifetime.h"
int G_Cod1ScriptBlastNonActor(const gentity_t*e){return e==g_entities+2;}
static int cabinRays,cabinFault;
int G_Cod1EntityLinkPlayerBound(const GscEntityRef*r){assert(!r->slot);return fault==4||fault==5;}
int G_Cod1PlayerLinkEdge(const GscEntityRef*r,cod1CommandEdge_t*out){
 assert(!r->slot&&fault==4);
 out->binding=861;out->parent.epoch=41;out->parent.slot=MAX_CLIENTS+3;out->parent.generation=1;
 return 1;
}
int G_Cod1PlayerLinkSerialCurrent(const GscEntityRef*r,uint64_t serial){
 assert(!r->slot&&fault==4&&serial==861);return cabinFault!=2||!cabinRays;
}
int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t*q,trace_t*r){
 assert(fault==4&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(!q->passEntity[0]&&q->passEntity[1]==MAX_CLIENTS+3&&q->contentsMask==0x0280e091u);
 assert((cabinFault==1||q->start[2]==24)&&!q->end[2]&&!q->mins[2]&&!q->maxs[2]);
 ++cabinRays;
 if(cabinFault==3)return COD1_SPATIAL_INVALID;
 r->entityNum=cabinFault==1?ENTITYNUM_WORLD:ENTITYNUM_NONE;
 r->fraction=cabinFault==1?.25f:1;return COD1_SPATIAL_OK;
}
int trap_EntitiesInBox(const vec3_t mins,const vec3_t maxs,int*slots,int cap){
 assert(active&&mins[0]<-128&&maxs[0]>128&&cap>=2);
 slots[0]=0;slots[1]=2;
 if(physical||(fault>=18&&fault<=28)){slots[2]=ACTOR_SLOT;return 3;}
 if(fault==6)live=0;
 return 2;
}
void CalcMuzzlePointForActivate(gentity_t *e,vec3_t f,vec3_t r,vec3_t up,vec3_t end){
 assert(e==g_entities&&active);eyes++;
 VectorSet(end,e->r.currentOrigin[0],0,48);
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*t){
 int slot=q->owner;
 assert(active&&q->mask==0x0280e091u&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(slot==0||slot==2||slot==ACTOR_SLOT);
 assert(q->end[0]==0&&q->end[1]==0&&q->end[2]==0);
 if(!slot){
  /* Only the covered player needs more than the center ray. The second
   * visibility check restarts at the center after the preflight. */
  int p=fault==5?probes[slot]%5:0;
  assert(q->start[0]==(fault==5?-16:0)&&q->start[1]==(!p?0:p<3?8:-8)&&
         q->start[2]==(!p?24:p%2?48:0));
 }else if(slot==ACTOR_SLOT){
  int p=fault==19?probes[slot]%5:0;
  assert(q->start[0]==-64&&q->start[1]==(!p?0:p<3?15:-15)&&q->start[2]==(!p?28:p%2?56:0));
  if(fault==23)actorSerial++;
  if(fault==26)g_entities[ACTOR_SLOT].health++;
  if(physical==2)lost=launcher.slot;
  if(physical==3)lost=2;
 }else assert(q->start[0]==32&&q->start[1]==0&&q->start[2]==0);
 probes[slot]++;
 t->version=COD1_LOCATION_TRACE_VERSION;t->bytes=sizeof(*t);
 t->trace.fraction=(fault==5&&!slot)||(fault==19&&slot==ACTOR_SLOT)?0.25f:1.0f;
 return COD1_SPATIAL_OK;
}
static int records[8],writes,checks,wounds,deaths,mutated;
static int world_current(const void*p,GscWorldEvent e){
 assert(active&&p==g_entities+2&&e.owner.epoch==41&&e.owner.generation==1&&e.owner.slot==2);
 assert(e.epoch==41&&(e.damage?e.take==68:e.take==0));
 ++checks;
 if(fault==13&&checks==2)mutated=1;
 return !mutated;
}
static void emit_world(int take){
 GscWorldEvent e={{41,2,1},41,take!=0,take};
 int matched;
 if(fault==11)e.owner.epoch++;
 if(fault==14)e.owner.generation++;
 matched=gsc_session_blast_world_event(gscTestSession,gscTestId+(fault==12),e,world_current,g_entities+2);
 if(take)wounds=matched;else deaths=matched;
}
void G_Damage(gentity_t*e,gentity_t*inflictor,gentity_t*attacker,vec3_t dir,vec3_t point,int damage,int flags,int mod){
 if(physical){
  assert(e==g_entities+2&&attacker==g_entities+launcher.slot&&receiver==0&&active);
  assert(inflictor?(inflictor==g_entities+missile.slot&&mod==MOD_ROCKET&&!flags&&damage==96):
          (mod==MOD_ROCKET_SPLASH&&flags==(DAMAGE_RADIUS|DAMAGE_NO_KNOCKBACK)&&damage==68));
  hits[2]++;legacy++;return;
 }
 assert(!inflictor&&attacker==g_entities+ENTITYNUM_WORLD&&active);
 assert(flags==(DAMAGE_RADIUS|DAMAGE_NO_KNOCKBACK)&&mod==MOD_EXPLOSIVE&&dir[2]==24);
 assert((e==g_entities&&damage==84)||(e==g_entities+2&&damage==68));
 hits[e->s.number]++;e->health-=damage;
 if(fault>=29){
  GscEntityRef ref={41,2,1};
  GscWorldEvent message={ref,41,0,0};
  assert(e==g_entities+2);
  if(fault==29){
   assert(G_Cod1GscBlastTriggerCurrent());
   wounds=G_Cod1GscBlastBrushEvent(&ref,damage,0);
   deaths=G_Cod1GscBlastTriggerInline(&ref);
   assert(wounds&&deaths&&!writes);
  }else{
   if(fault==30)message.damage=1,message.take=68;
   if(fault==31)message.take=68;
   if(fault==32)message.owner.generation++;
   if(fault==33)message.owner.epoch++;
   assert(gsc_session_blast_world_trigger(gscTestSession,gscTestId,message,world_current,g_entities+2)<0);
  }
  return;
 }
 if(fault>=18){
  assert(e==g_entities+2);
  if(fault==22)actorSerial++;
  return;
 }
 if(fault>=15&&e==g_entities+2){
  GscCombatEventTicket ticket;
  G_Cod1GscTestCombatCapture(e,attacker,&ticket);
  assert(ticket.sourceTracked==1&&ticket.source.kind==COD1_DAMAGE_SOURCE_WORLD);
  if(fault==15){
   int now=level.time-700;
   uint64_t runtime=gsc_session_blast_world_identity(gscTestSession,gscTestId,41,now);
   assert(runtime&&G_Cod1GscBlastActorCurrent(&ticket,9,runtime,level.time));
   gscOrdinaryBspSelected=0;
   assert(!GscTestNativeCombatProfile()&&!G_Cod1GscBlastActorCurrent(&ticket,9,runtime,level.time));
   gscOrdinaryBspSelected=1;
   gscVehicleFramesSelected=0;
   assert(!GscTestNativeCombatProfile()&&!G_Cod1GscBlastActorCurrent(&ticket,9,runtime,level.time));
   gscVehicleFramesSelected=1;
   assert(!G_Cod1GscBlastActorCurrent(&ticket,10,runtime,level.time));
   assert(!G_Cod1GscBlastActorCurrent(&ticket,9,runtime+1,level.time));
   assert(!G_Cod1GscBlastActorCurrent(&ticket,9,runtime,level.time-1));
   assert(!gsc_session_blast_world_identity(gscTestSession,gscTestId+1,41,now));
   assert(!gsc_session_blast_world_identity(gscTestSession,gscTestId,42,now));
   assert(!gsc_session_blast_world_identity(gscTestSession,gscTestId,41,now+1));
  }
  if(fault==16)attacker->classname="retired";
  wounds=G_Cod1GscTestCombatDamageEvent(&ticket,damage);
  if(wounds)deaths=G_Cod1GscTestCombatDeathEvent(&ticket);
  assert(!writes&&!gscTestBlastEvents.count);
 }else if(fault>=10&&e==g_entities+2){
  emit_world(damage);assert(!writes);
  if(wounds>=0)emit_world(0);
  assert(!writes);
 }
}
int G_Cod1ActorBlastTarget(int slot,cod1ActorBlastTarget_t*out){
 assert(slot==ACTOR_SLOT&&active);
 if(fault==27)return -1;
 assert(G_Cod1EntityCapture(g_entities+slot,&out->entity));
 out->damageable=fault!=20;out->serial=actorSerial;return 1;
}
int G_Cod1ActorBlastEye(const cod1ActorBlastTarget_t*t,float*eye,int(*current)(void*),void*ctx){
 assert(t->entity.slot==ACTOR_SLOT&&t->serial==9&&t->damageable&&current(ctx));
 heads++;VectorSet(eye,-64,0,56);
 if(fault==24)actorSerial++;
 return fault!=28;
}
int G_Cod1ActorScriptBlastDamage(const cod1ActorBlastTarget_t*t,const float*point,const float*dir,int damage){
 GscCombatEventTicket ticket;
 gentity_t*e=g_entities+ACTOR_SLOT;
 uint64_t id=gsc_session_blast_world_identity(gscTestSession,gscTestId,41,level.time-700);
 assert(active&&id&&t->serial==9&&t->damageable&&t->entity.slot==ACTOR_SLOT&&!e->takedamage);
 assert(!point[0]&&!point[1]&&!point[2]&&dir[0]==-64&&dir[1]==0&&dir[2]==24&&damage==52);
 assert(!hits[0]&&hits[2]==1&&!hits[ACTOR_SLOT]&&probes[ACTOR_SLOT]==2);
 if(fault==25)return 0;
 G_Cod1GscTestCombatCapture(e,g_entities+ENTITYNUM_WORLD,&ticket);
 assert(G_Cod1GscBlastActorCurrent(&ticket,t->serial,id,level.time));
 ++hits[ACTOR_SLOT];e->health-=damage;
 wounds=G_Cod1GscTestCombatDamageEvent(&ticket,damage);
 if(wounds&&e->health<=0)deaths=G_Cod1GscTestCombatDeathEvent(&ticket);
 assert(!writes&&!gscTestBlastEvents.count);
 return wounds&&deaths;
}
static void physicalHit(const GscEntityRef*owner,const GscEntityRef*target,int amount,int splash){
 assert(physical&&active&&owner&&!memcmp(owner,&launcher,sizeof(launcher))&&G_Cod1EntitySameAllocation(target));
 assert(amount==(splash?(target->slot==2?68:target->slot?52:84):96));hits[target->slot]++;
}
int G_Cod1MapBlastTriggerHit(const GscEntityRef*target,const GscEntityRef*owner,int amount,int splash){
 assert(target->slot==2&&amount==(splash?68:96));
 if(!owner){assert(!physical&&splash);return 0;}
 brushCalls++;
 if(receiver==3)return -1;
 if(receiver!=1)return 0;
 physicalHit(owner,target,amount,splash);return 1;
}
int G_Cod1VehicleProjectileHit(const GscEntityRef*owner,const GscEntityRef*target,int amount,int splash){
 assert(receiver!=1&&target->slot==2);vehicleCalls++;
 if(receiver==4)return -1;
 if(receiver!=2)return 0;
 physicalHit(owner,target,amount,splash);return 1;
}
int G_Cod1VehiclePlayerImpact(const GscEntityRef*o,const GscEntityRef*t,const float*d,int n,int s){
 assert(!t->slot&&d[2]==(s?24:1));
 physicalHit(o,t,n,s);return 1;
}
int G_Cod1ActorVehicleImpact(const GscEntityRef*o,const cod1ActorBlastTarget_t*t,const float*p,const float*d,int n){
 assert(t->entity.slot==ACTOR_SLOT&&t->serial==9&&t->damageable&&!p[0]&&d[2]==(n==52?24:1));
 physicalHit(o,&t->entity,n,n==52);return 1;
}
static int roundCurrent(void*p){assert(p==&launcher);return physical!=4;}
#include "g_cod1_script_blast.inc"
static void physicalRounds(int filtered){
 vec3_t origin={0},velocity={0};
 GscEntityRef candidates[3]={{41,0,1},{41,2,1},{41,ACTOR_SLOT,1}};
 assert(!gscTestBusy&&fault==34);
 active=physical=1;lost=-1;
 for(receiver=0;receiver<=2;receiver++)for(int k=-1;k<=2;k++){
  GscEntityRef*direct=k<0?NULL:candidates+k;
  memset(probes,0,sizeof(probes));memset(hits,0,sizeof(hits));
  eyes=heads=legacy=brushCalls=vehicleCalls=0;
  if(direct)assert(G_Cod1VehicleDirectImpact(&launcher,&missile,direct,origin,velocity,96));
  assert(G_Cod1VehicleExplosion(&launcher,direct,origin,128,84,20,roundCurrent,&launcher));
  assert(hits[0]==(!filtered||k==0)&&hits[2]==1&&hits[ACTOR_SLOT]==1);
  assert(brushCalls==1&&vehicleCalls==(receiver!=1)&&legacy==(!receiver));
  assert(eyes==(!filtered&&k!=0)&&probes[0]==eyes*2&&probes[2]==(k==1?0:2));
  assert(heads==(k!=2)&&probes[ACTOR_SLOT]==heads*2);
 }
 /* A second round can arrive during the death fade. The player
  * health and eye no longer participate, but surviving receivers do. */
 {
  gentity_t old=g_entities[0];
  playerState_t saved=client.ps;
  receiver=2;
  g_entities[0].health=-50;g_entities[0].r.contents=CONTENTS_CORPSE;
  client.ps.pm_type=PM_DEAD;
  for(int hidden=0;hidden<=1;hidden++){
   g_entities[0].s.eType=hidden?ET_INVISIBLE:ET_PLAYER;
   memset(hits,0,sizeof(hits));memset(probes,0,sizeof(probes));eyes=heads=0;
   assert(G_Cod1VehicleDirectImpact(&launcher,&missile,candidates,origin,velocity,96));
   assert(G_Cod1VehicleExplosion(&launcher,NULL,origin,128,84,20,roundCurrent,&launcher));
   assert(!hits[0]&&!eyes&&!probes[0]&&hits[2]==1&&hits[ACTOR_SLOT]==1);
  }
  for(int faultIndex=0;faultIndex<8;faultIndex++){
   gentity_t *p=g_entities;
   gentity_t corpse=*p;
   switch(faultIndex){
   case 0:p->health=1;break;
   case 1:p->r.contents=CONTENTS_BODY;break;
   case 2:p->r.bmodel=qtrue;break;
   case 3:p->r.svFlags|=SVF_BOT;break;
   case 4:client.ps.pm_type=PM_NORMAL;break;
   case 5:client.ps.clientNum=1;break;
   case 6:p->s.eType=ET_ITEM;break;
   case 7:p->r.linked=qfalse;break;
   }
   memset(hits,0,sizeof(hits));
   assert(!G_Cod1VehicleDirectImpact(&launcher,&missile,candidates,origin,velocity,96));
   assert(!G_Cod1VehicleExplosion(&launcher,NULL,origin,128,84,20,roundCurrent,&launcher));
   assert(!hits[0]&&!hits[2]&&!hits[ACTOR_SLOT]);
   *p=corpse;client.ps.pm_type=PM_DEAD;client.ps.clientNum=0;
  }
  g_entities[0]=old;client.ps=saved;
 }
 for(receiver=3;receiver<=4;receiver++){
  memset(hits,0,sizeof(hits));
  assert(!G_Cod1VehicleDirectImpact(&launcher,&missile,candidates+1,origin,velocity,96));
  assert(!G_Cod1VehicleExplosion(&launcher,NULL,origin,128,84,20,roundCurrent,&launcher));
  assert(!hits[2]&&!hits[ACTOR_SLOT]&&hits[0]==!filtered);
 }
 receiver=0;memset(hits,0,sizeof(hits));
 for(physical=2;physical<=4;physical++){
  lost=-1;
  assert(!G_Cod1VehicleExplosion(&launcher,candidates+1,origin,128,84,20,roundCurrent,&launcher));
  assert(!hits[0]&&!hits[2]&&!hits[ACTOR_SLOT]);
 }
 physical=1;
 for(int k=0;k<3;k++){
  lost=k==0?launcher.slot:k==1?missile.slot:2;
  assert(!G_Cod1VehicleDirectImpact(&launcher,&missile,candidates+1,origin,velocity,96));
 }
 lost=-1;velocity[0]=NAN;
 assert(!G_Cod1VehicleDirectImpact(&launcher,&missile,candidates+1,origin,velocity,96));
 candidates[0].generation++;
 assert(!G_Cod1VehicleExplosion(&launcher,candidates,origin,128,84,20,roundCurrent,&launcher));
 active=physical=0;
}
#define GscTestBlastEventsBegin checked_begin
#define GscTestBlastEventsEnd checked_end
#include "gsc_host/g_cod1_blast_host.inc"
#undef GscTestBlastEventsBegin
#undef GscTestBlastEventsEnd
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 if(fault==35&&!strcmp(a,"gunner")){*f=1;return G_Cod1EntityCapture(g_entities+ACTOR_SLOT,e);}
 assert(!strcmp(a,"barrel")&&!strcmp(b,"targetname"));*f=1;return G_Cod1EntityCapture(g_entities+(fault>=18&&fault<=28?ACTOR_SLOT:2),e);
}
static int valid(void*u,const GscEntityRef*e){return G_Cod1EntitySameAllocation(e)&&(fault==35?(!e->slot||e->slot==2||e->slot==ACTOR_SLOT):e->slot==(fault>=18&&fault<=28?ACTOR_SLOT:2));}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){
 assert(!active&&valid(u,e)&&writes<8);records[writes++]=(int)p[0];return 1;
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int send_console(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/blast.gsc")){
  text="main(){maps\\shared::toggle(true);fire();wait .05;maps\\shared::toggle(false);fire();}"
       "fire(){radiusDamage((0,0,0),128,84,20);}";
  if(fault==1)text="main(){setPlayerIgnoreRadiusDamage();}";
  if(fault==2)text="main(){setPlayerIgnoreRadiusDamage(undefined);}";
  if(fault==3)text="main(){setPlayerIgnoreRadiusDamage((1,2,3));}";
  if(fault==4)text="main(){setPlayerIgnoreRadiusDamage(true);radiusDamage((0,0,0),128,84,20);}"
                   "setPlayerIgnoreRadiusDamage(x){return;}";
  if(fault==8)text="main(){r=setPlayerIgnoreRadiusDamage(\"1\");if(!isDefined(r))radiusDamage((0,0,0),128,84,20);}";
  if(fault>=10)text="main(){b=getent(\"barrel\",\"targetname\");"
    "thread wound(b);thread destroy(b);thread stoponhit(b);"
    "maps\\shared::toggle(true);radiusDamage((0,0,0),128,84,20);"
    "thread late(b);b setorigin((3,0,0));}"
    "wound(b){b waittill(\"damage\",n,w);if(isdefined(w))b setorigin((n,0,0));}"
    "destroy(b){b waittill(\"death\",w);if(isdefined(w))b setorigin((9,0,0));}"
    "stoponhit(b){b endon(\"damage\");b waittill(\"death\");b setorigin((111,0,0));}"
    "late(b){b waittill(\"damage\");b setorigin((222,0,0));}";
  if(fault>=29)text="main(){b=getent(\"barrel\",\"targetname\");"
    "thread wound(b);thread destroy(b);thread ontrigger(b);"
    "maps\\shared::toggle(true);radiusDamage((0,0,0),128,84,20);b setorigin((3,0,0));}"
    "wound(b){b waittill(\"damage\",n,w);if(isdefined(w))b setorigin((n,0,0));}"
    "destroy(b){b waittill(\"death\",w);b setorigin((111,0,0));}"
    "ontrigger(b){b waittill(\"trigger\",w);if(isdefined(w))b setorigin((9,0,0));}";
  if(fault==36)text="main(){b=getent(\"barrel\",\"targetname\");"
    "b waittill(\"damage\",n);b setorigin((n,0,0));"
    "b waittill(\"damage\",n);b setorigin((n,0,0));"
    "b waittill(\"death\",a);if(!isdefined(a))b setorigin((77,0,0));wait .1;}";
  if(fault==35)text="main(){b=getent(\"barrel\",\"targetname\");a=getent(\"gunner\",\"targetname\");"
    "thread mark(a);thread leave(b);thread edges(b);wait .3;}"
    "edges(b){b waittill(\"turretstatechange\");b setorigin((44,0,0));"
    "b waittill(\"turretownerchange\");b setorigin((55,0,0));}"
    "mark(a){a waittill(\"damage\",n,p);if(isdefined(p))a setorigin((n,0,0));}"
    "leave(b){b waittill(\"turretownerchange\");b setorigin((33,0,0));}";
  if(fault==34)text=load?"main(){wait .1;}":"main(){maps\\shared::toggle(1);wait .05;maps\\shared::toggle(0);wait .15;}";
  if(fault==9)text=load?"main(){radiusDamage((0,0,0),128,84,20);}":"main(){setPlayerIgnoreRadiusDamage(true);}";
 }
 if(!strcmp(path,"maps/shared.gsc"))text="toggle(b){setPLAYERIgnoreRadiusDamage(b,123);}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
#include "g_cod1_actor_bootstrap.h"
#define GscCampaignProgramCurrent cert
static struct {cod1ActorBankOwner_t bank;} gscMapClockBinding;
static int GscMapReceiverScope(const cod1ActorBankOwner_t*b,GscMapExecutionCertificate m){
 return b->epoch==m.receipt&&b->id==gscTestId&&b->program&&b->early&&live;
}
@GUN_EVENT@
static void trial(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,send_console,send_console};
 GscPlayerNativeHost p={NULL,player};
 GscSessionBlastHost blast={NULL,GscTestBlastRadius};
 GscMapExecutionCertificate map={41,cert};
 GscSession*s;
 int ok;
 writes=checks=wounds=deaths=mutated=0;
 GscTestBlastEventsReset();gscTestStopRequested=0;serialChecks=0;
 fault=bad;eyes=entered=ended=active=load=0;live=1;level.time=700;level.framenum=20;
 memset(probes,0,sizeof(probes));memset(hits,0,sizeof(hits));
 memset(g_entities,0,sizeof(g_entities));memset(&client,0,sizeof(client));
 level.clients=&client;level.maxclients=1;level.num_entities=3;client.pers.connected=CON_CONNECTED;
 g_gametype.integer=GT_SINGLE_PLAYER;
 for(int k=0;k<=2;k+=2){
  gentity_t*e=g_entities+k;
  e->s.number=k;e->inuse=e->takedamage=e->r.linked=qtrue;e->health=400;
  e->r.currentOrigin[0]=e->r.absmin[0]=e->r.absmax[0]=k*16.0f;
 }
 heads=0;actorSerial=9;
 if((bad>=18&&bad<=28)||bad==34||bad==35){
  gentity_t*e=g_entities+ACTOR_SLOT;
  level.num_entities=ACTOR_SLOT+1;e->s.number=ACTOR_SLOT;
  e->health=40;e->inuse=e->r.linked=qtrue;e->takedamage=bad==20;
  e->r.currentOrigin[0]=e->r.absmin[0]=e->r.absmax[0]=bad==21?-128:-64;
 }
 g_entities[ENTITYNUM_WORLD].s.number=ENTITYNUM_WORLD;
 g_entities[ENTITYNUM_WORLD].classname="worldspawn";
 g_entities->s.eType=ET_PLAYER;g_entities->client=&client;
 /* The player stands on the explosion. Native origin is at the feet,
  * while collision and playerState origins use the raised hull. */
 g_entities->r.currentOrigin[2]=client.ps.origin[2]=24;client.ps.mins[2]=-24;
 cabinRays=0;g_entities[MAX_CLIENTS+3].classname="script_vehicle";
 if(bad==5)g_entities->r.currentOrigin[0]=-16;
 controls.setorigin=entity_write;
 s=gscTestSession=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,&blast,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d case=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(!gsc_session_select_blast_player_filter(s,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 if(fault!=7){
  MUST(gsc_session_select_blast_player_filter(s,error,sizeof(error)));
  MUST(!gsc_session_select_blast_player_filter(s,error,sizeof(error)));
 }
 if(bad>=10){
  MUST(!gsc_session_select_blast_world_events(s));
  MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
  MUST(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
  MUST(gsc_session_select_blast_world_events(s)&&!gsc_session_select_blast_world_events(s));
 }
 ok=gsc_session_load(s,"maps/blast.gsc",1,&gscTestId,error,sizeof(error));
 if(bad==7)MUST(!ok&&!entered&&error[0]);
 else{
  MUST(ok);
  if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
  ok=gsc_session_start(s,gscTestId,level.time,error,sizeof(error));
  if(bad==36){
   GscBlastWaiterSet captured,prior={0},invalid;
   GscEntityRef victim={41,2,1};
   uint64_t gen;
   int woke;
   MUST(ok&&!writes);
   for(int step=0;step<3;step++){
    GscEventValue payload[2]={{GSC_EVENT_NUMBER,13+step},{GSC_EVENT_UNDEFINED}};
    int death=step==2;
    MUST(gsc_session_blast_capture_waiters(s,gscTestId,&victim,death?"death":"damage",
          &captured,error,sizeof(error))&&captured.count==1);
    MUST(captured.registrations[0].task_serial==0&&
         captured.registrations[0].registration_serial>prior.registrations[0].registration_serial);
    for(int k=0;k<4;k++){
     invalid=captured;
     if(!k)invalid.registrations[0].task_serial=1;
     if(k==1)invalid.registrations[0].registration_serial=0;
     if(k==2)++invalid.registrations[0].registration_serial;
     if(k==3){invalid.count=2;invalid.registrations[1]=invalid.registrations[0];}
     MUST(!gsc_session_blast_notify_captured(s,gscTestId,&invalid,payload+death,2-death,
           &woke,error,sizeof(error))&&!woke);
    }
    if(step)MUST(gsc_session_blast_notify_captured(s,gscTestId,&prior,payload,2,
                   &woke,error,sizeof(error))&&!woke);
    MUST(gsc_session_blast_notify_captured(s,gscTestId,&captured,payload+death,2-death,
          &woke,error,sizeof(error))&&woke==1);
    MUST(gsc_session_blast_notify_captured(s,gscTestId,&captured,payload+death,2-death,
          &woke,error,sizeof(error))&&!woke&&writes==step);
    prior=captured;
    level.time+=50;level.framenum++;
    MUST(gsc_session_r237_frame_begin(s,gscTestId,level.time,&gen,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,gscTestId,gen,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,gscTestId,gen,error,sizeof(error)));
    MUST(writes==step+1&&records[step]==(death?77:13+step));
   }
   puts("PASS root zero, two distinct damage registrations then death, 12 invalid sets and 5 expired deliveries");
  }else if(bad==35){
   uint64_t gen;
   GscCombatEventTicket hit={0};
   GscEntityRef gun={41,2,1};
   MUST(ok&&!writes);
   G_Cod1GscTestCombatCapture(g_entities+ACTOR_SLOT,g_entities,&hit);
   MUST(hit.tracked&&!G_Cod1GscPlayerGunRelease(&hit,&gun));
   gscTestBusy=0;
   MUST(G_Cod1GscPlayerImpactEvent(&hit,17,1)&&!writes&&!gscTestBusy);
   gun.generation++;MUST(!G_Cod1GscPlayerGunRelease(&hit,&gun));gun.generation--;
   hit.attacker.entity.generation++;MUST(!G_Cod1GscPlayerGunRelease(&hit,&gun));hit.attacker.entity.generation--;
   MUST(!G_Cod1GscPlayerGunRelease(&hit,&hit.owner));
   MUST(G_Cod1GscPlayerGunRelease(&hit,&gun)&&!writes&&!gscTestBusy);
   gscTestBusy=1;level.time+=50;level.framenum++;
   MUST(gsc_session_r237_frame_begin(s,gscTestId,level.time,&gen,error,sizeof(error)));
   MUST(gsc_session_r237_run_current_bucket(s,gscTestId,gen,error,sizeof(error)));
   MUST(gsc_session_r237_advance_exclusive(s,gscTestId,gen,error,sizeof(error)));
   /* 45DFA0 adds at the bucket head. Damage arrives first, so
    * the later owner waiter runs before its damage peer. */
   MUST(writes==2&&records[0]==33&&records[1]==17);
   puts("PASS player damage then gun release, deferred waiters and 4 stale or busy refusals");
   cod1ActorBankOwner_t bank={41,100,gscTestId,778};
   gscMapClockBinding.bank=bank;
   for(int leave=0;leave<=1;leave++){
    MUST(!G_Cod1GscPlacedGunEvent(&bank,&gun,level.time,leave));
    gscTestBusy=0;
    bank.program++;
    MUST(!G_Cod1GscPlacedGunEvent(&bank,&gun,level.time,leave));bank.program--;
    gun.generation++;MUST(!G_Cod1GscPlacedGunEvent(&bank,&gun,level.time,leave));gun.generation--;
    MUST(!G_Cod1GscPlacedGunEvent(&bank,&gun,level.time-1,leave));
    MUST(G_Cod1GscPlacedGunEvent(&bank,&gun,level.time,leave)&&!gscTestBusy&&writes==2+leave);
    gscTestBusy=1;level.time+=50;level.framenum++;
    MUST(gsc_session_r237_frame_begin(s,gscTestId,level.time,&gen,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,gscTestId,gen,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,gscTestId,gen,error,sizeof(error)));
    MUST(writes==3+leave&&records[2+leave]==44+11*leave);
   }
   puts("PASS placed state and owner waiters on separate turns, 8 refusals");
  }else if(bad==34){
   uint64_t gen,old=gscTestId;
   MUST(ok&&G_Cod1MapBlastPlayerFilter(41)<0);
   gscTestBusy=0;
   MUST(G_Cod1MapBlastPlayerFilter(41)==1&&G_Cod1MapBlastPlayerFilter(42)<0);
   MUST(gsc_session_blast_player_filter(s,old+1,41)<0&&gsc_session_blast_player_filter(s,old,42)<0);
   gscTestStopRequested=1;MUST(G_Cod1MapBlastPlayerFilter(41)<0);gscTestStopRequested=0;
   for(int step=1;step<=2;step++){
    gscTestBusy=1;level.time+=50;level.framenum++;
    MUST(gsc_session_r237_frame_begin(s,gscTestId,level.time,&gen,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,gscTestId,gen,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,gscTestId,gen,error,sizeof(error)));
    gscTestBusy=0;
    MUST(G_Cod1MapBlastPlayerFilter(41)==(step==1));
    physicalRounds(step==1);
   }
   MUST(gsc_session_unload(s,old,error,sizeof(error))&&G_Cod1MapBlastPlayerFilter(41)<0);
   load=1;
   MUST(gsc_session_load(s,"maps/blast.gsc",1,&gscTestId,error,sizeof(error)));
   if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
   MUST(gsc_session_start(s,gscTestId,level.time,error,sizeof(error)));
   MUST(G_Cod1MapBlastPlayerFilter(41)==0&&gsc_session_blast_player_filter(s,old,41)<0);
   trainingFilter(s,gscTestId);
   MUST(G_Cod1MapBlastPlayerFilter(41)==0);
   gscTestBusy=1;
  }else if(bad==10||bad==15||bad==18||bad==29){
   uint64_t gen;
   MUST(ok&&eyes==0&&hits[0]==0&&hits[2]==1&&wounds==1&&deaths==1&&checks==(bad==10?4:0));
   MUST(!gsc_session_blast_world_identity(s,gscTestId,41,level.time-700));
   MUST(gsc_session_blast_world_event(s,gscTestId,(GscWorldEvent){{41,2,1},41,1,1},world_current,g_entities+2)<0);
   MUST(gsc_session_blast_world_trigger(s,gscTestId,(GscWorldEvent){{41,2,1},41,0,0},world_current,g_entities+2)<0);
   level.time+=50;level.framenum++;
   MUST(gsc_session_r237_frame_begin(s,gscTestId,level.time,&gen,error,sizeof(error)));
   MUST(gsc_session_r237_run_current_bucket(s,gscTestId,gen,error,sizeof(error)));
   MUST(gsc_session_r237_advance_exclusive(s,gscTestId,gen,error,sizeof(error)));
   MUST(writes==3&&records[0]==3&&records[1]==9&&records[2]==(bad==18?52:68));
   if(bad==18)MUST(heads==1&&hits[ACTOR_SLOT]==1&&g_entities[ACTOR_SLOT].health==-12);
  }else if(bad>=19&&bad<=21){
   MUST(ok&&hits[2]==1&&!hits[ACTOR_SLOT]&&!hits[0]&&!wounds&&!deaths);
   MUST(heads==(bad==19)&&probes[ACTOR_SLOT]==(bad==19?10:0));
  }else if(bad>=22){
   MUST(!ok&&error[0]&&!wounds&&!deaths&&!writes&&!hits[0]&&!hits[ACTOR_SLOT]);
   MUST(hits[2]==(bad==22||bad==25||bad>=30));
  }else if(bad>=16){
   MUST(!ok&&!wounds&&!deaths&&!writes&&hits[2]==1&&gscTestStopRequested&&error[0]);
  }else if(bad>10){
   MUST(!ok&&wounds<0&&!writes&&!deaths&&!hits[0]&&hits[2]==1&&error[0]);
  }else if(!bad||bad==5||bad==8){
   MUST(ok&&eyes==0&&hits[0]==0&&probes[0]==0&&probes[2]==2&&hits[2]==1&&entered==1);
   if(bad!=8){
    level.time+=50;level.framenum++;
    MUST(gsc_session_advance(s,gscTestId,level.time,error,sizeof(error)));
    MUST(eyes==1&&probes[0]==(bad==5?10:2)&&hits[0]==(bad!=5)&&hits[2]==2&&entered==2);
   }
  }else if(bad==4){
   if(cabinFault>=2)MUST(!ok&&error[0]&&!hits[0]&&!hits[2]&&cabinRays==1);
   else MUST(ok&&hits[0]==!cabinFault&&hits[2]==1&&entered==1&&cabinRays==(cabinFault?10:2));
  }
  else if(bad==9){
   MUST(ok&&!entered&&gsc_session_unload(s,gscTestId,error,sizeof(error)));
   load=1;
   MUST(gsc_session_load(s,"maps/blast.gsc",1,&gscTestId,error,sizeof(error)));
   if(stack)MUST(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
   MUST(gsc_session_start(s,gscTestId,level.time,error,sizeof(error))&&hits[0]==1&&hits[2]==1&&entered==1);
  }else MUST(!ok&&entered==(bad==6)&&!eyes&&!hits[0]&&!hits[2]&&error[0]);
 }
 MUST(!active&&entered==ended);
 live=1;MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}
int main(void){
 assert(GscTestNativeCombatProfile()&&!gscTestTurret.nativeThreads);
 gscTestTurret.selected=1;assert(!GscTestNativeCombatProfile());
 gscVehicleFramesSelected=gscOrdinaryBspSelected=0;
 assert(!GscTestNativeCombatProfile());
 gscTestTurret.nativeThreads=1;assert(GscTestNativeCombatProfile());
 gscTestEntityMode=20;assert(!GscTestNativeCombatProfile());
 gscTestEntityMode=43;gscTestTurret.selected=gscTestTurret.nativeThreads=0;
 gscVehicleFramesSelected=gscOrdinaryBspSelected=1;
 for(int stack=0;stack<=1;stack++){
  for(int bad=0;bad<=36;bad++)trial(stack,bad);
  for(cabinFault=1;cabinFault<=3;++cabinFault)trial(stack,4);
  cabinFault=0;
  puts("PASS passenger hull exclusion, external cover, world blocker, stale binding and failed probe");
  puts("PASS 24 typed vehicle area and direct chains, single delivery, 24 rejection paths");
  puts("PASS physical radius filter across modules, two time buckets, stale map, session and reload");
  puts("PASS active WORLD blast trigger, distinct death, deferred waiter and 4 payload refusals");
  printf("PASS mode=%d linked radius filter, 3 recipients, cover, wait, reload, expression, shadow, native WORLD, endon, source, native Actor pin, visibility, stale eye and postcommit guards\n",stack);
 }
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "training_vm.c").write_text(TRAINING_VM, encoding="utf-8")
        (path / "training_session.c").write_text(TRAINING_SESSION, encoding="utf-8")
        math = (ROOT / "src/game/q_math.c").read_text(encoding="utf-8")
        a = math.index("int VectorCompare(")
        game = (CAMPAIGN / "src/game/gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
        gun = game[game.index("static int GscPlacedGunScope("):game.index("\n}", game.index("int G_Cod1GscPlacedGunEvent("))+2]
        (path / "blast.c").write_text(CHECK.replace("@GUN_EVENT@", gun) + math[a:math.index("\n}", a) + 2], encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "/I", ROOT / "src/game/gsc_host", "/I", CAMPAIGN / "src/game/gsc_host",
                        "blast.c", "training_vm.c", "training_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "blast.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
