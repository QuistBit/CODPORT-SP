"""Exercise the campaign Actor ray with isolated traces and advancing owners."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_dropped_item.h"
#include "bg_cod1_actor_bullet14.h"
#include "bg_cod1_script_entity.h"
#include "gsc_actor_hit14.h"
#include "gsc_host/g_cod1_vehicle_bullet.h"
#include "g_cod1_gsc_combat.h"
#include "g_cod1_native_turret_events.h"
#include "g_cod1_world_shot.h"
#include "cod1_point_capsule.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
#include "bg_cod1_bullet_priority14.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_turret_shot.h"
vmCvar_t g_knockback;
vmCvar_t g_reloading;
static int loseFade;
static gclient_t client;
typedef struct { int kind,serial,actorIndex,sentientIndex; GscEntityRef entity; } cod1ActorLease_t;
typedef struct { int mapEye,now; GscEntityRef entity; int(*current)(void*); void*ctx;
 const void*source;size_t bytes; cod1ActorLease_t lease; } C1ALCall;
typedef struct {
 cod1ActorLease_t source,victim;
 cod1LocationPart_t part;
 int incident,afterPlayer;GscEntityRef turret;unsigned sourceTeam;
 struct {int take,after;}plan;
 struct {int stop;GscEntityRef gun;}gunPain;
 float point[3],direction[3];
 unsigned segment;
} C1ActorBulletStrike;
typedef struct {
 int alive,nativeDataInitialized,modelBusy,modelMethodBusy;
 struct { struct { int takedamage,health,nativeContents; } entity; } nativeData;
 struct { int linked,busy; } spatial;
 struct { int busy,present;struct {unsigned topologySerial,modelCount,boneCount;} summary; } dobj;
} cod1ActorRecord_t;
enum { COD1_ACTOR_LEASE_ACTOR=1, COD1_ACTOR_LEASE_PLAYER=2 };
static cod1ActorRecord_t cod1Actors[1];
static struct {struct {int team;}defaults;} cod1Sentients[2];
static int calls,mode,rifle,valid,fence;
static uint32_t pathSeed;
static int factoryRay,droneTest,paneTest,brushContents;
#define EMITTER (factoryRay?69:72)
static int G_Cod1TurretFactoryFiring(const GscEntityRef*r,unsigned team){
 return factoryRay==1&&r->slot==69&&r->generation==11&&r->epoch==5&&team==1;
}
static int TurretUnmannedFiring(const GscEntityRef*,unsigned);
static int segments,incident[13],rejectSegment;
int G_Cod1ActorShotTriggers(const cod1ActorShot_t*q,const float*start,const float*end,int amount,int piercing){
 assert(q->source.slot==EMITTER&&q->seed&&q->draw&&piercing==rifle);
 assert(calls>0&&calls<=13&&start[0]==(mode>=175?0:mode>=150&&calls==4?20:(calls-1)*10));
 incident[calls-1]=amount;segments=calls;
 if(mode==41||mode==46)q->draw(q->seed);
 if(mode==98)client.ps.velocity[0]++;
 return calls!=rejectSegment;
}
static GscEntityRef barrier={5,166,8};
static gentity_t*solidBrush(void){
 gentity_t*b=g_entities+166;memset(b,0,sizeof(*b));
 b->inuse=qtrue;b->s.number=166;b->classname="script_brushmodel";
 b->s.eType=ET_MOVER;b->s.modelindex=14;b->s.solid=SOLID_BMODEL;
 b->r.bmodel=b->r.linked=qtrue;b->r.linkcount=5;b->r.contents=CONTENTS_SOLID;
 return b;
}
static cod1ActorLease_t lease,player;
static cod1SpatialActorKey_t key;
static int ActorLeaseValid(const cod1ActorLease_t*l){return valid&&!memcmp(l,&lease,sizeof(lease));}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){assert(ActorLeaseValid(l));return key;}
static int ActorLookFence(C1ALCall*c){return fence;}
int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*out){
 if(t==g_entities+166){*out=barrier;return 1;}
 if(t==g_entities+70){out->slot=70;out->generation=3;out->epoch=5;return 1;}
 if(t!=g_entities&&t!=g_entities+71)return 0;
 *out=t==g_entities?player.entity:lease.entity;return 1;
}
static int TurretShotSentient(const GscEntityRef*r,cod1ActorLease_t*l,int*team){
 assert(!r->slot);*l=player;*team=(mode==83||mode==177)?1:2;return 1;
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 assert(r->slot==71);*l=lease;return 1;
}
static int bodyOwner;
static int ActorPhysicalLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 assert(!memcmp(ref,&lease.entity,sizeof(*ref))&&!cod1Actors[0].alive);
 *l=lease;
 if(bodyOwner==2)++l->serial;
 return bodyOwner!=0;
}
static int rayOwner=72;
static int mountedFence(void*ctx){assert(ctx==&rayOwner&&rayOwner==69);return fence;}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 int n=calls++;
 memset(out,0,sizeof(*out));
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->owner==(n==0?rayOwner:paneTest?166:mode>=150?(n==2?71:0):n==1&&mode<80?71:0));
 assert(q->mask==0x0280e031&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(q->start[0]==(mode>=175?0:mode>=150&&n==3?20:n*10)&&q->end[0]==100);
 assert(q->priorities[0]==1&&q->priorities[1]==(rifle?9:3)&&q->priorities[10]==(rifle?5:3)&&
        q->priorities[17]==3&&!q->priorities[18]&&!q->priorities[19]);
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 out->trace.fraction=0.1f;
 out->trace.entityNum=n==0?71:n==1?0:ENTITYNUM_WORLD;
 out->trace.endpos[0]=(float)((n+1)*10);
 if(mode>=175){
  /* At the player margin, the winning capsule has zero travel. A
   * separate losing overlap contributes the startsolid flag. */
  gentity_t*e=g_entities;
  trace_t*t=&out->trace,overlap;
  static const float zero[3]={0};
  if(n){
   assert(n==1&&q->owner==0);
   t->entityNum=ENTITYNUM_WORLD;t->contents=CONTENTS_SOLID;
   return COD1_SPATIAL_OK;
  }
  C1PC_MovingTrace(&overlap,q->start,q->end,e->r.mins,e->r.maxs,zero,CONTENTS_BODY);
  assert(overlap.startsolid&&!overlap.allsolid&&overlap.fraction==1);
  C1PC_MovingTrace(t,q->start,q->end,e->r.mins,e->r.maxs,e->r.currentOrigin,CONTENTS_BODY);
  assert(!t->startsolid&&!t->allsolid&&!t->fraction&&t->plane.normal[0]==-1);
  t->entityNum=0;t->startsolid|=overlap.startsolid;
  switch(mode){
  case 179:e->r.currentOrigin[0]+=1;break;
  case 180:t->plane.dist+=.125f;break;
  case 181:t->endpos[0]=.01f;break;
  case 182:e->r.svFlags=0;break;
  case 183:t->contents=CONTENTS_SOLID;break;
  case 184:t->surfaceFlags=1;break;
  case 185:t->plane.normal[0]=0;break;
  case 186:t->plane.normal[0]=1;break;
  case 187:t->startsolid=(qboolean)2;break;
  case 188:t->allsolid=qtrue;break;
  case 189:out->part.actor.generation=3;break;
  case 190:e->r.linked=qfalse;break;
  case 191:e->r.bmodel=qtrue;break;
  case 192:e->r.contents=0;break;
  case 193:e->s.number=7;break;
  case 194:e->r.mins[0]=-14;break;
  case 195:e->r.currentOrigin[0]=0;break;
  }
  return COD1_SPATIAL_OK;
 }
 if(mode>=158){
  trace_t*t=&out->trace;
  assert(!n);segments=0;
  t->entityNum=ENTITYNUM_WORLD;t->contents=CONTENTS_SOLID;
  t->startsolid=qtrue;t->fraction=0;t->plane.normal[2]=1;t->plane.type=2;
  memcpy(t->endpos,q->start,sizeof(t->endpos));
  switch(mode){
  case 159:t->contents|=CONTENTS_DETAIL;break;
  case 160:t->allsolid=qtrue;break;
  case 161:t->startsolid=(qboolean)2;break;
  case 162:t->entityNum=71;break;
  case 163:t->entityNum=0;t->contents=CONTENTS_BODY;break;
  case 164:t->contents|=CONTENTS_TRIGGER;break;
  case 165:t->contents=0;break;
  case 166:t->plane.dist=1;break;
  case 167:t->plane.normal[2]=-1;break;
  case 168:t->plane.normal[2]=0;break;
  case 169:t->plane.normal[2]=NAN;break;
  case 170:t->plane.normal[2]=2;break;
  case 171:t->endpos[2]+=0.01f;break;
  case 172:out->part.actor.slot=71;break;
  case 173:out->part.kind=COD1_LOCATION_BOX;break;
  case 174:t->plane.normal[2]=0;t->plane.normal[1]=1;break;
  }
  return COD1_SPATIAL_OK;
 }
 if(mode>=150){
  /* The first broad player contact is followed by a friendly DObj
   * embedded in the capsule margin, then the player at fraction zero. */
  trace_t*t=&out->trace;
  assert(n<=3);
  if(n==3){t->entityNum=ENTITYNUM_WORLD;t->contents=CONTENTS_SOLID;return COD1_SPATIAL_OK;}
  if(n==1&&mode!=155){
   t->entityNum=71;t->contents=COD1_SPATIAL_ACTOR_CONTENTS;
   out->part.kind=COD1_LOCATION_BOX;out->part.model=2;out->part.bone=9;
   out->part.actor=key;out->part.topology=13;
  }else{
   t->entityNum=0;t->contents=CONTENTS_BODY;t->plane.normal[0]=-1;
   if(n){
    t->fraction=0;t->endpos[0]=q->start[0];
    if(mode==152)client.ps.origin[0]++;
    if(mode==153)player.entity.generation++;
    if(mode==154)t->contents=CONTENTS_SOLID;
    if(mode==156)t->fraction=1;
    if(mode==157)cod1Actors[0].dobj.summary.topologySerial++;
   }
  }
  return COD1_SPATIAL_OK;
 }
 if(paneTest){
  trace_t*t=&out->trace;
  assert(n<=1);
  if(n){
   t->entityNum=ENTITYNUM_WORLD;t->contents=CONTENTS_SOLID;
   if(paneTest==11)g_entities[166].r.linkcount++;
   if(paneTest==12){t->entityNum=166;t->contents=0x08000010;}
   return COD1_SPATIAL_OK;
  }
  t->entityNum=166;t->contents=0x08000010;t->plane.normal[0]=-1;
  if(paneTest>=13){t->entityNum=ENTITYNUM_WORLD;t->contents=0x08030010;}
  switch(paneTest){
  case 2:t->contents=0x10;break;
  case 3:t->contents=0x30010;break;
  case 4:t->contents|=CONTENTS_BODY;break;
  case 5:t->entityNum=ENTITYNUM_WORLD;break;
  case 6:t->startsolid=qtrue;break;
  case 7:t->fraction=0;break;
  case 8:t->endpos[0]=-1;break;
  case 9:out->part.actor.slot=71;break;
  case 10:g_entities[166].takedamage=qtrue;break;
  case 14:t->contents|=CONTENTS_BODY;break;
  case 15:out->part.actor.slot=71;break;
  case 16:t->endpos[1]=.125f;break;
  case 17:t->startsolid=1;break;
  case 18:t->allsolid=1;break;
  case 19:t->plane.normal[0]=1;break;
  case 20:t->plane.normal[0]=NAN;break;
  case 21:t->fraction=t->endpos[0]=0;break;
  case 22:t->fraction=1;t->endpos[0]=100;break;
  case 23:t->plane.normal[0]=-.5f;break;
  case 24:t->contents|=CONTENTS_SOLID;break;
  }
  return COD1_SPATIAL_OK;
 }
 if(mode>=100){
  static const float low[]={-10,-10,-20},high[]={10,10,20},zero[3]={0};
  trace_t overlap,*t=&out->trace;
  assert(!n);
  /* A losing overlap contributes only startsolid. The winning
   * transformed box retains its own endpoint, contents and plane. */
  assert(C1PC_MovingBoxTrace(&overlap,q->start,q->end,zero,zero,low,high,zero,CONTENTS_BODY));
  assert(overlap.startsolid&&!overlap.allsolid&&overlap.fraction==1);
  t->entityNum=70;t->fraction=.0587347f;t->startsolid|=overlap.startsolid;
  if(mode>=130){
   t->entityNum=166;t->contents=brushContents;t->fraction=.2049754f;
   if(mode==149)t->contents|=0x10;
   t->plane.normal[0]=-1;t->endpos[0]=100.f*t->fraction;
   switch(mode){
   case 131:t->startsolid=(qboolean)2;break;
   case 132:t->fraction=t->endpos[0]=0;break;
   case 133:t->allsolid=qtrue;break;
   case 134:t->contents|=CONTENTS_SOLID|0x2000;break;
   case 135:t->endpos[1]=.125f;break;
   case 136:t->plane.normal[0]=0;break;
   case 137:out->part.actor.slot=71;break;
   case 138:t->fraction=1;t->endpos[0]=100;break;
   }
   return COD1_SPATIAL_OK;
  }
  t->contents=0x2080;t->plane.normal[0]=-1;t->endpos[0]=100.f*t->fraction;
  switch(mode){
  case 101:t->fraction=0;break;
  case 102:t->fraction=1;break;
  case 103:t->allsolid=qtrue;break;
  case 104:t->contents|=CONTENTS_BODY;break;
  case 105:t->contents=0x2000;break;
  case 106:t->entityNum=ENTITYNUM_NONE;break;
  case 107:t->entityNum=q->owner;break;
  case 108:t->endpos[1]=.01f;break;
  case 109:t->plane.normal[0]=0;break;
  case 110:t->plane.normal[0]=NAN;break;
  case 111:out->part.actor.generation=3;break;
  case 112:out->part.kind=COD1_LOCATION_BOX;break;
  case 113:t->startsolid=(qboolean)2;break;
  }
  return COD1_SPATIAL_OK;
 }
 if(mode>=80){
  static const float low[]={-10,-10,-20},high[]={10,10,20},zero[3]={0};
  trace_t overlap;
  trace_t*t=&out->trace;
  if(n){
   assert(n==1);t->entityNum=ENTITYNUM_WORLD;
   if(mode==99){
    t->entityNum=0;t->contents=CONTENTS_BODY;t->fraction=.5f;t->startsolid=qtrue;
    t->plane.normal[0]=-1;t->endpos[0]=55;
   }
   return COD1_SPATIAL_OK;
  }
  segments=0;
  /* Use the server's capsule exchange twice. One hull contains the
   * muzzle but ends before the client. Only the client stops the ray. */
  assert(C1PC_MovingBoxTrace(&overlap,q->start,q->end,zero,zero,low,high,zero,CONTENTS_BODY));
  assert(overlap.startsolid&&!overlap.allsolid&&overlap.fraction==1);
  assert(C1PC_MovingBoxTrace(t,q->start,q->end,zero,zero,low,high,client.ps.origin,CONTENTS_BODY));
  assert(!t->startsolid&&!t->allsolid&&t->fraction==.1f&&t->endpos[0]==10);
  t->entityNum=0;t->startsolid|=overlap.startsolid;
  switch(mode){
  case 84:t->fraction=0;break;
  case 85:t->fraction=1;break;
  case 86:t->allsolid=qtrue;break;
  case 87:t->entityNum=ENTITYNUM_NONE;break;
  case 88:t->entityNum=71;break;
  case 89:t->contents=0;break;
  case 90:t->contents=CONTENTS_SOLID;break;
  case 91:t->contents|=CONTENTS_TRIGGER;break;
  case 92:t->endpos[1]+=.01f;break;
  case 93:t->plane.normal[0]=0;break;
  case 94:t->plane.normal[0]=NAN;break;
  case 95:out->part.actor.generation=3;break;
  case 96:out->part.kind=COD1_LOCATION_BOX;break;
  case 97:t->entityNum=ENTITYNUM_WORLD;break;
  }
  return COD1_SPATIAL_OK;
 }
 if(mode>=60){
  assert(!n);segments=0;
  out->trace.entityNum=ENTITYNUM_WORLD;out->trace.contents=CONTENTS_SOLID;
  out->trace.startsolid=qtrue;out->trace.plane.normal[0]=-1;
  out->trace.fraction=0.3460967f;
  out->trace.endpos[0]=100.f*out->trace.fraction;
  switch(mode){
  case 61:out->trace.fraction=0;break;
  case 62:out->trace.fraction=1;break;
  case 63:out->trace.allsolid=qtrue;break;
  case 64:out->trace.entityNum=ENTITYNUM_NONE;break;
  case 65:out->trace.entityNum=0;break;
  case 66:out->trace.entityNum=71;break;
  case 67:out->trace.contents=0;break;
  case 68:out->trace.contents=CONTENTS_TRIGGER;break;
  case 69:out->trace.contents=COD1_SPATIAL_ACTOR_CONTENTS;break;
  case 70:out->trace.endpos[0]=-1;break;
  case 71:out->trace.endpos[0]=0;break;
  case 72:out->trace.endpos[2]=1;break;
  case 73:out->trace.endpos[0]+=0.01f;break;
  case 74:out->trace.plane.normal[0]=0;break;
  case 75:out->trace.plane.normal[0]=NAN;break;
  case 76:out->part.actor.slot=71;break;
  case 77:out->part.topology=13;break;
  case 78:out->part.kind=COD1_LOCATION_BOX;break;
  case 79:out->trace.contents|=0x10;break;
  }
  return COD1_SPATIAL_OK;
 }
 if(droneTest&&!n){
  out->trace.entityNum=166;out->trace.contents=C1SM_DRONE_CONTENTS;
  out->trace.startsolid=mode==48;out->trace.plane.normal[0]=-1;
  return COD1_SPATIAL_OK;
 }
 if((mode>=41&&mode<=45&&!n)||(mode==46&&n==2)){
  out->trace.entityNum=166;out->trace.contents=mode==42?0:CONTENTS_SOLID;
  if(mode==43)out->part.actor.slot=71;
  if(mode==44)out->trace.startsolid=qtrue;
  if(mode==45)out->trace.contents=CONTENTS_TRIGGER;
  return COD1_SPATIAL_OK;
 }
 if((mode==21&&!n)||((mode==22||mode==40)&&n==2)){out->trace.entityNum=70;return COD1_SPATIAL_OK;}
 if(!n){
  out->part.kind=COD1_LOCATION_BOX;out->part.model=2;out->part.bone=9;
  out->part.actor=key;out->part.topology=13;
  switch(mode){
  case 1:out->part.bone=10;break;
  case 2:out->part.model=3;break;
  case 3:out->part.topology++;break;
  case 4:out->part.actor.generation++;break;
  case 5:out->part.actor.slot=72;break;
  case 6:out->trace.fraction=NAN;break;
  case 7:out->bytes--;break;
  case 8:return COD1_SPATIAL_STALE;
 case 59:((cod1LocationTraceRequest_t*)q)->mask=0;break;
  case 9:case 23:case 24:case 40:cod1Sentients[0].defaults.team=2;break;
  case 10:cod1Actors[0].alive=0;break;
  case 11:cod1Actors[0].spatial.busy=1;break;
  case 12:cod1Actors[0].nativeData.entity.takedamage=0;break;
  case 13:cod1Actors[0].dobj.busy=1;break;
  case 14:out->trace.startsolid=1;break;
  case 15:out->part.kind=0;break;
  case 16:out->part.kind=3;break;
  }
  if(mode==48)out->part.kind=COD1_LOCATION_SURFACE;
 if(mode>=25&&mode<=39){
   out->trace.startsolid=qtrue;out->trace.contents=COD1_SPATIAL_ACTOR_CONTENTS;
   switch(mode){
   case 26:out->part.kind=COD1_LOCATION_SURFACE;break;
   case 27:out->trace.allsolid=qtrue;break;
   case 28:out->trace.fraction=0;break;
   case 29:out->trace.fraction=1;break;
   case 30:out->trace.endpos[0]=0;break;
   case 31:out->part.kind=0;break;
   case 32:out->part.topology++;break;
   case 33:out->part.actor.generation++;break;
   case 34:out->trace.contents=CONTENTS_SOLID;break;
   case 35:out->trace.entityNum=ENTITYNUM_WORLD;break;
   case 36:cod1Sentients[0].defaults.team=2;break;
   case 37:out->trace.endpos[0]=-1;break;
   case 38:out->trace.endpos[0]=-0.0f;out->trace.endpos[1]=7;break;
   case 39:out->trace.endpos[0]=NAN;break;
   }
  }
 }else if(n==1){
  if(mode==17||mode==24)valid=0;
  if(mode==18)cod1Sentients[0].defaults.team=2;
  if(mode==19)cod1Actors[0].dobj.summary.topologySerial++;
  if(mode==20)fence=0;
 if(mode==55)bodyOwner=0;
 if(mode==56)cod1Actors[0].nativeData.entity.nativeContents=CONTENTS_CORPSE;
 if(mode==57)cod1Actors[0].alive=1;
 if(mode==58)cod1Actors[0].alive=0;
 }
 return COD1_SPATIAL_OK;
}
/* The vehicle owner and its bank are separate from the client lease. */
static struct {unsigned count;struct {int bulletDamage,grenadeDamage,projectileDamage;} definitions[2];}gscVehicleBank={2,{{0},{1}}};
enum {C1V14_DEFINITIONS=2};
static int gscVehicleBusy,gscVehicleCancelled,gscTestSession=1,gscTestId=17,gscVehicleBankEpoch=5;
vmCvar_t g_gametype;
typedef struct {unsigned serial,program;int deleteAttempted;
 struct {int entity,definition;} record;struct {uint64_t topologySerial;} topology;} GscVehicleRow;
static GscVehicleRow truck={9,27,0,{70,1},{37}};
#define G_Cod1EntityMapEpoch() 5
#define G_Cod1MapEntities() 1
static GscEntityRef tank={5,84,11},truckRef={5,70,3};
static int hullNotices,hullFault,hullAmount,hullDeaths;
int G_Cod1VehicleAfterDeath(const GscEntityRef*owner){
 assert((rayOwner==69||hullNotices==2)&&g_entities[owner->slot].health<=0);hullDeaths++;return 1;
}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
#define G_Cod1EntitySameAllocation(r) (GscVehicleRef(r,&truckRef)||GscVehicleRef(r,&tank))
void G_Cod1GscTestCombatCapture(gentity_t*t,gentity_t*owner,GscCombatEventTicket*q){
 assert(t==g_entities+70&&owner==g_entities+84);
 q->tracked=1;q->owner=truckRef;q->attacker.kind=GSC_EVENT_ENTITY;q->attacker.entity=tank;
 if(hullFault==1)q->attacker.entity.generation++;
}
static int G_Cod1GscVehicleImpactEvent(const GscCombatEventTicket*q,int take,int damage){
 assert(GscVehicleRef(&q->owner,&truckRef)&&GscVehicleRef(&q->attacker.entity,&tank));
 assert(!hullNotices?(damage&&take==hullAmount):(!damage&&!take));
 ++hullNotices;
 if(hullFault==2)tank.generation++;
 if(hullFault==3)truck.topology.topologySerial++;
 return hullFault!=3+hullNotices;
}
static int detached;
static GscVehicleRow*GscVehicleFind(const GscEntityRef*r){return !detached&&r->slot==70?&truck:NULL;}
static int GscVehicleCommitted(GscVehicleRow*r,const GscEntityRef*q,uint64_t serial){return r==&truck&&serial==9;}
static int GscVehiclePrepared(GscVehicleRow*r){return g_entities[70].r.linked&&g_entities[70].takedamage;}
@VEHICLE@
#undef G_Cod1EntitySameAllocation
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorBulletStrikePlan(C1ActorBulletStrike*h){
 if(mode>=110){
  if(h->source.entity.slot!=72||h->source.serial!=9||h->victim.serial!=8||
     h->victim.entity.slot!=71||h->part.topology!=13||h->incident<40||h->incident>44||
     h->point[0]!=21||h->direction[0]!=1||h->afterPlayer)return 0;
  h->plan.take=mode==118?0:h->incident;
  h->plan.after=g_entities[71].health-h->plan.take;
  return 1;
 }
 if(mode==40){
  h->plan.take=100;h->plan.after=15;
  h->gunPain.stop=1;h->gunPain.gun=(GscEntityRef){5,68,31};
 }
 return (mode==23||mode==24||mode==36||mode==40)&&(factoryRay?
  (!h->source.serial&&TurretUnmannedFiring(&h->turret,h->sourceTeam)):
  (h->source.entity.slot==72&&h->source.serial==9))&&
  h->victim.entity.slot==71&&h->victim.serial==8&&h->incident==125&&
  !h->afterPlayer&&h->point[0]==10&&h->direction[0]==1&&h->part.topology==13;
}
static int ActorBulletStrikeCurrent(const C1ActorBulletStrike*h){
 C1ActorBulletStrike copy=*h;
 return ActorBulletStrikePlan(&copy)&&valid&&cod1Sentients[0].defaults.team==2;
}
static int ActorBulletStrikePredict(C1ActorBulletStrike*h,const C1ActorBulletStrike*before){
 return !before&&ActorBulletStrikePlan(h);
}
static int ActorBulletStrikePending(const C1ActorBulletStrike*h,const C1ActorBulletStrike*before){
 return !before&&ActorBulletStrikeCurrent(h);
}
#define G_Cod1EntitySameAllocation(r) (ActorRefEqual((r),&barrier))
#include "gsc_host/g_cod1_bullet_brush.h"
#undef G_Cod1EntitySameAllocation
static char reason[512];
static int reports;
#define G_Printf(...) (++reports,snprintf(reason,sizeof(reason),__VA_ARGS__))
@RAY@
#undef G_Printf
/* Run the real contact, impact and commit path. Model resources,
 * spatial callbacks, notification and death cleanup are separate tests. */
typedef struct {
 int asset,definition;
 GscEntityRef enemy;
 float forward[3];
 struct {float origin[3];} focus,eye;
} C1ActorAction;
static c1tsRandom_t cod1TurretShotRandom;
static int links,drops,prepared,died,areas,events;
static double baseDamage;
static const int fixtureWeapon=1;
static int ActorActionCurrent(C1ALCall*c,const C1ActorAction*s,unsigned id){
 return fence&&c->mapEye&&s->asset==(int)id;
}
static int areaFault,probed,notified;
static GscActorLookRequest swing;
static int actorStage,actorCommit;
static int ActorBulletStrikeCommit(const C1ActorBulletStrike*);
static int MapSessionActorBullet(int(*current)(void*),void*ctx,const void*q,
 const GscEntityRef*victim,int amount,int lethal,int after,const GscEntityRef*gun,unsigned segment){
 assert(!segment&&!actorStage&&q==&swing&&ActorRefEqual(victim,&lease.entity)&&!after&&!gun);
 assert(amount>=40&&amount<=44&&lethal==(g_entities[71].health<=amount));
 ++actorStage;
 if(mode==116)valid=0;
 return mode!=115;
}
static int G_Cod1MeleeBrushHit(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                              const GscEntityRef*trigger,int damage){
 assert(q==&swing&&trigger->slot==70&&damage==baseDamage&&events==0);
 ++notified;
 if(areaFault==23)fence=0;
 return areaFault!=22;
}
int trap_Cod1SpatialArea(const cod1SpatialAreaQuery_t*q,int*slots,int cap,int*count){
 gentity_t*t=g_entities+70;
 ++areas;
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->contentsMask==(0x400000u|CONTENTS_TRIGGER)&&cap==MAX_GENTITIES);
 if(mode>=58&&mode<=74){
  if(mode==73)g_entities[70].r.linkcount++;
  *count=0;return COD1_SPATIAL_OK;
 }
 assert(q->mins[0]==5&&q->maxs[0]==(mode==1||mode==21?69:21));
 memset(t,0,sizeof(*t));t->s.number=70;t->inuse=qtrue;t->r.linked=qtrue;
 t->classname="trigger_damage";t->s.modelindex=17;
 slots[0]=70;*count=1;
 if(areaFault==1)t->inuse=qfalse;
 if(areaFault==2)t->r.linked=qfalse;
 if(areaFault==3)t->s.number=1;
 if(areaFault==4)t->classname=NULL;
 if(areaFault==5)*count=MAX_GENTITIES+1;
 if(areaFault==6)slots[0]=ENTITYNUM_WORLD;
 return mode==9?COD1_SPATIAL_STALE:COD1_SPATIAL_OK;
}
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*ref,uint64_t gen){
 return gen==3&&ref->generation==gen&&ref->slot==70&&areaFault!=7&&!(areaFault==8&&probed);
}
void trap_TraceUseEntity(trace_t*t,const vec3_t from,const vec3_t to,int n){
 assert(n==70&&from[0]==5&&to[0]==(mode==1||mode==21?69:21));
 ++probed;
 t->fraction=1;t->entityNum=ENTITYNUM_NONE;VectorCopy(to,t->endpos);
 if(areaFault==9)g_entities[n].s.modelindex++;
 if(areaFault==10)g_entities[n].r.currentAngles[0]++;
 if(areaFault==11)g_entities[n].r.currentOrigin[1]++;
 if(areaFault==12)fence=0;
 if(areaFault==13)t->fraction=NAN;
 if(areaFault==14)t->fraction=.5f;
 if(areaFault==15)t->startsolid=qtrue;
 if(areaFault==16)t->allsolid=qtrue;
 if(areaFault==17)t->entityNum=n;
 if(areaFault==18)t->endpos[1]++;
 if(areaFault>=19){
  t->entityNum=n;
  if(areaFault==20)t->startsolid=qtrue;
  else if(areaFault==21)t->allsolid=qtrue;
  else t->fraction=.375f;
 }
}
#define Q_stricmp _stricmp
#define VectorCompare(x,y) (memcmp((x),(y),12)==0)
static gentity_t*TurretShotAllocate(const float*end,GscEntityRef*out){
 assert(end[0]==21);++events;
 if(mode==10)return NULL;
 out->epoch=5;out->generation=3;out->slot=73;
 if(mode==11)fence=0;
 if(mode==12)player.serial++;
 if(mode==13)g_entities[0].flags++;
 if(mode==14)client.ps.velocity[0]++;
 if(mode==114)valid=0;
 if(mode==74)g_entities[70].r.linkcount++;
 if(loseFade)g_reloading.integer=0;
 return &g_entities[73];
}
static void TurretShotDrop(const GscEntityRef*ref){++drops;}
static int ActorBulletPlayerDeath(C1ALCall*c,C1ActorBulletContact*v){
 assert(v->after.remaining<=0);++prepared;return mode!=15;
}
static void ActorBulletPlayerDie(const C1ActorBulletContact*v,const GscEntityRef*attacker){
 assert(attacker->slot==EMITTER&&v->after.remaining<=0);++died;
}
static int StrikeTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->owner==72&&q->mask==0x0280e031&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(q->start[0]==5&&q->end[0]==69&&q->priorities[0]==1&&!q->priorities[18]);
 ++calls;
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 out->trace.fraction=mode==1?1.0f:.25f;out->trace.endpos[0]=mode==1?69:21;
 out->trace.entityNum=mode==1?ENTITYNUM_NONE:mode==2?ENTITYNUM_WORLD:mode==8?71:0;
 if(mode==3)out->trace.surfaceFlags=0x10;
 if(mode==4)out->trace.fraction=NAN;
 if(mode==5)out->trace.startsolid=1;
 if(mode==6)out->part.kind=COD1_LOCATION_BOX;
 if(mode==7)return COD1_SPATIAL_STALE;
 if(mode>=21&&mode<=26){
  const float low[]={-10,-10,-20},high[]={10,10,20},zero[3]={0};
  trace_t overlap;
  assert(C1PC_MovingBoxTrace(&overlap,q->start,q->end,zero,zero,low,high,zero,CONTENTS_BODY));
  assert(overlap.startsolid&&!overlap.allsolid&&overlap.fraction==1);
  out->trace.fraction=1;out->trace.entityNum=ENTITYNUM_NONE;
  VectorCopy(q->end,out->trace.endpos);out->trace.startsolid=overlap.startsolid;
  if(mode==22)out->trace.startsolid=(qboolean)2;
  if(mode==23)out->trace.allsolid=qtrue;
  if(mode==24)out->trace.endpos[2]=.01f;
  if(mode==25)out->trace.entityNum=0;
  if(mode==26)out->part.actor.slot=71;
 }
 if(mode>=27&&mode<=36){
  /* A losing box contributes startsolid to a later player or world
   * impact. The winning plane and endpoint must still be its own. */
  const float low[]={-10,-10,-20},high[]={10,10,20},zero[3]={0};
  trace_t overlap;
  assert(C1PC_MovingBoxTrace(&overlap,q->start,q->end,zero,zero,low,high,zero,CONTENTS_BODY));
  assert(overlap.startsolid&&!overlap.allsolid&&overlap.fraction==1);
  out->trace.startsolid=overlap.startsolid;out->trace.plane.normal[0]=-1;
  out->trace.contents=CONTENTS_BODY;
  if(mode==28||mode==36)out->trace.entityNum=ENTITYNUM_WORLD;
  if(mode==28||mode==29)out->trace.contents=CONTENTS_SOLID;
  if(mode==30)out->trace.plane.normal[0]=0;
  if(mode==31)out->trace.startsolid=(qboolean)2;
  if(mode==32)out->trace.allsolid=qtrue;
  if(mode==33)out->trace.fraction=0;
  if(mode==34)out->trace.endpos[2]=.01f;
  if(mode==35)out->trace.entityNum=71;
 }
 if(mode>=58&&mode<=74){
  const float lo[]={21.125f,-36,-36},hi[]={93.125f,36,36},zero[3]={0};
  trace_t*t=&out->trace;
  assert(C1PC_MovingBoxTrace(t,q->start,q->end,zero,zero,lo,hi,zero,0x2080));
  assert(!t->startsolid&&!t->allsolid&&t->fraction==.25f);
  t->entityNum=70;VectorSet(t->endpos,21,0,0);
  if(mode==59)t->startsolid=qtrue;
  if(mode==60)t->entityNum=72;
  if(mode==61)t->entityNum=-1;
  if(mode==62)t->contents=CONTENTS_BODY;
  if(mode==63)t->contents=0x2000;
  if(mode==64)t->plane.normal[0]=1;
  if(mode==65)t->plane.normal[0]=0;
  if(mode==66)t->endpos[2]=.01f;
  if(mode==67)t->surfaceFlags=0x10;
  if(mode==68)t->startsolid=(qboolean)2;
  if(mode==69)t->plane.normal[1]=1;
 }
 if(mode>=37&&mode<=57){
  const float mins[]={-70,-70,-70},maxs[]={70,70,70},zero[3]={0};
  trace_t*t=&out->trace;
  assert(C1PC_MovingBoxTrace(t,q->start,q->end,zero,zero,mins,maxs,zero,0x2080));
  assert(t->allsolid&&t->startsolid&&t->fraction==0);
  t->entityNum=70;t->contents=0;VectorCopy(q->start,t->endpos);
  switch(mode){
  case 38:t->fraction=.1f;break;
  case 39:t->startsolid=0;break;
  case 40:t->allsolid=(qboolean)2;break;
  case 41:t->entityNum=0;break;
  case 42:t->entityNum=ENTITYNUM_WORLD;break;
  case 43:t->entityNum=q->owner;break;
  case 44:out->part.actor.slot=70;break;
  case 45:t->plane.dist=1;break;
  case 46:t->plane.normal[0]=1;break;
  case 47:t->surfaceFlags=0x10;break;
  case 48:t->contents=CONTENTS_BODY;break;
  case 49:t->endpos[1]+=.01f;break;
  case 50:t->allsolid=0;break;
  }
 }
 if(mode>=110){
  out->trace.entityNum=71;
  out->part.kind=mode==110?COD1_LOCATION_BOX:COD1_LOCATION_SURFACE;
  out->part.actor=key;out->part.topology=13;
  if(mode==112)out->part.topology++;
  if(mode==113)out->part.actor.slot++;
  if(mode==117)out->trace.fraction=1;
   if(mode>=120){
    const float low[]={-10,-10,-20},high[]={10,10,20},zero[3]={0};
    trace_t overlap;
    assert(C1PC_MovingBoxTrace(&overlap,q->start,q->end,zero,zero,low,high,zero,CONTENTS_BODY));
    assert(overlap.startsolid&&!overlap.allsolid&&overlap.fraction==1);
    out->trace.startsolid|=overlap.startsolid;
    out->trace.plane.normal[0]=-1;
    if(mode==120)out->part.kind=COD1_LOCATION_BOX;
    if(mode==122)out->trace.startsolid=(qboolean)2;
    if(mode==123)out->trace.allsolid=qtrue;
    if(mode==124)out->trace.endpos[1]=.01f;
    if(mode==125)out->trace.plane.normal[0]=0;
    if(mode==126)out->trace.fraction=0;
    if(mode==127)out->part.topology++;
    if(mode==128)out->part.actor.slot++;
   }
 }
 return COD1_SPATIAL_OK;
}
#define G_Cod1EntitySameAllocation(r) ((r)->slot==73&&mode!=16)
#define trap_Cod1LocationTrace StrikeTrace
#define CW_Get(i) ((i)==19?&fixtureWeapon:NULL)
#define CW_String(d,k) ("meleeDamage")
#define CW_Number(d,k) (baseDamage)
#define cwDef_t int
#define DirToByte(n) 9
#define trap_LinkEntity(e) (++links)
#define G_Printf(...) ((void)0)
vmCvar_t g_debugMove;
@MELEE@
static void strikes(void){
 unsigned i;
 for(mode=0;mode<=74;mode++)for(i=0;i<256;i++){
  const int vehicleHit=mode==58||mode==59;
  const int playerHit=mode==0||mode==27,worldHit=mode==2||mode==28;
  C1ALCall c={0};
  C1ActorAction s={0};
  gentity_t*e=g_entities+73,*t=g_entities;
  GscActorLookReply out={0};
  uint32_t seed=1234567+i;
  const int base=i%2?40:150;
  const int damage=base+(int)(C1TB_Draw(&seed)%5);
  const int health=mode==15?1:i%4<2?100:38;
  int ok;
  memset(t,0,sizeof(*t));memset(e,0,sizeof(*e));memset(&client,0,sizeof(client));
  level.num_entities=74;t->client=&client;t->takedamage=qtrue;
  t->health=health;player.serial=1;player.entity.generation=3;
  c.entity.slot=72;c.entity.generation=2;c.entity.epoch=5;c.mapEye=2;
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  if(i%3){s.focus.origin[0]=25;s.enemy=player.entity;}
  calls=links=drops=prepared=died=areas=events=0;fence=1;
  cod1TurretShotRandom.crt=1234567+i;baseDamage=base;
  if(mode==17)baseDamage=34.5;
  if(mode==18)baseDamage=NAN;
  if(mode==19)t->takedamage=qfalse;
  if(mode==20)client.ps.pm_type=PM_DEAD;
  out.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  if(mode>=37){
   gentity_t*b=g_entities+70,old=*b;
   memset(b,0,sizeof(*b));b->s.number=70;b->s.eType=ET_GENERAL;
   b->s.density=COD1_VEHICLE_NET_MARKER;b->health=380;b->r.contents=0x2080;
   b->inuse=b->r.linked=b->takedamage=qtrue;
   VectorSet(b->r.mins,-70,-70,-70);VectorSet(b->r.maxs,70,70,70);
   switch(mode){
   case 51:b->s.number++;break;
   case 52:b->r.linked=qfalse;break;
   case 53:b->s.density=COD1_SCRIPT_MODEL_NET_MARKER;break;
   case 54:b->r.contents=0;break;
   case 55:truck.deleteAttempted=1;break;
   case 56:b->r.maxs[0]=66;break;
   case 57:b->r.bmodel=qtrue;break;
   case 70:b->r.linked=qfalse;break;
   case 71:b->s.density=COD1_SCRIPT_MODEL_NET_MARKER;break;
   case 72:truck.deleteAttempted=1;break;
   }
   if(mode>=58){
    VectorSet(b->r.mins,21.125f,-36,-36);VectorSet(b->r.maxs,93.125f,36,36);
    if(i&1)b->health=-999;
   }
   ok=ActorActionWorld(&c,&s,&out);
   assert(b->health==(mode>=58&&(i&1)?-999:380)&&!prepared);
   truck.deleteAttempted=0;*b=old;
  }else ok=ActorActionWorld(&c,&s,&out);
  assert(ok==(mode<4||mode==21||mode==37||playerHit||worldHit||vehicleHit)&&calls==1);
  if(mode>=21&&!playerHit&&!worldHit&&!vehicleHit)
   assert(areas==(mode==21||mode>=73)&&events==(mode==74)&&drops==events);
  assert(links==(playerHit||worldHit||vehicleHit)&&(!links||!drops));
  if(links){
   assert(e->s.eType==ET_EVENTS+EV_COD1_MELEE_HIT&&e->s.eventParm==20);
   assert(e->s.otherEntityNum2==72&&e->s.otherEntityNum==(worldHit?ENTITYNUM_WORLD:vehicleHit?70:0));
   assert(areas==1&&events==1);
  }
  if(playerHit){
   int amount;
   GscEntityRef victim;
   assert(cod1TurretShotRandom.crt==seed&&t->health==health-damage);
   assert(died==(health<=damage)&&prepared==died);
   assert(GscActorHit14Read(&out,&c.entity,&victim,&amount));
   assert(victim.generation==3&&!victim.slot&&amount==damage);
   assert(out.kind==(died?GSC_ACTOR_LOOK_RESULT_LETHAL:GSC_ACTOR_LOOK_RESULT_DAMAGE));
  }else{
   assert(!died&&t->health==health&&cod1TurretShotRandom.crt==1234567+i);
   assert(out.kind==GSC_ACTOR_LOOK_RESULT_VOID);
  }
 }
 for(i=0;i<11;i++){
  C1ALCall c={0};C1ActorAction s={0};GscActorLookReply out={0};
  gentity_t*t=g_entities;
  memset(t,0,sizeof(*t));memset(&client,0,sizeof(client));
  t->client=&client;t->health=i==7?0:1;t->takedamage=qtrue;
  t->r.linked=i!=5;client.ps.pm_type=i==6?PM_DEAD:PM_FREEZE;
  client.ps.persistant[PERS_HWEAPON_USE]=i==8;
  client.noclip=i==9;
  mode=i==1?27:0;player.serial=1;
  g_reloading.integer=i==2?RELOAD_ENDGAME:i==3?0:i==4?RELOAD_FAILED:RELOAD_NEXTMAP_WAITING;
  c.entity.slot=72;c.entity.generation=2;c.entity.epoch=5;c.mapEye=2;
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  loseFade=i==10;calls=links=drops=prepared=died=areas=events=0;fence=1;
  cod1TurretShotRandom.crt=12345;baseDamage=150;
  out.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  assert(ActorActionWorld(&c,&s,&out)==(i<3)&&calls==1);
  assert(links==(i<3)&&events==(i<3||i==10)&&drops==(i==10));
  assert(!prepared&&!died&&t->health==(i==7?0:1)&&!client.ps.pm_time&&!client.ps.velocity[0]);
  assert(!client.damage_blood&&out.kind==GSC_ACTOR_LOOK_RESULT_VOID);
  assert((cod1TurretShotRandom.crt!=12345)==(i<3));
 }
 g_reloading.integer=loseFade=0;memset(&client,0,sizeof(client));
 for(areaFault=1;areaFault<=18;areaFault++){
  C1ALCall c={0};
  C1ActorAction s={0};
  GscActorLookReply out={0};
  mode=0;fence=1;probed=events=links=0;c.entity.slot=72;c.mapEye=2;
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  assert(!ActorActionWorld(&c,&s,&out)&&!events&&!links);
  assert(probed==(areaFault>=8));
 }
 for(mode=1;mode<=21;mode+=20)for(areaFault=19;areaFault<=23;areaFault++){
  C1ALCall c={0};
  C1ActorAction s={0};
  GscActorLookReply out={0};
  fence=1;notified=probed=events=links=0;c.entity.slot=72;c.mapEye=2;
  c.source=&swing;c.bytes=sizeof(swing);
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  baseDamage=40;
  assert(ActorActionWorld(&c,&s,&out)==(areaFault<22));
  assert(probed==1&&notified==1&&!events&&!links);
 }
 puts("PASS 18 brush and area refusals, clipped misses, 10 damage-trigger contacts including stale owners");
 puts("PASS 19200 melee traces, player and world, vehicle surfaces, overlaps, stale owners, event and RNG");
 areaFault=0;
 for(mode=110;mode<=128;mode++)for(i=0;i<32;i++){
  C1ALCall c={0};C1ActorAction s={0};GscActorLookReply out={0};
  cod1ActorRecord_t*a=cod1Actors;
  uint32_t before=738+i,seed=before;
  const int base=40,amount=base+(int)(C1TB_Draw(&seed)%5u),hp=i&1?40:112;
  const int accepted=mode==110||mode==111||(mode>=118&&mode<=121);
  const int hit=mode==110||(mode>=119&&mode<=121);
  *a=(cod1ActorRecord_t){0};
  a->nativeDataInitialized=a->alive=a->spatial.linked=a->dobj.present=1;
  a->nativeData.entity.takedamage=mode!=118;
  a->dobj.summary.topologySerial=13;a->dobj.summary.boneCount=10;a->dobj.summary.modelCount=3;
  cod1Sentients[0].defaults.team=mode==111?1:2;cod1Sentients[1].defaults.team=1;
  c.entity=(GscEntityRef){5,72,2};c.mapEye=2;c.lease.entity=c.entity;
  c.lease.serial=9;c.lease.kind=COD1_ACTOR_LEASE_ACTOR;c.lease.sentientIndex=1;c.source=&swing;
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  fence=valid=1;links=events=calls=areas=drops=actorCommit=actorStage=0;
  level.num_entities=74;g_entities[71].health=hp;baseDamage=base;cod1TurretShotRandom.crt=before;
  out.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  assert(ActorActionWorld(&c,&s,&out)==accepted&&calls==1);
  assert(links==accepted&&actorCommit==(hit||mode==118)&&actorStage==(hit||mode==115||mode==116));
  assert(g_entities[71].health==hp-(hit?amount:0)&&cod1TurretShotRandom.crt==(hit?seed:before));
  assert(out.kind==GSC_ACTOR_LOOK_RESULT_VOID&&events==links+drops);
  if(links)assert(g_entities[73].s.otherEntityNum==71&&g_entities[73].s.otherEntityNum2==72);
 }
  puts("PASS 608 actor melee cases including overlaps, both body types, ally and immunity");
}

#undef trap_Cod1LocationTrace
#undef G_Cod1EntitySameAllocation
static float forward[3]={1,0,0};
static int playerSegments;
static int G_Cod1PlayerDamageTriggers(const GscEntityRef*p,const vec3_t start,const vec3_t end,int amount,int piercing){
 assert(!p->slot&&p->epoch==5&&start[0]==playerSegments*10&&amount==96&&piercing==rifle);
 return ++playerSegments!=rejectSegment;
}
static int playerAllocation(const GscEntityRef*p){return ActorRefEqual(p,&player.entity);}
#define G_Cod1EntitySameAllocation(p) playerAllocation(p)
#define G_Cod1ActorShotActive() 1
#define G_Cod1ActorShotDamage(...) (abort(),0)
#define G_TempEntity(...) (abort(),(gentity_t*)0)
#define CI_WriteEvent(...) abort()
@PLAYER_RAY@
#undef CI_WriteEvent
#undef G_TempEntity
#undef G_Cod1ActorShotDamage
#undef G_Cod1ActorShotActive
#undef G_Cod1EntitySameAllocation
@TURRET@
int main(void){
 level.num_entities=73;g_knockback.value=1000;
 lease.entity.slot=71;lease.entity.epoch=5;lease.entity.generation=3;
 lease.kind=COD1_ACTOR_LEASE_ACTOR;lease.serial=8;
 key.slot=71;key.epoch=5;key.generation=3;key.lease=8;
 player.serial=1;player.kind=COD1_ACTOR_LEASE_PLAYER;player.entity.epoch=5;
 g_entities[0].client=&client;g_entities[0].takedamage=qtrue;
 g_entities[0].health=600;client.ps.origin[0]=20;
 for(;rayOwner>=69;rayOwner-=3)for(rifle=0;rifle<=1;rifle++)for(mode=0;mode<=195;mode++){
  if(mode==21||mode==22||(mode>=40&&mode<47)||(mode>=100&&mode<150))continue;
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;
  trace_t trace={0};int stage=0,ok;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  cod1ActorRecord_t*a=cod1Actors;
  memset(a,0,sizeof(*a));calls=0;valid=fence=1;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  a->nativeDataInitialized=a->alive=a->spatial.linked=a->dobj.present=a->nativeData.entity.takedamage=1;
  a->dobj.summary.topologySerial=13;a->dobj.summary.boneCount=10;a->dobj.summary.modelCount=3;
  cod1Sentients[0].defaults.team=1;
  bodyOwner=0;reports=0;reason[0]=0;
  client.ps.origin[0]=mode>=80?20.125f:20.f;
  client.ps.origin[1]=mode==81?8.f:mode==82?8.25f:0.f;
  if(mode>=150){segments=0;client.ps.origin[1]=mode==151?7:13;}
  gentity_t savedPlayer=g_entities[0];
  if(mode>=175){
   gentity_t*e=g_entities;
   client.ps.origin[0]=mode==178?15.125f:15.08f;
   client.ps.origin[1]=mode==176?9.f:0.f;
   e->inuse=e->r.linked=qtrue;e->r.contents=CONTENTS_BODY;e->r.svFlags=SVF_CAPSULE;
   VectorCopy(client.ps.origin,e->r.currentOrigin);
   VectorSet(e->r.mins,-15,-15,-24);VectorSet(e->r.maxs,15,15,48);
  }else if(mode>=158){start[2]=.120250f;end[2]=-15;}
  if(mode>=47&&mode<=58){
   bodyOwner=mode==49?0:mode==50?2:1;
   a->alive=mode==58;
   a->nativeData.entity.health=mode==51?10:-10;
   g_entities[71].health=mode==52?-11:a->nativeData.entity.health;
   a->nativeData.entity.nativeContents=mode==53?CONTENTS_CORPSE:COD1_SPATIAL_ACTOR_CONTENTS;
   if(mode==54)a->nativeData.entity.takedamage=0;
  }
  C1B14TraceRequest(&q,rayOwner,rifle,start,end);
  c.lease.entity=c.entity;c.lease.serial=9;
  if(rayOwner==72)ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed);
  else{
   C1ActorRay ray={c.entity,c.lease,1,mountedFence,&rayOwner,
       {c.entity,c.now,NULL,mountedFence,&rayOwner,&pathSeed,C1TB_Draw}};
   ok=ActorBulletRay(&ray,&v,&q,&trace,dir,1,rifle,125,&stage);
  }
  if(mode>=175){
   const int strike=mode==175||mode==178;
   if(mode<=178){
    const int through=!strike||rifle;
    assert(ok&&calls==1+through&&segments==calls&&v.player.serial&&ActorBulletContactCurrent(&v));
    assert(!v.strikes&&!v.allies&&v.damage==(strike?125:0)&&incident[0]==125);
    if(through)assert(q.owner==0&&incident[1]==(strike?62:125)&&trace.entityNum==ENTITYNUM_WORLD);
    else assert(trace.entityNum==0&&!trace.fraction&&trace.startsolid);
   }else assert(!ok&&stage==2&&calls==1&&!segments&&!v.player.serial&&!v.damage);
   g_entities[0]=savedPlayer;
   continue;
  }
  if(mode>=158){
   assert(ok==(mode<=159)&&calls==1&&segments==ok&&!v.player.serial&&
      !v.strikes&&!v.allies&&!v.damage&&g_entities[0].health==600);
   if(ok)assert(incident[0]==125&&trace.entityNum==ENTITYNUM_WORLD&&
      trace.fraction==0&&!memcmp(start,trace.endpos,sizeof(start)));
   else assert(stage==2);
   continue;
  }
  if(mode>=150){
   const int struck=mode==151;
   assert(g_entities[0].health==600&&v.damage==(struck?125:0)&&incident[0]==125);
   if(struck)assert(v.after.remaining==475);
   if(mode<=151){
    const int through=!struck||rifle;
    assert(ok&&calls==(through?4:1)&&segments==calls&&v.allies==through);
    assert(ActorBulletContactCurrent(&v)&&trace.entityNum==(through?ENTITYNUM_WORLD:0));
    for(int j=1;j<calls;j++)assert(incident[j]==(struck?62:125));
   }else{
    const int stale=mode==152||mode==153||mode==157;
    assert(!ok&&stage==(stale?2:3)&&calls==(mode==155?2:3)&&segments==calls-1);
    assert(!!ActorBulletContactCurrent(&v)==!stale);
    if(mode==153)player.entity.generation--;
    if(mode==157)a->dobj.summary.topologySerial--;
   }
   continue;
  }
  assert(reports==(!ok&&stage==2));
  if(reports){
   const char*why=mode==8?"refused spatial ":mode==59?"refused request ":mode==20?"refused shooter ":
     calls==2&&mode!=99?"refused contact ":"refused location ";
   assert(strstr(reason,why)&&strstr(reason,"shooter=72 ")&&
          strstr(reason,calls==2?(mode==99?"depth=1 exclude=0 ":"depth=1 exclude=71 "):"depth=0 exclude="));
  }
  if(mode>=80){
   assert(!v.strikes&&!v.allies&&g_entities[0].health==600);
   if(mode==98){
    assert(!ok&&calls==1&&segments==1&&stage==15&&!ActorBulletContactCurrent(&v));
    client.ps.velocity[0]--;
   }else if(mode==99&&rifle){
    assert(!ok&&calls==2&&segments==1&&stage==2&&v.damage==125);
   }else if(mode<84||mode==99){
    int strike=mode!=82&&mode!=83,through=!strike||rifle;
    assert(ok&&calls==1+through&&segments==calls&&ActorBulletContactCurrent(&v));
    assert(v.damage==(strike?125:0)&&incident[0]==125);
    if(strike)assert(v.after.remaining==475);
    if(through)assert(incident[1]==(strike?62:125)&&trace.entityNum==ENTITYNUM_WORLD);
    else assert(trace.entityNum==0&&trace.startsolid&&trace.endpos[0]==10);
    g_entities[0].health--;assert(!ActorBulletContactCurrent(&v));g_entities[0].health++;
     if(mode==80){
      C1ActorBulletContact frozen={0},ordinary={0};
      g_reloading.integer=RELOAD_NEXTMAP_WAITING;
      client.ps.pm_type=PM_FREEZE;g_entities[0].r.linked=qtrue;calls=segments=0;
      assert(!ActorPlayerContactCapture(c.entity.epoch,&ordinary,0));
      C1B14TraceRequest(&q,rayOwner,rifle,start,end);
      C1ActorRay ray={c.entity,c.lease,1,mountedFence,&rayOwner,
          {c.entity,c.now,NULL,mountedFence,&rayOwner,&pathSeed,C1TB_Draw}};
      if(rayOwner==72)assert(ActorBulletTrace(&c,&frozen,&q,&trace,dir,1,rifle,125,&stage,&pathSeed));
      else assert(ActorBulletRay(&ray,&frozen,&q,&trace,dir,1,rifle,125,&stage));
      assert(frozen.player.serial&&!frozen.damage&&frozen.after.remaining==600&&calls==1+rifle);
      assert(ActorBulletContactCurrent(&frozen)&&!ActorPlayerImpactApply(&frozen));
      assert(!rifle||incident[1]==62);
      g_reloading.integer=0;assert(!ActorBulletContactCurrent(&frozen));
      client.ps.pm_type=PM_NORMAL;g_entities[0].r.linked=qfalse;
     }
   }else assert(!ok&&stage==2&&calls==1&&!segments&&!v.player.serial&&!v.damage);
   continue;
  }
  if(mode>=60){
   assert(ok==(mode==60)&&calls==1&&!v.strikes&&!v.allies&&!v.damage&&g_entities[0].health==600);
   assert(segments==ok&&trace.startsolid);
   if(ok)assert(incident[0]==125&&trace.entityNum==ENTITYNUM_WORLD&&trace.fraction==0.3460967f&&
      trace.endpos[0]==100.f*trace.fraction);
   continue;
  }
  if(mode==23||mode==24||mode==36){
   assert(!v.allies&&v.strikes==1&&v.struck[0].incident==125&&g_entities[0].health==600);
   if(mode==24&&rifle)assert(!ok&&!ActorBulletContactCurrent(&v)&&calls==2);
   else{
    assert(ok&&ActorBulletContactCurrent(&v)&&calls==(rifle?3:1));
    assert(v.damage==(rifle?62:0)&&trace.entityNum==(rifle?ENTITYNUM_WORLD:71));
    v.struck[0].victim.serial++;assert(!ActorBulletContactCurrent(&v));
   }
   continue;
  }
  const int pass=!mode||mode==25||mode==26||mode==47||mode==48;
  if(mode>=47&&mode<=58){
   assert(!v.strikes&&calls==(pass?2+rifle:mode>=55?2:1));
   if(mode>=55)assert(!ok&&!ActorBulletContactCurrent(&v)&&stage==2);
   if(pass){
    assert(v.allies==1&&v.damage==125&&g_entities[71].health==-10);
    bodyOwner=2;assert(!ActorBulletContactCurrent(&v));bodyOwner=1;
    g_entities[71].health--;assert(!ActorBulletContactCurrent(&v));g_entities[71].health++;
   }
  }
  assert(ok==pass&&g_entities[0].health==600);
  if(pass){
   assert(calls==2+rifle&&v.allies==1&&v.damage==125&&v.after.remaining==475);
   assert(ActorBulletContactCurrent(&v)&&trace.entityNum==(rifle?ENTITYNUM_WORLD:0));
   g_entities[0].flags++;assert(!ActorBulletContactCurrent(&v));g_entities[0].flags--;
   a->modelBusy=1;assert(!ActorBulletContactCurrent(&v));
  }
 }
 client.ps.origin[0]=20;client.ps.origin[1]=0;
 puts("PASS player capsule zero entry at 0.08 and 0.125, width, team, penetration and 68 invalid contacts");
 puts("PASS player capsule after departure, lateral and friendly passes, half damage, stale and repeated contacts");
 puts("PASS overlapping player and ally, one impact per capsule, retained penetration damage and stale owners");
 puts("PASS 4 world endpoints after muzzle overlap, 76 invalid contacts, no extra pass or damage");
 g_gametype.integer=GT_SINGLE_PLAYER;
 rayOwner=72;
 level.num_entities=167;
 droneTest=1;
 for(mode=47;mode<=48;mode++)for(rifle=0;rifle<=1;rifle++){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  gentity_t*b=solidBrush();
  b->classname="script_model";b->s.eType=ET_GENERAL;b->s.solid=0;
  b->r.bmodel=qfalse;b->s.eFlags=C1SM_FAKE_AI;b->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
  b->r.contents=C1SM_DRONE_CONTENTS;
  VectorSet(b->r.mins,-15,-15,0);VectorSet(b->r.maxs,15,15,72);
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);valid=fence=1;segments=calls=0;
  assert(ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed));
  assert(v.brush.drone&&stage==10&&calls==1&&!v.strikes&&!v.hull.serial&&!v.damage);
  assert(ActorBulletContactCurrent(&v)&&segments==1);
  b->takedamage=1;assert(!ActorBulletContactCurrent(&v));b->takedamage=0;
  b->s.eFlags=0;assert(!ActorBulletContactCurrent(&v));b->s.eFlags=C1SM_FAKE_AI;
  b->classname="script_origin";assert(!ActorBulletContactCurrent(&v));b->classname="script_model";
  b->r.maxs[2]=71;assert(!ActorBulletContactCurrent(&v));b->r.maxs[2]=72;
  ++barrier.generation;assert(!ActorBulletContactCurrent(&v));--barrier.generation;
 }
 droneTest=0;
 puts("PASS 4 script_model drone hits and 20 stale or invalid contacts");
 mode=0;
 for(paneTest=1;paneTest<=24;paneTest++)for(rifle=0;rifle<=1;rifle++){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  gentity_t*b=solidBrush();
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);valid=fence=1;segments=calls=0;
  int ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed);
  const int worldPane=paneTest==5||paneTest==13;
  assert(ok==(paneTest<=3||worldPane));
  assert(!v.strikes&&!v.allies&&!v.damage&&!v.hull.serial&&!v.brush.owner.epoch);
  if(!ok){
   assert(calls==(paneTest==11||paneTest==12?2:1)&&segments==calls-1);
   continue;
  }
  if(worldPane){
   assert(calls==1&&segments==1&&incident[0]==125&&trace.entityNum==ENTITYNUM_WORLD);
   assert(q.owner==72&&!q.start[0]&&trace.endpos[0]==10&&!v.windows.count);
   assert(ActorBulletContactCurrent(&v));
   rejectSegment=1;calls=segments=0;
   assert(!ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed));
   assert(calls==1&&segments==1&&stage==15);rejectSegment=0;
   continue;
  }
  assert(segments==2&&calls==2&&incident[0]==125&&incident[1]==125);
  assert(q.owner==166&&q.start[0]==10&&trace.entityNum==ENTITYNUM_WORLD);
  assert(v.windows.count==1&&ActorBulletContactCurrent(&v));
  b->r.currentOrigin[1]++;assert(!ActorBulletContactCurrent(&v));b->r.currentOrigin[1]--;
  barrier.generation++;assert(!ActorBulletContactCurrent(&v));barrier.generation--;
 }
 paneTest=0;
 puts("PASS static world glass stops, inline glass continuation and one trigger pass per segment");
 rayOwner=0;
 for(paneTest=1;paneTest<=12;paneTest++)for(rifle=0;rifle<=1;rifle++){
  int damage=96;trace_t trace={0};
  float start[3]={0},end[3]={100,0,0},segment[3]={0};
  solidBrush();calls=playerSegments=0;
  const int result=G_Cod1PlayerLocationShot(g_entities,start,end,rifle,&damage,segment,&trace);
   const int stopped=paneTest>=5&&paneTest<=7;
   assert(damage==96&&result==(paneTest<=3||stopped?1:-1));
   if(stopped){
    assert(calls==1&&playerSegments==1&&segment[0]==0&&trace.entityNum==(paneTest==5?ENTITYNUM_WORLD:166));
   }else if(result==1){
   assert(calls==2&&playerSegments==2&&segment[0]==10&&trace.entityNum==ENTITYNUM_WORLD);
   calls=playerSegments=0;rejectSegment=1;
   assert(G_Cod1PlayerLocationShot(g_entities,start,end,rifle,&damage,segment,&trace)==-1);
   assert(calls==1&&playerSegments==1);rejectSegment=0;
  }else assert(playerSegments==calls-1&&calls==(paneTest>=11?2:1));
 }
 rayOwner=72;paneTest=0;
 puts("PASS player rifle and automatic through glass, solid stops, trigger refusal and stale pane");
 /* Real script movers use inline BSP handles even when the number
  * exceeds the configstring table. Neither temporary CM hull is legal. */
 static const int inlineId[]={1,14,255,256,378,509,0,-1,510,511};
 for(unsigned id=0;id<sizeof(inlineId)/sizeof(*inlineId);id++)
 for(mode=41;mode<=(id<6?45:41);mode++)for(rifle=0;rifle<=1;rifle++){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  entityState_t e={0};
  gentity_t*b=solidBrush();b->s.modelindex=inlineId[id];
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);valid=fence=1;segments=calls=0;
  int ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed);
  assert(ok==(mode==41&&id<6)&&stage==(mode==44?2:10)&&calls==1);
  assert(!!R200BrushShape(b)==(id<6));
  assert(!v.strikes&&!v.allies&&!v.damage&&!v.hull.serial);
  if(!ok){assert(!v.brush.owner.epoch&&!segments);continue;}
  assert(segments==1&&incident[0]==125);
  C1ActorBulletContact rejected={0};
  calls=0;rejectSegment=1;
  assert(!ActorBulletTrace(&c,&rejected,&q,&trace,dir,1,rifle,125,&stage,&pathSeed)&&stage==15);
  /* Stage 15 is after contact capture but before shot publication. */
  assert(rejected.brush.owner.slot==166&&BulletBrushCurrent(&rejected.brush));
  assert(!rejected.hull.serial&&!rejected.strikes&&!rejected.damage&&g_entities[0].health==600);
  rejectSegment=0;
  assert(ActorBulletContactCurrent(&v)&&v.brush.owner.slot==166&&v.brush.model==inlineId[id]);
  b->s.modelindex=inlineId[id]&255;
  if(inlineId[id]>255)assert(!ActorBulletContactCurrent(&v));
  b->s.modelindex=inlineId[id];
  e.time2=0x100;e.otherEntityNum=72;BulletBrushEvent(&e,&v.brush);
  assert(e.time2==(0x100|CI_NOMARKS)&&e.otherEntityNum2==166&&e.otherEntityNum==72);
  for(int n=0;n<16;n++){
   switch(n){
    case 0:b->takedamage=qtrue;break;
    case 1:b->s.eFlags|=EF_NONSOLID_BMODEL;break;
    case 2:b->r.currentOrigin[1]++;break;
    case 3:b->r.currentAngles[0]++;break;
    case 4:b->r.linkcount++;break;
    case 5:b->r.contents=0;break;
    case 6:b->s.modelindex++;break;
    case 7:b->r.linked=qfalse;break;
    case 8:b->r.bmodel=qfalse;break;
    case 9:b->classname="script_vehicle";break;
    case 10:b->client=&client;break;
    case 11:b->r.maxs[2]=NAN;break;
    case 12:b->s.number++;break;
    case 13:b->s.solid=0;break;
    case 14:barrier.generation++;break;
    case 15:level.time++;break;
   }
   assert(!ActorBulletContactCurrent(&v));solidBrush()->s.modelindex=inlineId[id];
   if(n==14)barrier.generation--;
   if(n==15)level.time--;
   assert(ActorBulletContactCurrent(&v));
  }
 }
 level.num_entities=73;
 puts("PASS 12 inline brush contacts, 8 invalid handles, 48 invalid traces and 192 stale contacts");
 puts("PASS hand and mounted ray origins, 12 overlapping starts with forward Actor contacts and 48 blocked, stale or invalid traces");
 for(mode=100;mode<=123;mode++)for(rifle=0;rifle<=1;rifle++){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  gentity_t*t=g_entities+70,old=*t;
  memset(t,0,sizeof(*t));t->s.number=70;t->s.eType=ET_GENERAL;
  t->s.density=COD1_VEHICLE_NET_MARKER;t->health=400;t->r.contents=0x2080;
  t->inuse=t->r.linked=t->takedamage=qtrue;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);valid=fence=1;segments=calls=0;
  switch(mode){
  case 114:t->s.number++;break;
  case 115:t->inuse=qfalse;break;
  case 116:t->r.linked=qfalse;break;
  case 117:t->s.density=COD1_SCRIPT_MODEL_NET_MARKER;break;
  case 118:t->r.bmodel=qtrue;break;
  case 119:t->s.eType=ET_MOVER;break;
  case 120:t->r.contents=0;break;
  case 121:truck.deleteAttempted=1;break;
  case 122:t->takedamage=qfalse;break;
  case 123:gscVehicleBusy=1;break;
  }
  int ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed);
  assert(calls==1&&t->health==400&&ok==(mode==100));
  if(ok){
   assert(stage==10&&v.hull.serial==9&&segments==1&&incident[0]==125);
   assert(v.hull.damage==125&&v.hull.before==400&&v.hull.after==275);
   assert(!v.strikes&&!v.allies&&ActorBulletContactCurrent(&v));
   t->r.linkcount++;assert(!ActorBulletContactCurrent(&v));t->r.linkcount--;
   truck.deleteAttempted=1;assert(!ActorBulletContactCurrent(&v));
  }else assert(!segments&&!v.hull.serial&&stage==(mode>=121?10:2));
  gscVehicleBusy=truck.deleteAttempted=0;*t=old;
 }
 puts("PASS 2 forward vehicle hits with a losing overlap, 46 invalid or stale contacts");
 level.num_entities=167;
 /* The winning face of a solid inline mover can carry detail or
  * projectile clip contents. Neither changes the linked mover. */
 static const int faces[]={CONTENTS_SOLID,CONTENTS_SOLID|CONTENTS_DETAIL,
                           0x2080,0x2000,0x80,0x2080|CONTENTS_BODY,0x2080|CONTENTS_DETAIL};
 for(unsigned face=0;face<sizeof(faces)/sizeof(*faces);face++)
 for(mode=130;mode<=149;mode++)for(rifle=0;rifle<=1;rifle++){
  brushContents=faces[face];
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  gentity_t*b=solidBrush();
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);valid=fence=1;segments=calls=0;
  switch(mode){
  case 139:b->r.bmodel=qfalse;break;
  case 140:b->r.linked=qfalse;break;
  case 141:b->s.number++;break;
  case 142:b->r.contents|=0x2000;break;
  case 143:b->s.modelindex=0;break;
  case 144:b->classname="script_model";break;
  case 145:b->takedamage=qtrue;break;
  case 146:b->s.eFlags|=EF_NONSOLID_BMODEL;break;
  case 147:b->s.modelindex=510;break;
  case 148:c.mapEye=0;break;
  }
  int ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed);
  assert(ok==(mode==130&&face<3)&&calls==1&&!v.hull.serial&&!v.strikes&&!v.allies&&!v.damage);
  if(!ok){assert(!segments&&!v.brush.owner.epoch);continue;}
  assert(stage==10&&v.brush.owner.slot==166&&!v.brush.drone&&segments==1&&incident[0]==125);
  assert(trace.entityNum==166&&trace.startsolid&&ActorBulletContactCurrent(&v));
  assert(trace.contents==brushContents);
  {
   int damage=96;float segment[3]={0};
   rayOwner=0;calls=playerSegments=0;
   assert(G_Cod1PlayerLocationShot(g_entities,start,end,rifle,&damage,segment,&trace)==1);
   assert(calls==1&&playerSegments==1&&damage==96&&segment[0]==0&&trace.entityNum==166);
   assert(trace.startsolid&&trace.contents==brushContents);
   rayOwner=72;
  }
  b->r.currentOrigin[1]++;assert(!ActorBulletContactCurrent(&v));
 }
 level.num_entities=73;
 brushContents=0;
 puts("PASS solid, detail and projectile clip movers after muzzle overlap, actor and player, 274 invalid traces");
 /* A physical wreck remains after the controller and its definition
  * have left the vehicle bank. It cannot inherit a reused row's damage. */
 for(rifle=0;rifle<=1;rifle++)for(int use=0;use<=1;use++){
  gentity_t*t=g_entities+70,old=*t;
  GscVehicleBodyReceipt*b=gscVehicleBodies+70;
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  cod1VehicleBullet_t untouched={0};
  memset(t,0,sizeof(*t));t->s.number=70;t->s.eType=ET_GENERAL;
  t->s.density=COD1_VEHICLE_NET_MARKER;t->s.modelindex=113;t->classname="script_vehicle_corpse";
  t->inuse=t->r.linked=qtrue;t->r.contents=GscVehicleContents(use);t->r.linkcount=14;
  b->owner=truckRef;b->serial=21;b->topology=81;b->published=1;
  b->modelIndex=t->s.modelindex;b->contents=t->r.contents;
  b->origin[0]=t->r.currentOrigin[0]=1390;b->maxs[2]=t->r.maxs[2]=96;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  mode=21;valid=fence=detached=1;calls=segments=0;
  C1B14TraceRequest(&q,72,rifle,start,end);
  assert(ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed));
  assert(stage==10&&calls==1&&trace.entityNum==70&&v.hull.serial==21&&v.hull.topology==81);
  assert(v.hull.definition==-1&&v.hull.incident==125&&!v.hull.damage&&!v.hull.before&&!v.hull.after);
  assert(!v.strikes&&!v.damage&&!v.brush.owner.epoch&&ActorBulletContactCurrent(&v));
  assert(!GscVehicleHitRead(&truckRef,125,24,&untouched)&&!untouched.serial);
  assert(G_Cod1VehicleProjectileHit(&tank,&truckRef,125,0)==0&&!hullNotices);
#define STALE_WRECK(field) do{++(field);assert(!ActorBulletContactCurrent(&v));--(field);}while(0)
  STALE_WRECK(b->serial);STALE_WRECK(b->topology);STALE_WRECK(b->owner.generation);
  STALE_WRECK(b->freeing);STALE_WRECK(t->r.linkcount);STALE_WRECK(t->r.currentOrigin[0]);
  STALE_WRECK(t->r.maxs[2]);STALE_WRECK(t->health);STALE_WRECK(t->takedamage);
  STALE_WRECK(t->s.modelindex);STALE_WRECK(t->flags);STALE_WRECK(level.time);
#undef STALE_WRECK
  t->r.contents=0;assert(!ActorBulletContactCurrent(&v));t->r.contents=b->contents;
  b->published=0;assert(!G_Cod1VehicleBulletRead(&truckRef,1,&untouched)&&!untouched.serial);
  b->published=1;assert(ActorBulletContactCurrent(&v));
  detached=0;assert(!ActorBulletContactCurrent(&v));
  *t=old;memset(b,0,sizeof(*b));
 }
 puts("PASS terminal wreck contacts, masked hulls, stale allocations and inactive script owners");
 for(mode=21;mode<=22;mode++)for(rifle=0;rifle<=1;rifle++)
 for(int immune=0;immune<3;immune++)for(int hp=-999;hp<=603;hp+=71){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;
  trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  int amount=mode==21?125:62;
  gentity_t*t=g_entities+70;
  /* The first contact of the penetrating vehicle fixture is an ally. */
  cod1Sentients[0].defaults.team=1;
  t->health=hp;t->r.linked=t->takedamage=qtrue;
  t->flags=immune==2?FL_GODMODE:0;truck.record.definition=immune==1?0:1;
  calls=0;valid=fence=1;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);
  assert(ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage,&pathSeed));
  assert(ActorBulletContactCurrent(&v)&&g_entities[0].health==600&&t->health==hp);
  assert(v.damage==(mode==21?0:125));
  if(mode==22&&!rifle){assert(calls==2&&!v.hull.serial);continue;}
  assert(trace.entityNum==70&&v.hull.serial==9&&calls==(mode==21?1:3));
  assert(v.hull.damage==(immune?0:amount)&&v.hull.before==hp);
  assert(v.hull.after==(immune?hp:hp-amount< -999?-999:hp-amount));
  t->health++;assert(!ActorBulletContactCurrent(&v));t->health--;
  t->r.linkcount++;assert(!ActorBulletContactCurrent(&v));t->r.linkcount--;
  truck.topology.topologySerial++;assert(!ActorBulletContactCurrent(&v));truck.topology.topologySerial--;
  truck.deleteAttempted=1;assert(!ActorBulletContactCurrent(&v));truck.deleteAttempted=0;
  truck.serial++;assert(!ActorBulletContactCurrent(&v));truck.serial--;
  level.time++;assert(!ActorBulletContactCurrent(&v));level.time--;
  gscVehicleBusy=1;assert(!ActorBulletContactCurrent(&v));gscVehicleBusy=0;
  assert(ActorBulletContactCurrent(&v));
 }
 {
  gentity_t*t=g_entities+70;
  GscEntityRef launcher=tank;
  cod1VehicleBullet_t v;
  truck.record.definition=1;t->r.linked=t->takedamage=qtrue;
  for(int bits=0;bits<8;bits++)for(int god=0;god<=1;god++){
   gscVehicleBank.definitions[1].bulletDamage=bits&1;
   gscVehicleBank.definitions[1].grenadeDamage=(bits>>1)&1;
   gscVehicleBank.definitions[1].projectileDamage=(bits>>2)&1;
   t->flags=god?FL_GODMODE:0;t->health=400;
   for(int mod=0;mod<=25;mod++){
    int enabled=!god&&(mod==24||(mod>=1&&mod<=6&&(bits&(1<<((mod-1)/2)))));
    assert(GscVehicleHitRead(&truckRef,105,mod,&v)&&v.damage==(enabled?105:0));
   }
   for(int splash=0;splash<=1;splash++)for(int d=0;d<=2200;d+=100){
    int enabled=!god&&(bits&4);
    t->health=370;hullAmount=d?d:1;hullNotices=hullDeaths=0;
    assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,d,splash)==1);
    assert(t->health==(!enabled?370:hullAmount>1369?-999:370-hullAmount));
    assert(hullNotices==(!enabled?0:hullAmount>=370?2:1));
    assert(hullDeaths==(enabled&&hullAmount>=370));
   }
  }
  /* The mounted rifle is a physical launcher without a vehicle record.
   * Its direct projectile damage must not use the bullet or grenade mask. */
  assert(!GscVehicleFind(&launcher));
  t->flags=0;t->health=1000;hullAmount=300;hullDeaths=0;
  gscVehicleBank.definitions[1].bulletDamage=0;
  gscVehicleBank.definitions[1].grenadeDamage=0;
  gscVehicleBank.definitions[1].projectileDamage=1;
  assert(G_Cod1VehicleBulletRead(&truckRef,hullAmount,&v)&&!v.damage);
  assert(GscVehicleHitRead(&truckRef,hullAmount,3,&v)&&!v.damage);
  for(int shot=1;shot<=4;shot++){
   hullNotices=0;
   assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,hullAmount,0)==1);
   assert(t->health==1000-300*shot&&hullNotices==1+(shot==4)&&hullDeaths==(shot==4));
  }
  puts("PASS mounted rifle on projectile-only hull, four damage notifications and one death");
  gscVehicleBank.definitions[1].bulletDamage=1;
  gscVehicleBank.definitions[1].grenadeDamage=1;
  hullAmount=105;
  for(hullFault=1;hullFault<=5;hullFault++){
   t->health=97;hullNotices=0;
   assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,105,0)==-1);
   assert(t->health==(hullFault==1?97:-8)&&hullNotices==(hullFault==1?0:hullFault==5?2:1));
   tank=launcher;truck.topology.topologySerial=37;
  }
  hullFault=0;
  assert(!G_Cod1VehicleProjectileHit(&launcher,&launcher,105,0));
  assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,105,INT_MAX)==-1);
  puts("PASS 416 hull class filters, 736 projectile contacts, 5 stale or failed combat callbacks");
 }
 puts("PASS terminal vehicle, 125/62 damage, shot immunity, clamp and changed hull owners");
 placed();
 strikes();
 puts("PASS single dispatch and distinct diagnostics for all five segment refusal sites");
 puts("PASS 8 falling ally passes and 40 stale body, health, team or collision refusals");
 puts("PASS 2 player hits through an ally, 40 refused owners, poses, teams and trace replies");
 return 0;
}
"""


