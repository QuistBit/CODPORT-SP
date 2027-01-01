"""Run a class-3 change of path from linked GSC through Session and GAME.

BSP vehicle ownership and initial world publication are the boundary doubles.
The parser, catalog, host claim, switch, impulse and frame clock are real.
Ground, DObj and contacts are fixed world observations.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_vehicle_catalog_test as catalog
from run_campaign_player_link_test import ROOT, GAME, span, stage

HOST = r"""
#include "bg_cod1_vehicle_methods14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "cod1_spatial.h"
typedef struct {
 int present,committed,freeing,broken,deleteAttempted,firstThink,nextThink;
 float currentSpeed,bodyAngles[3],gunAngles[3];
 GscEntityRef children[2];int childLinked[2];
 uint64_t program;
 GscEntityRef owner,target,driver;
 int driverFollow;
 uint64_t serial;
 int spawnFlags,modelIndex;
 struct {uint64_t topologySerial;}topology;
 C1V14Record record;
 unsigned mode;
 cod1VehiclePathLease_t pathLease;
} GscVehicleRow;
static C1V14PathNode gscVehicleGraph[GSC_VEHICLE_NODE_CAPACITY];
static GscVehicleRow row;
static struct {unsigned count;C1V14Definition definitions[32];}gscVehicleBank;
enum {MAX_GENTITIES=128,ENTITYNUM_NONE=127};
typedef struct {struct {float origin2[3],cod1TurretAngles[3];}s;
 struct {int ownerNum,contents;float currentOrigin[3];}r;int spawnflags,health,client;
}gentity_t;
static gentity_t g_entities[128];
static void trap_LinkEntity(gentity_t*e){abort();}
static int GscVehiclePrepared(GscVehicleRow*r){return r==&row&&r->committed;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int gscVehicleBusy,gscVehicleCancelled;
static uint64_t gscVehicleBankEpoch=44;
static GscEntityRef driver;
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){
 return GscVehicleRef(q,&recorder)||(q->epoch&&GscVehicleRef(q,&driver));
}
@ACCESS@
static int vehicle_valid(void*u,const GscEntityRef*e){
 if(!G_Cod1EntitySameAllocation(e))return 0;
 if(gscVehicleBusy&&e->slot==driver.slot){
  if(scenario==59)row.record.fireTime--;
  if(scenario==62)row.mode=1;
 }
 if((scenario==35||scenario==60)&&e->slot==driver.slot&&gscVehicleBusy){
  driver.generation++;row.driver=driver;
 }
 return 1;
}
static int vehicle_lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 if(!strcmp(a,"driver")){*e=driver;*f=1;return 1;}
 return lookup(u,a,b,e,f,m,n);
}
static int map_current(uint64_t value){
 if(gscVehicleBusy&&scenario==34&&row.driver.epoch){
  g_entities[driver.slot].r.ownerNum=ENTITYNUM_NONE;
  g_entities[recorder.slot].r.ownerNum=ENTITYNUM_NONE;
  memset(&row.driver,0,sizeof(row.driver));
 }
 return value==44;
}
static int GscVehicleCommitted(const GscVehicleRow*r,const GscEntityRef*ref,uint64_t serial){
 return r==&row&&GscVehicleRef(ref,&row.owner)&&r->committed&&r->serial==serial;
}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*q){return G_Cod1EntitySameAllocation(q)?&row:NULL;}
static int GscVehiclePreparedAtHealth(const GscVehicleRow*r,int h){
 const gentity_t*e=g_entities+r->owner.slot;
 return r==&row&&h==e->health&&!memcmp(e->s.cod1TurretAngles,r->gunAngles,12)&&
        (!r->target.epoch||G_Cod1EntitySameAllocation(&r->target))&&!r->broken&&r->spawnFlags==e->spawnflags&&
        e->r.contents==GscVehicleContents(r->spawnFlags)&&GscVehicleDriverCurrent(r,e);
}
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(&row,sizeof(row),p,n);}
static int GscVehicleReloadDriver(const GscVehicleRow*r,int h,GscEntityRef*out,uint64_t*life){
 assert(h>0);return 0;
}
static int GscVehicleSeatProof(const GscVehicleRow*r,uint64_t*a,uint64_t*b){
 if(r!=&row||!a||!b)return 0;
 *a=*b=r->driver.epoch?r->driver.generation:0;
 return 1;
}
static int GscVehicleHealth(const GscVehicleRow*r){return g_entities[r->owner.slot].health;}
static int GscVehicleSameRow(const GscVehicleRow*r,const GscVehicleRow*s){return !memcmp(r,s,sizeof(*s));}
static void GscTestError(char*e,size_t n,const char*m){if(n)snprintf(e,n,"%s",m);}
@LEASE@
static int GscVehicleWheelTags(GscVehicleMethodLease*l){return GscVehicleMethodCurrent(l);}
static int GscVehicleGround(GscVehicleMethodLease*l,C1V14Record*v,int first){return GscVehicleMethodCurrent(l);}
static int GscVehicleMethodPublish(GscVehicleMethodLease*l,const C1V14Record*v){
 if(!GscVehicleMethodCurrent(l))return 0;
 l->row->record=*v;l->expected=*l->row;return 1;
}
@COMMAND@
@READ@
static int touchClock;
static int GscVehicleFirstPose(GscVehicleMethodLease*l,C1V14Record*next){return GscVehicleMethodCurrent(l);}
static int GscVehicleTouches(GscVehicleMethodLease*l){
 assert(l->row->record.jolt.phase==touchClock);return GscVehicleMethodCurrent(l);
}
static int fence(void*p){return 1;}
static int notify(void*p,const GscEntityRef*r,const char*e){return GscVehicleRef(r,&recorder);}
static int tags,probes,acquired,visible,awakened;
static GscSession*listeners;
static uint64_t session_id;
static int GscVehicleTagPoint(GscVehicleMethodLease*l,unsigned tag,float point[3]){
 assert(tag==C1VT14_BARREL);
 point[0]=10;point[1]=20;point[2]=30;
 if(scenario==43)g_entities[driver.slot].r.currentOrigin[1]++;
 tags++;return GscVehicleMethodCurrent(l);
}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int previous,int*hit){
 cod1SpatialTraceQuery_t expected={COD1_SPATIAL_VERSION,sizeof(*q),{10,20,30},{10,120,30},
                                    {0},{0},{71,0},1};
 assert(!memcmp(&expected,q,sizeof(*q))&&previous==(!probes?0:scenario==48?-1:17));
 assert(acquired==probes+1&&!visible);
 if(scenario==44)driver.generation++;
 if(scenario==45)q->start[0]++;
 if(scenario==46)g_entities[recorder.slot].s.cod1TurretAngles[1]++;
 *hit=probes++?0:17;
 if(scenario==47)*hit=-2;
 if(scenario==48&&probes==1)*hit=-1;
 return scenario==49?COD1_SPATIAL_UNAVAILABLE:COD1_SPATIAL_OK;
}
static int listen(void*p,const GscEntityRef*r,const char*e){
 int count=-1,ok;char error[512]={0};
 assert(GscVehicleRef(r,&recorder)&&!row.gunAngles[0]&&row.gunAngles[1]==90);
 if(!strcmp(e,"turret_on_target"))acquired++;
 else{assert(!strcmp(e,"turret_on_vistarget")&&probes==2&&acquired==2);visible++;}
 if(scenario==50)g_entities[driver.slot].r.currentOrigin[0]++;
 if(scenario==51)return 0;
 ok=gsc_session_notify_entity(listeners,session_id,r,e,&count,error,sizeof(error));
 if(!ok){fprintf(stderr,"notify: %s\n",error);return 0;}
 awakened+=count;
 return 1;
}
static int GscVehicleEject(GscVehicleRow*r,int dead,int(*current)(void*),void*c){abort();return 0;}
static int GscVehicleDriveFrame(GscVehicleMethodLease*l,C1V14Record*v,C1VC14Result*z){abort();return 0;}
@FRAME@
static int intercept(void*u,const GscVehicleMethodRequest*q,char*err,size_t n,int(*current)(void*),void*c){
 int ok;
 assert(q->program==row.program&&current(c));
 if(q->kind==GSC_VEHICLE_COMPASS_ADD||q->kind==GSC_VEHICLE_COMPASS_REMOVE){
  GscVehicleRow expected=row;
  expected.record.onCompass=q->kind==GSC_VEHICLE_COMPASS_ADD;
  if(scenario==61)assert(expected.record.onCompass==(calls<2));
  calls++;ok=GscVehicleMethod(NULL,q,err,n,current,c);
  assert(ok&&!memcmp(&expected,&row,sizeof(row))&&!gsc_session_vehicle_claim(q,current,c));
  return ok;
 }
 if(q->kind==GSC_VEHICLE_USABLE||q->kind==GSC_VEHICLE_UNUSABLE){
  GscVehicleMethodRequest copy=*q;GscVehicleRow before=row;
  assert(!gsc_session_vehicle_claim(&copy,current,c));calls++;
  ok=GscVehicleMethod(NULL,q,err,n,current,c);
  if(!ok)assert(!memcmp(&row,&before,sizeof(row)));
  else{
   assert((row.spawnFlags&1)==(q->kind==GSC_VEHICLE_USABLE));
   assert(GscVehiclePreparedAtHealth(&row,10)&&!gsc_session_vehicle_claim(q,current,c));
  }
  return ok;
 }
 if(q->kind==GSC_VEHICLE_SWITCH_NODE||q->kind==GSC_VEHICLE_JOLT_BODY){
  if(q->kind==GSC_VEHICLE_JOLT_BODY){
   if(scenario==23)gscVehicleBank.count=0;
   if(scenario==24)row.deleteAttempted=1;
   if(scenario==25)row.program++;
  }
  GscVehicleMethodRequest copy=*q;GscVehicleRow before=row;
  assert(!gsc_session_vehicle_claim(&copy,current,c));calls++;
  if(scenario==5)row.mode=2;
  if(scenario==6)row.pathLease.epoch++;
  if(scenario==7){catalog(4);level.time=700;}
  if(scenario==8)row.program++;
  if(scenario==9)row.deleteAttempted=1;
  ok=GscVehicleMethod(NULL,q,err,n,current,c);
  if(!ok)assert(!memcmp(&row.record,&before.record,sizeof(before.record)));
  else assert(!gsc_session_vehicle_claim(q,current,c));
  return ok;
 }
 return GscVehicleMethod(NULL,q,err,n,current,c);
}
"""

CHECK = r"""
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/nodes.gsc"))text=
  "main(){v=getent(\"log\",\"targetname\");n=getAllVehicleNodes();v attachPath(n[0]);v startPath();"
  "maps\\change::fork(v,n);}";
 if(scenario>=28&&!strcmp(path,"maps/nodes.gsc"))text=
  "main(){v=getent(\"log\",\"targetname\");maps\\change::fork(v,0);}";
 if(!strcmp(path,"maps/change.gsc")){
  text="fork(v,n){v setSwitchNode(n[0],n[3],99);v setWaitNode(n[3]);}";
  if(scenario==1)text="fork(v,n){v setswitchnode(v,n[3]);}";
  if(scenario==2)text="fork(v,n){v setswitchnode(n[0],v);}";
  if(scenario==3)text="fork(v,n){v setswitchnode(n[0]);}";
  if(scenario==4)text="fork(v,n){v setswitchnode(n[2],n[3]);}";
  if(scenario==10)text="fork(v,n){v setswitchnode(n[0],n[1]);v setswitchnode(n[0],n[3]);v setWaitNode(n[3]);}";
  if(scenario==11)text="fork(v,n){v setswitchnode(n[0],n[3]);v attachpath(n[1]);}";
  if(scenario==12)text="fork(v,n){v setswitchnode(n[0],n[0]);}";
  if(scenario>=13)text="fork(v,n){v joltBody((-10,15,-7),2);}";
  if(scenario==14)text="fork(v,n){v setswitchnode(n[0],n[3]);v joltBody((-10,15,-7),1,0.67,11,100);}";
  if(scenario==15)text="fork(v,n){v joltBody((0,0,0),1,0.2,6);v joltBody((-10,15,-7),0.5);}";
  if(scenario==16)text="fork(v,n){v joltBody((0,0,0),1,0.9);}";
  if(scenario==17)text="fork(v,n){v joltBody((0,0,0),1,1.1,10);}";
  if(scenario==18)text="fork(v,n){v joltBody((0,0,0),1,-1,10);}";
  if(scenario==19)text="fork(v,n){v joltBody((0,0,0),1,1,-1);}";
  if(scenario==20)text="fork(v,n){v joltBody(0,1);}";
  if(scenario==21)text="fork(v,n){v joltBody((1,2,3));}";
  if(scenario==22)text="fork(v,n){v joltBody((1,2,3),v);}";
  if(scenario==26)text="fork(v,n){v joltBody((1,15,57),1);}";
  if(scenario==27)text="fork(v,n){v joltBody((1,0,-7),1,0,0);v clearTurretTarget();}";
  if(scenario>=28)text="fork(v,n){who=v getVehicleOwner();"
   "if(isdefined(who)&&who==getent(\"driver\",\"targetname\"))v makeVehicleUsable();}";
  if(scenario==28)text="fork(v,n){if(!isdefined(v getVehicleOwner(0)))v makeVehicleUsable();"
   "v makeVehicleUsable(1);v makeVehicleUnusable();v makeVehicleUnusable(0);}";
  if(scenario==29)text="fork(v,n){if(!isdefined(v getVehicleOwner()))v makeVehicleUsable();}";
  if(scenario==31)text="fork(v,n){v makeVehicleUnusable();}";
  if(scenario==38)text="fork(v,n){if(v getSpeedMPH()>0)v makeVehicleUnusable();}";
  if(scenario==40)text="fork(v,n){v setTurretTargetVec((10,120,30));"
   "v waittill(\"turret_on_target\");v clearTurretTarget();v makeVehicleUnusable();}";
  if(scenario>=41)text="fork(v,n){t=getent(\"driver\",\"targetname\");"
   "v setTurretTargetEnt(t,(2,3,4));v waittill(\"turret_on_target\");"
   "v waittill(\"turret_on_vistarget\");v clearTurretTarget();v makeVehicleUnusable();}";
  if(scenario>=52)text="fork(v,n){if(v IsTurretReady(2))v addVehicleToCompass();else v removeVehicleFromCompass();}";
  if(scenario==61)text="fork(v,n){v addVehicleToCompass();v addVehicleToCompass(1);"
   "v removeVehicleFromCompass(1);v removeVehicleFromCompass();}";
  if(scenario==63)text="fork(v,n){v isTurretReady();v addVehicleToCompass();}";
  if(scenario==39)text="fork(v,n){if(isdefined(v getWheelSurface(\"front_left\")))v makeVehicleUsable();}";
 }
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void verify(int stack,int bad){
 char error[512]={0};
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,vehicle_lookup,origin,vehicle_valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,output,output};
 GscPlayerNativeHost p={NULL,player};
 GscVehicleNodeHost h=*G_Cod1VehicleNodeHost();
 GscVehicleMethodHost methods={NULL,intercept,GscVehicleReadState};
 GscMapExecutionCertificate map={44,map_current};
 GscSession*s;uint64_t id;
 float zero[3]={0};int sound[2]={2047,2047},ok;
 C1V14PathNode graph[4];
 scenario=bad;calls=seen=0;catalog(4);
 memcpy(graph,vehiclePath,sizeof(graph));memset(&row,0,sizeof(row));
 row.owner=recorder;row.committed=row.present=row.firstThink=1;row.nextThink=level.time;
 row.currentSpeed=100;gscVehicleBank.count=1;
 memset(g_entities,0,sizeof(g_entities));
 row.serial=10;row.modelIndex=3;row.topology.topologySerial=23;
 driver=(GscEntityRef){44,0,17};
 gentity_t*e=g_entities+recorder.slot;
 e->r.ownerNum=ENTITYNUM_NONE;e->health=10;
 e->spawnflags=row.spawnFlags=(bad==29||bad==39?0x24:0x25);
 e->r.contents=GscVehicleContents(e->spawnflags);
 if((bad>=30&&bad<=37)||(bad>=52&&bad!=57&&bad!=61)){
  row.driver=driver;e->r.ownerNum=0;
  g_entities[0].client=1;g_entities[0].r.ownerNum=(int)recorder.slot;
  if(bad==32)driver.generation++;
  if(bad>=52)row.mode=bad==55?0:bad==56?1:2;
  if(bad==33||bad==58)g_entities[0].r.ownerNum=ENTITYNUM_NONE;
  if(bad==36)e->r.contents=0x2080;
  if(bad==37)e->r.ownerNum=ENTITYNUM_NONE;
 }
 C1V14Definition *d=gscVehicleBank.definitions;
 memset(d,0,sizeof(*d));
 d->type=bad>=40?4:bad==13?2:bad==14?3:0;
 if(bad>=40){
  d->turretVertSpanUp=d->turretVertSpanDown=70;
  d->turretHorizSpanLeft=d->turretHorizSpanRight=180;
  d->turretRotRate=900;
  g_entities[0].r.currentOrigin[0]=8;g_entities[0].r.currentOrigin[1]=117;
  g_entities[0].r.currentOrigin[2]=26;
  touchClock=tags=probes=acquired=visible=awakened=0;
 }
 gscVehicleBank.definitions[0].engineSoundSpeed=200;
 gscVehicleBank.definitions[0].maxBodyPitch=12;
 gscVehicleBank.definitions[0].maxBodyRoll=8;
 assert(C1V14_RecordInit(71,0,zero,zero,sound,&row.record));
 if(bad>=52){
  if(bad==57)row.mode=2;
  row.record.fireTime=bad==53?1:bad==54?-1:0;
  row.record.onCompass=bad==53;
 }
 controls.setorigin=origin;access.getorigin=entity_origin;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s stack=%d scenario=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_game_vehicle_nodes(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_vehicle_methods(s,&methods,error,sizeof(error)));
 if(bad>=28)MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/nodes.gsc",1,&id,error,sizeof(error)));
 row.program=gsc_session_prepared_program_identity(s,id);MUST(row.program);
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 MUST(!memcmp(graph,vehiclePath,sizeof(graph))&&!gscVehicleBusy);
 if(bad>=28){
  if(bad>=52){
   if(bad==52||bad==53||bad==54||bad==63)MUST(ok&&calls==1&&row.record.onCompass==(bad!=53));
   else if(bad==61)MUST(ok&&calls==4&&!row.record.onCompass);
   else MUST(!ok&&error[0]&&!calls&&!row.record.onCompass);
   if(bad==59)MUST(row.record.fireTime==-1);
   if(bad==60)MUST(driver.generation==18);
   if(bad==62)MUST(row.mode==1);
  }else if(bad>=40){
   listeners=s;session_id=id;
   MUST(ok&&row.record.targetActive&&row.record.targetEntity==(bad==40?2047:0));
   if(bad!=42)row.record.tags[C1VT14_BARREL]=1;
   for(int t=0;t<=5;t++){
    int result=GscVehicleFrameOne(&row,level.time,fence,NULL,listen,NULL);
    if((bad==43&&t==1)||((bad>=44&&bad<=51&&bad!=48)&&t==3)){
     MUST(!result&&row.broken&&!gscVehicleBusy&&!row.record.turretSight&&!visible);
     if(bad==43||bad>=50)MUST(!probes);
     break;
    }
    MUST(result&&!row.broken&&!gscVehicleBusy);
    if(!t||bad==42)MUST(!tags&&!acquired&&!probes&&!row.gunAngles[1]);
    else if(t<=2)MUST(tags==t&&row.gunAngles[1]==45*t&&!acquired&&!probes&&row.record.turretTurning==2);
    else if(t==3){
     MUST(tags==3&&acquired==1&&awakened==1&&!visible&&row.record.turretTurning==1);
     MUST(probes==(bad!=40)&&row.record.turretSight==(bad==40?0:bad==48?-1:17));
    }else if(bad==40)MUST(tags==3&&acquired==1&&!probes&&!visible&&!row.record.turretTurning);
    else MUST(tags==4&&acquired==2&&probes==2&&visible==1&&awakened==2&&!row.record.turretTurning);
    MUST(gsc_session_advance(s,id,level.time,error,sizeof(error)));
    if(bad==42||t<(bad==40?3:4))MUST(row.record.targetActive&&e->spawnflags==0x25);
    else MUST(!row.record.targetActive&&!row.target.epoch&&row.record.targetEntity==2047&&
              e->spawnflags==0x24&&calls==1);
    level.time+=50;
   }
   listeners=NULL;
  }else if(bad==28||bad==38)MUST(ok&&calls==(bad==28?4:1)&&e->spawnflags==0x24&&e->r.contents==0x2080);
  else if(bad==29||bad==30||bad==39)MUST(ok&&calls==1&&e->spawnflags==0x25&&e->r.contents==0x202080);
  else MUST(!ok&&error[0]&&calls==(bad==31)&&e->spawnflags==0x25&&e->r.contents==(bad==36?0x2080:0x202080));
  if(bad==34)MUST(!row.driver.epoch);
  if(bad==35)MUST(driver.generation==18);
 }else if(!bad||bad==10){
  C1V14Definition def={0};C1V14Record next;C1VC14Result events;
  def.engineSoundSpeed=200;
  MUST(ok&&calls==(bad?2:1)&&row.record.waitNode==3&&row.mode==1);
  MUST(row.record.pathNodes[0].next==3&&row.record.pathNodes[1].next==-1);
  MUST(row.record.pathNodes[0].distance==3&&row.record.pathNodes[0].direction[0]==1);
  MUST(C1VF14_Frame(gscVehicleGraph,4,&def,&row.record,row.mode,0,0,&next,&events));
  MUST(next.origin[0]>row.record.origin[0]);
 }else if(bad==11)MUST(ok&&calls==1&&!row.record.pathNodes[0].targetname&&row.record.nodeIndex==1);
 else if(bad==12)MUST(ok&&calls==1&&row.record.pathNodes[0].next==0&&!row.record.pathNodes[0].distance);
 else if(bad<=12)MUST(!ok&&error[0]&&calls==(bad<=3?0:1)&&!row.record.pathNodes[0].targetname);
 else if(bad>=16&&bad<=25){
  MUST(!ok&&error[0]&&calls==(bad<23?0:1)&&!row.record.jolt.gain);
 }else{
  C1V14Jolt j=row.record.jolt;
  MUST(ok&&calls==(bad==14||bad==15?2:1)&&row.mode==1&&j.phase==0&&j.gain==1);
  MUST(j.speed==(bad==14?67:0)&&j.decel==(bad==14?(float)(11.*17.6f):0));
  MUST(j.pitch==(bad==26||bad==27?0:bad==15?6:12)&&j.roll==(bad==27?-8:0));
  for(int tick=0;tick<23;tick++){
   C1V14Record copy=row.record,expected;
   C1VC14Result ev;
   copy.jolt=(C1V14Jolt){0};
   MUST(C1VF14_Frame(gscVehicleGraph,4,gscVehicleBank.definitions,&copy,row.mode,tick==0,row.currentSpeed,&expected,&ev));
   touchClock=tick==0?0:tick>20?720:(tick-1)*36;
   MUST(GscVehicleFrameOne(&row,level.time,fence,NULL,notify,NULL));
   MUST(row.record.jolt.phase==(tick>20?720:36*tick)&&row.currentSpeed==ev.speed);
   MUST(!memcmp(&expected,&row.record,offsetof(C1V14Record,jolt)));
   MUST(!memcmp(row.bodyAngles,g_entities[recorder.slot].s.origin2,12));
   MUST(!row.bodyAngles[1]);
   if(tick==2){
    MUST((row.bodyAngles[0]>0)==(j.pitch>0));
    MUST((row.bodyAngles[2]<0)==(j.roll<0));
   }
   level.time+=50;
  }
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 for(int s=0;s<2;s++){
  for(int bad=0;bad<=63;bad++)verify(s,bad);
  printf("PASS mode=%d linked switch, jolt, 23 ticks, usability, typed driver, player cooldown, compass, speed, wheel, point/entity aim, waittill, sight, stale identities\n",s);
 }
 return 0;
}
"""


def source():
    # The catalog has no outgoing edges until the first switch. Give the
    # initially disconnected node an explicit horizontal frame for impacts.
    common = catalog.driver().replace('field("origin",position);',
                                      'field("origin",position);field("angles","0 0 0");')
    methods = (GAME / "gsc_host/g_cod1_vehicle_methods.inc").read_text(encoding="utf-8")
    frames = (GAME / "gsc_host/g_cod1_vehicle_frame.inc").read_text(encoding="utf-8")
    host = (GAME / "gsc_host/g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    access = span(host, "static int GscVehicleContents(", "static int GscVehiclePreparedHull(")
    reads = span(methods, "/* An observation is not", "static const GscVehicleMethodHost gscVehicleMethods=")
    tick = span(frames, "static int GscVehicleJoltFrame(", "static int GscVehicleFrames(")
    tick = tick.replace('../bg_cod1_vehicle_aim14.h', 'bg_cod1_vehicle_aim14.h')
    tick = tick.replace('#include "g_cod1_vehicle_driver_weapon.inc"', r"""
typedef struct {GscVehicleMethodLease *frame;struct {float angles[3];} sample;} GscVehicleDriveLease;
static int GscVehicleDriveCurrent(GscVehicleDriveLease*d){
 return !d->frame->expected.driver.epoch&&GscVehicleMethodCurrent(d->frame);
}
static int GscVehicleDriverWeapon(GscVehicleDriveLease*d,GscVehicleNotify notify,void*c){abort();return 0;}
""")
    lease = span(methods, "typedef struct {", '#include "../bg_cod1_vehicle_ground14.h"')
    commands = span(methods, "static int GscVehicleSwitch(", "/* An observation is not")
    return "\n".join([common[:common.index("static int fences,expire")],
                      span(common, "static int calls,seen,scenario;", "static int script("),
                      HOST.replace("@LEASE@", lease).replace("@COMMAND@", commands).replace("@FRAME@", tick)
                          .replace("@ACCESS@", access).replace("@READ@", reads), CHECK])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        for name in ("g_cod1_vehicle_nodes.inc", "g_cod1_vehicle_nodes.h", "bg_cod1_vehicle_graph14.h",
                     "bg_cod1_vehicle14.h", "cod1_gsc/gsc_vehicle_field_types.inc",
                     "bg_cod1_vehicle_controller14.h", "bg_cod1_vehicle_frame14.h", "bg_cod1_vehicle_aim14.h",
                     "bg_cod1_vehicle_path14.h", "bg_cod1_vehicle_methods14.h"):
            src = GAME / name if (GAME / name).is_file() else ROOT / "src/game" / name
            (path / "src/game" / name).write_bytes(src.read_bytes())
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