PLACED = r"""
#define G_Cod1EntitySameAllocation(r) (ActorRefEqual((r),&player.entity)|| \
 ((r)->slot==73&&(r)->generation==7&&(r)->epoch==5&&dropOK))
#define G_Cod1PlayerLifetimeOwnsSentient(r,s) (!(r)->slot&&(s)==player.serial)
typedef struct {int serial,lastFrame,loopRemaining,damage,rifle;}C1TSRecord;
typedef struct {struct {struct {int fireMs;} weapon;} placed;
 int used,team,poseTick;GscEntityRef owner,actor;
 struct {unsigned flags;}tracking;struct {float position[3];}flash;} C1TRecord;
typedef struct {int inuse;unsigned generation;}C1TSSceneRow;
typedef struct {
 uint64_t epoch;cod1ActorLease_t lease;int attackerTeam,sceneCount,hasVictim;C1BulletBrush brush;
 C1TSSceneRow scene[MAX_GENTITIES];GscTurretRequest request;
 C1TRecord gun;C1TSRecord state;c1tsRandom_t random;GscTurretReply*out;int factory,placedVacant;
}C1TSTicket;
static C1TSRecord cod1TurretShots[1];
static C1TRecord cod1Turrets[1];
static int rejected,dropOK,actions,notices,taken,phase,planned;
static GscTurretRayHit batch[13];
static C1TRecord*TurretFind(const GscEntityRef*e){assert(e->slot==69);return ActorRefEqual(e,&cod1Turrets->owner)?cod1Turrets:NULL;}
static int TurretMapGunSelected(void){return 1;}
static uint64_t cod1TurretShotBusyEpoch;
static int G_Cod1MapPlacedGunFiring(const GscEntityRef*ref){
 return factoryRay==2&&ref->slot==69&&ref->generation==11&&ref->epoch==5;
}
@VACANT@
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){return l->entity.slot==72&&l->serial==9;}
static int TurretShotTicketCurrent(C1TSTicket*t,int check){
 assert(check&&t->request.entity.slot==69&&t->factory==(factoryRay==1)&&t->placedVacant==(factoryRay==2));
 if(t->factory)return fence&&t->sceneCount==level.num_entities&&!t->lease.serial&&
  !memcmp(&t->random,&cod1TurretShotRandom,sizeof(t->random))&&!cod1TurretShots->serial;
 if(t->placedVacant)assert(!t->lease.serial&&TurretVacantShot(&t->gun,t->attackerTeam));
 else assert(t->lease.entity.slot==72);
 return fence&&t->sceneCount==level.num_entities&&!memcmp(&t->state,cod1TurretShots,sizeof(t->state))&&
        !memcmp(&t->random,&cod1TurretShotRandom,sizeof(t->random))&&
        !memcmp(&t->gun,cod1Turrets,sizeof(t->gun));
}
static void TurretShotSceneRow(unsigned i,C1TSSceneRow*r){
 assert(i==73||i==0);r->inuse=1;r->generation=i?7:player.entity.generation;
}
int G_Cod1MapDroppedWeapon(const GscEntityRef*q){return q->slot==73&&q->epoch==5&&q->generation==7;}
static int ActorPlayerDeathOwned(C1ActorBulletContact*v,const GscEntityRef*src,int now,
 int(*guard)(void*),void*ctx,void*ticket,void*shot){
 assert(guard(ctx)&&!ticket&&!shot&&src->slot==EMITTER&&now==level.time&&v->after.remaining<=0);
 v->dropped=(GscEntityRef){5,73,7};
 ++level.num_entities;
 if(rejected==4)++level.num_entities;
 return 1;
}
static int ActorBulletStrikeCommit(const C1ActorBulletStrike*h){
 if(mode>=110){
  assert(ActorBulletStrikeCurrent(h)&&actorStage==!!h->plan.take&&!actorCommit);
  ++actorCommit;g_entities[71].health=h->plan.after;return 1;
 }
 assert(ActorBulletStrikeCurrent(h)&&phase==2&&h->incident==125&&h->plan.take==100);
 g_entities[71].health=h->plan.after;
 ++actions;return 1;
}
int G_Cod1NativeTurretRay(const GscEntityRef*a,const GscTurretRayHit*h,unsigned n){
 assert(!planned&&a->slot==EMITTER&&n>=1&&n<=3&&!cod1TurretShots->serial&&!phase);
 memcpy(batch,h,n*sizeof(*h));planned=n;
 if(rejected==2)++truck.topology.topologySerial;
 return rejected!=1;
}
int G_Cod1NativeTurretHitBegin(const GscEntityRef*v,const GscEntityRef*a){
 assert(!phase&&a->slot==EMITTER&&taken<planned&&ActorRefEqual(v,&batch[taken].victim));
 phase=1;return 1;
}
int G_Cod1NativeTurretHitArm(void){assert(phase==1);phase=2;return 1;}
int G_Cod1NativeTurretHitActor(const GscEntityRef*v,const GscEntityRef*a,int n,int dead,const GscEntityRef*gun){
 const GscTurretRayHit*r=batch+taken;
 assert(phase==2&&ActorRefEqual(v,&r->victim)&&a->slot==EMITTER&&n==r->take&&dead==r->killed);
 assert(!!gun==!!r->release.epoch&&(!gun||ActorRefEqual(gun,&r->release)));
 assert(cod1TurretShots->serial==(factoryRay!=1)&&g_entities[69].s.loopSound==(factoryRay!=1));
 if(v->slot==71)assert(g_entities[71].health==15&&gun&&gun->slot==68&&n==100);
 if(!v->slot)assert(client.ps.stats[STAT_HEALTH]==g_entities[0].health);
 if(v->slot==70)assert(g_entities[70].health==140-n||(g_entities[70].health==20-n&&hullDeaths==1));
 notices=notices*10+(v->slot==71?1:!v->slot?2:3);++taken;phase=3;return 1;
}
int G_Cod1NativeTurretHitEnd(void){assert(phase==3);phase=0;return 1;}
@ADVANCE@
#include "gsc_host/g_cod1_turret_map_ray.inc"
static void mountedRay(int kind,int god,int lethal,int hull,int immune,int fault){
 C1TSTicket t={0};GscTurretReply reply={0};C1TSRecord next={0};
 c1tsPlan_t plan={0};trace_t tr={0};
 int stage=0,hp=lethal?20:520,armor=hull?20:140;
 int foe=kind==40,man=kind!=21&&kind!=41;
 int first=foe?100:0,second=man&&!god?(foe?62:125):0,third=immune||kind==41||kind==46?0:foe?31:man?62:125;
 int id=foe?1:0;
 if(second)id=id*10+2;
 if(third)id=id*10+3;
 rejected=fault;dropOK=fault!=3;
 mode=kind;rayOwner=69;valid=fence=rifle=1;
 planned=taken=hullDeaths=died=actions=notices=phase=calls=0;
 level.num_entities=73;level.time=7100;
 memset(&client,0,sizeof(client));memset(g_entities,0,sizeof(g_entities));
 player.entity=(GscEntityRef){5,0,9};client.ps.origin[0]=20;
 g_entities[0].health=client.ps.stats[STAT_HEALTH]=hp;
 g_entities[0].client=&client;g_entities[0].takedamage=qtrue;
 g_entities[0].flags=god?FL_GODMODE:0;
 g_entities[71].health=115;
 g_entities[70].health=armor;g_entities[70].r.linked=g_entities[70].takedamage=qtrue;
 truck.record.definition=immune?0:1;truck.topology.topologySerial=37;
 gscVehicleBank.definitions[1].bulletDamage=1;
 cod1Sentients[0].defaults.team=1;
 cod1Actors->alive=cod1Actors->nativeDataInitialized=cod1Actors->spatial.linked=1;
 cod1Actors->dobj.present=cod1Actors->nativeData.entity.takedamage=1;
 cod1Actors->dobj.summary.topologySerial=13;cod1Actors->dobj.summary.modelCount=3;
 cod1Actors->dobj.summary.boneCount=10;cod1Actors->modelBusy=0;
 t.epoch=5;t.attackerTeam=1;t.lease.entity=(GscEntityRef){5,72,17};t.lease.serial=9;
 if(factoryRay){memset(&t.lease,0,sizeof(t.lease));t.factory=factoryRay==1;t.placedVacant=factoryRay==2;}
 t.request.entity=(GscEntityRef){5,69,11};t.request.now_ms=level.time;t.sceneCount=73;
 t.gun.owner=t.request.entity;t.gun.used=t.gun.team=1;t.gun.poseTick=level.time;
 cod1TurretShotBusyEpoch=5;
 t.gun.placed.weapon.fireMs=100;t.state.damage=125;t.state.rifle=1;
 t.out=&reply;plan.forward[0]=1;plan.end[0]=100;plan.nativeFlags=99;plan.random.crt=100;
 cod1Turrets[0]=t.gun;cod1TurretShots[0]=t.state;cod1TurretShotRandom=t.random;
 if(t.placedVacant){
  GscEntityRef stale=t.request.entity;stale.generation++;
  assert(TurretUnmannedFiring(&t.request.entity,1)&&!TurretUnmannedFiring(&stale,1));
  assert(!TurretUnmannedFiring(&t.request.entity,2));
#define BAD_VACANCY(x) do{x;assert(!TurretUnmannedFiring(&t.request.entity,1));cod1Turrets[0]=t.gun;}while(0)
  BAD_VACANCY(cod1Turrets->used=0);BAD_VACANCY(cod1Turrets->poseTick--);
  BAD_VACANCY(cod1Turrets->actor.epoch=5);BAD_VACANCY(cod1Turrets->actor.slot=72);
  BAD_VACANCY(cod1Turrets->actor.generation=17);BAD_VACANCY(cod1Turrets->team=0);
  cod1TurretShotBusyEpoch=0;assert(!TurretUnmannedFiring(&t.request.entity,1));cod1TurretShotBusyEpoch=5;
#undef BAD_VACANCY
 }
 if(kind==41||kind==46){solidBrush()->s.modelindex=kind==41?378:509;level.num_entities=t.sceneCount=167;}
 int ok=TurretShotMapRay(&t,&plan,&next,&tr,&stage);
 if(fault){
  assert(!ok&&!next.serial&&!t.state.serial&&!taken&&!actions&&!died&&!hullDeaths);
  assert(g_entities[0].health==hp&&g_entities[71].health==115&&g_entities[70].health==armor);
  return;
 }
 if(kind==41||kind==46)assert(BulletBrushCurrent(&t.brush)&&!t.hasVictim&&tr.entityNum==166);
 else assert(!t.brush.owner.epoch&&tr.entityNum==70);
 assert(ok&&calls==(man?3:1)&&!t.hasVictim&&id==notices&&!phase&&planned==taken);
 assert(segments==calls&&incident[0]==125);
 if(man)assert(incident[1]==(foe?62:125)&&incident[2]==(foe?31:62));
 uint32_t seed=100;
 if(kind==41||kind==46)for(int j=0;j<calls;j++)C1TB_Draw(&seed);
 assert(next.serial==1&&next.lastFrame==7100&&next.loopRemaining==300&&t.random.crt==seed);
 assert(t.gun.tracking.flags==99&&g_entities[69].s.loopSound==(factoryRay!=1)&&reply.kind==GSC_TURRET_RESULT_VOID);
 assert(actions==foe&&g_entities[71].health==115-first&&g_entities[0].health==hp-second);
 assert(died==!!(second&&lethal)&&level.num_entities==((kind==41||kind==46)?167:73)+died&&t.sceneCount==level.num_entities);
 assert(g_entities[70].health==armor-third&&hullDeaths==!!(armor<=third));
}
static void placed(void){
 for(factoryRay=0;factoryRay<=2;factoryRay++){
 for(int i=0;i<3;i++)for(int g=0;g<2;g++)for(int l=0;l<2;l++)for(int h=0;h<2;h++)for(int x=0;x<2;x++)
  mountedRay(i==2?40:21+i,g,l,h,x,0);
 mountedRay(41,0,0,0,0,0);mountedRay(46,0,0,0,0,0);
 for(int k=1;k<=4;k++)mountedRay(40,0,1,1,0,k);
 }
 factoryRay=0;rayOwner=72;
 puts("PASS 48 mounted, 48 factory and 48 vacant placed rays including allies, god, drops, release and refusal before impact");
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (GAME / "gsc_host/g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    a = source.index("typedef struct {\n cod1ActorLease_t player;")
    b = source.index("static int ActorBulletTrace(")
    code = CHECK.replace("@RAY@", source[a:source.index("\n}", b) + 2])
    weapon = (ROOT / "src/game/g_weapon.c").read_text(encoding="utf-8")
    entry = weapon.index("static int Cod1PlayerLocationRay(")
    held = weapon.index("static int G_Cod1PlayerLocationShot(", entry)
    code = code.replace("@PLAYER_RAY@", weapon[entry:weapon.index("\n}", held)+2])
    host = (GAME / "gsc_host/g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    a = host.index("static int GscVehicleHitRead(")
    b = host.index("extern int MapSessionVehicleBullet(", a)
    def routine(signature):
        start = host.index(signature)
        return host[start:host.index("\n}", start) + 2]

    code = code.replace("@VEHICLE@", "\n".join([
        host[host.index("typedef struct {", host.index("/* The vehicle pool can be reused")):
             host.index("static int GscVehicleNotifyOwner(")],
        routine("static int GscVehicleBodyMatches("),
        routine("int G_Cod1VehicleBodyPublished("),
        routine("static int GscVehicleContents("),
        routine("static int GscVehicleRetainedHull("),
        host[a:b]]))
    melee = (ROOT / "src/game/gsc_host/g_cod1_actor_action.inc").read_text(encoding="utf-8")
    a = source.index("static int ActorPlayerImpactApply(")
    b = source.index("\n}", source.index("static void ActorBulletContactCommit(", a)) + 2
    pieces = [source[a:b]]
    for fn in ("ActorActionRay", "ActorMeleeBase", "ActorActionArea", "ActorMeleeBody", "ActorMeleeImpact", "ActorActionWorld"):
        c = melee.index("static int " + fn + "(")
        pieces.append(melee[c:melee.index("\n}", c) + 2])
    code = code.replace("@MELEE@", "\n".join(pieces))
    turret = (GAME / "gsc_host/g_cod1_turret_shot_host.inc").read_text(encoding="utf-8")
    a = turret.index("static void TurretShotAdvance(")
    b = turret.index("static int TurretShotInvokeCore(", a)
    code = code.replace("@TURRET@", PLACED.replace("@ADVANCE@", turret[a:b]))
    code = code.replace("@VACANT@", turret[turret.index("static int TurretVacantShot("):turret.index("static int TurretShotTicketCurrent(")])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
