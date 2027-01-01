"""Run useBy, getVehicleOwner, isTurretReady and a real linked player tail."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import GAME, ROOT, TEST as player_test, span, source as player_source, stage
from run_campaign_model_flags_test import CHECK as model_check

HOST = r"""
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_vehicle_methods14.h"
@PATH@
@ROW@
static GscVehicleRow gscVehicles[32];
static struct {C1V14Definition definitions[32];unsigned count;} gscVehicleBank;
static uint64_t gscVehicleBankEpoch=51;
static int gscVehicleBusy,gscVehicleCancelled,events,failAt,mutation,readsAt,activities;
static int GscVehiclePrivate(const void *p,size_t n){return 0;}
static int GscVehicleWeaponReady(const GscVehicleRow*r){return r->weaponItem==1;}
static int G_Cod1PlayerLifetimeRead(const GscEntityRef*q,cod1PlayerLifetime_t*out){
 C1PlayerLife*r=Cod1PlayerLifeCompleted(q);
 if(!r)return 0;*out=r->receipt;return 1;
}
static void G_Cod1PlayerLifetimeActivity(gentity_t*e){assert(e==g_entities);activities++;cod1PlayerLife->activity++;}
static void GscTestError(char*error,size_t n,const char*message){if(n)snprintf(error,n,"%s",message);}
@PREDICATES@
#define G_Cod1VehiclePathCurrent(a,b) 0
@LEASE@
@TAGS@
@SNAPSHOT@
@OBSERVE@
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*tr){abort();return 0;}
#include "gsc_host/g_cod1_vehicle_driver.inc"
#include "gsc_host/g_cod1_vehicle_seat.inc"
int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
 GscVehicleRow *r=gscVehicles;
 int index;
 assert(q->version==COD1_SCRIPT_TAG_API&&q->bytes==sizeof(*q));
 assert(q->model.gameTime==level.time&&q->model.key.slot==CAR&&q->model.key.generation==12&&
    q->model.key.lease==37&&q->model.topology==6&&q->model.expected==4);
 index=!strcmp(q->name,"tag_player")?8:!strcmp(q->name,"tag_barrel")?15:
       !strcmp(q->name,"tag_detach")?12:!strcmp(q->name,"tag_flash")?17:-1;
 assert(index>=0&&(q->expectedIndex==index||q->expectedIndex==-1));
 out->index=index;out->hasMatrix=q->expectedIndex>=0;
 out->version=COD1_SCRIPT_TAG_API;out->bytes=sizeof(*out);out->frame=20;
 out->revision=4;out->topology=6;
 if(out->hasMatrix){
  float offset[3]={index==12?-20:index==15?16:index==8?tagX:140,0,index==12?30:10};
  float angles[3]={0,index==15?45:0,index==15?10:0},matrix[12];
  assert(C1EL_Frame(offset,angles,matrix));memcpy(out->matrix,matrix,sizeof(matrix));
 }
 if(++readsAt==failAt)switch(mutation){
 case 1:return -1;
 case 2:((cod1ScriptTagRequest_t*)q)->model.key.slot++;break;
 case 3:out->revision++;break;
 case 4:out->topology++;break;
 case 5:out->index++;break;
 case 6:out->frame=0;break;
 case 7:g_entities[0].r.currentOrigin[1]++;break;
 case 8:g_clients[0].ps.origin[1]++;break;
 case 9:g_clients[0].pers.cmd.angles[2]++;break;
 case 10:level.time++;break;
 case 11:level.framenum++;break;
 case 12:r->treeRevision++;break;
 case 13:r->serial++;break;
 case 14:cod1PlayerLife[0].receipt.completion++;break;
 case 15:g_entities[CAR].r.ownerNum=failAt==4?ENTITYNUM_NONE:0;break;
 case 16:r->driverLife++;break;
 }
 return COD1_DOBJ_OK;
}
"""
SETUP = r"""
static void vehicle(int id,GscEntityRef q,uint64_t program){
 int sound[2]={2047,2047};
 GscVehicleRow*r=gscVehicles+id;
 gentity_t*e=g_entities+q.slot;
 e->classname="script_vehicle";e->model="xmodel/range";e->targetname=id?"B":"A";
 e->s.density=COD1_VEHICLE_NET_MARKER;e->s.modelindex=5;
 e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;e->r.contents=0x2080;
 e->s.effect2Time=q.generation;e->s.effect3Time=q.epoch;
 e->r.ownerNum=ENTITYNUM_NONE;e->r.linked=qtrue;e->clipmask=0x810211;e->takedamage=qtrue;
 e->r.currentOrigin[0]=100;e->r.currentOrigin[2]=30;e->r.currentAngles[1]=90;
 e->health=400;
 r->owner=q;r->serial=37+id;r->present=r->dobj=r->committed=1;r->modelIndex=5;r->program=program;
 r->topology.topologySerial=6;r->topology.boneCount=23;r->treeRevision=4;r->weaponItem=1;
 strcpy(r->model,e->model);strcpy(r->targetname,e->targetname);
 assert(C1V14_RecordInit(q.slot,0,e->r.currentOrigin,e->r.currentAngles,sound,&r->record));
 r->record.tags[C1VT14_PLAYER]=8;r->record.tags[C1VT14_DETACH]=12;
 r->record.tags[C1VT14_BARREL]=15;r->record.tags[C1VT14_FLASH]=17;
 assert(GscVehiclePrepared(r));
}
static void setup(uint64_t program){
 C1V14Definition*d=gscVehicleBank.definitions;
 init();memset(gscVehicles,0,sizeof(gscVehicles));
 readsAt=activities=events=failAt=mutation=0;
 gscVehicleBusy=gscVehicleCancelled=0;gscVehicleBank.count=1;d->type=1;
 g_entities[0].r.ownerNum=ENTITYNUM_NONE;g_clients[0].ps.velocity[0]=72;
 g_clients[0].pers.cmd.angles[1]=17;
 vehicle(0,car,program);vehicle(1,dummy,program);
}
static int alive(void*u){return u==&man;}
static int toggle(GscEntityRef owner,GscEntityRef who){
 char error[128]={0};
 GscEntityUseRequest q={0};
 q.activator=who;q.owner=owner;q.now_ms=100;q.game_time=level.time;q.program=17;
 return GscGameUseBy(NULL,&q,error,sizeof(error),alive,&man);
}
static void positions(void){
 GscVehicleRow*r=gscVehicles;
 playerState_t *ps=&g_clients[0].ps;
 GscVehicleDriverSample receipt;
 setup(17);
 assert(!G_Cod1VehicleDriverCovered(&man));
 r->target=man;r->record.targetEntity=0;r->record.targetActive=1;r->record.values190[4]=18;
 assert(toggle(car,dummy)&&!readsAt&&!r->driver.epoch&&r->target.epoch);
 assert(toggle(car,man)&&readsAt==3&&activities==1&&!r->spawnFlags);
 assert(ps->stats[STAT_COD1_MODE]&COD1_VEHICLE_WEAPON);
 assert(!r->target.epoch&&!r->record.targetActive&&r->record.targetEntity==2047&&!r->record.values190[4]);
 assert(r->mode==2&&!r->driverFollow&&!r->driverBlocked&&GscVehicleDriverSampleRead(r,&receipt));
 assert(receipt.life.completion==42&&r->driverBinding&&ps->viewlocked_entNum==CAR);
 assert(G_Cod1VehicleDriverCovered(&man)==1);
 r->driverBlocked=1;assert(!G_Cod1VehicleDriverCovered(&man));r->driverBlocked=0;
 ++r->driverLife;assert(G_Cod1VehicleDriverCovered(&man)==-1);--r->driverLife;
 ++r->driverBinding;assert(G_Cod1VehicleDriverCovered(&man)==-1);--r->driverBinding;
 ++r->driver.generation;assert(G_Cod1VehicleDriverCovered(&man)==-1);--r->driver.generation;
 ++g_entities[0].r.ownerNum;assert(G_Cod1VehicleDriverCovered(&man)==-1);--g_entities[0].r.ownerNum;
 assert(ps->delta_angles[1]==24576-17&&fabs(ps->viewangles[1]-135)<.001&&!ps->viewangles[2]);
 assert(ps->origin[0]==100&&ps->origin[1]==4&&ps->origin[2]==65&&ps->velocity[0]==72&&(ps->eFlags&EF_TELEPORT_BIT));
 assert(G_Cod1PlayerLinkEndFrame(g_entities)&&ps->origin[2]==64&&updates==1);
 assert(toggle(dummy,man)&&!r->driver.epoch&&r->mode==2&&!gscVehicles[1].mode&&activities==2);
 assert(!G_Cod1VehicleDriverCovered(&man));
 assert(GscVehiclePrepared(r)&&!r->driverLife&&!r->driverBinding&&!G_Cod1EntityLinkPlayerBound(&man));
 assert(ps->viewlocked_entNum==ENTITYNUM_NONE&&ps->origin[1]==-20&&ps->origin[2]==85&&!(ps->eFlags&EF_TELEPORT_BIT));
 assert(G_Cod1PlayerLinkEndFrame(g_entities)&&!ps->cod1LinkMode);
 gscVehicleBank.definitions[0].type=4;r->record.tags[C1VT14_DETACH]=-1;
 assert(toggle(car,man)&&ps->viewlocked_entNum==ENTITYNUM_NONE);
 assert(ps->stats[STAT_COD1_MODE]&COD1_VEHICLE_WEAPON);
 assert(!G_Cod1VehicleDriverCovered(&man));
 assert(toggle(car,man)&&ps->origin[0]==100&&!ps->origin[1]&&ps->origin[2]==205);
 assert(!(ps->stats[STAT_COD1_MODE]&COD1_VEHICLE_WEAPON));
}
static void retired(void){
 GscVehicleRow*r=gscVehicles;
 for(int k=0;k<8;k++){
  playerState_t old;
  GscEntityRef late;
  int carGone=k<5;
  setup(17);assert(toggle(car,man)&&G_Cod1PlayerLinkEndFrame(g_entities));
  old=g_clients[0].ps;late=carGone?car:man;
  late.generation++;
  assert(!GscVehicleRetireReferences(&late)&&r->driverLife&&r->driverBinding);
  assert(GscVehicleRetireReferences(&dummy)==gscVehicles+1&&r->driverLife&&r->driverBinding);
  if(k==1)cod1PlayerLife->receipt.completion++;
  if(k==2)cod1PlayerBinding[0]++;
  if(k==3)g_entities[0].r.ownerNum=DUMMY;
  if(k==4)g_clients[0].ps.viewlocked_entNum=DUMMY;
  if(k==6)g_entities[CAR].r.ownerNum=DUMMY;
  if(k==7)car.generation++;
  if(carGone){
   assert(EntityLinksRetire(&car,0)&&!G_Cod1EntityLinkPlayerBound(&man));
   assert(GscVehicleRetireReferences(&car)==r&&GscVehicleRetireReferences(&car)==r);
   assert(activities==1+(k==0||k==4));
   if(k==0||k==4){
    assert(g_entities[0].r.ownerNum==ENTITYNUM_NONE);
    old.viewlocked_entNum=k?DUMMY:ENTITYNUM_NONE;
     old.stats[STAT_COD1_MODE]&=~COD1_VEHICLE_WEAPON;
   }else assert(g_entities[0].r.ownerNum==(k==3?DUMMY:CAR));
  }else{
   assert(EntityLinksRetire(&man,0)&&!G_Cod1EntityLinkPlayerBound(&man));
   assert(!GscVehicleRetireReferences(&man)&&!GscVehicleRetireReferences(&man));
   assert(activities==1&&g_entities[0].r.ownerNum==CAR);
   assert(g_entities[CAR].r.ownerNum==(k==5?ENTITYNUM_NONE:k==6?DUMMY:0));
   if(k==5)assert(GscVehiclePrepared(r));
   if(k==7)car.generation--;
  }
  assert(!memcmp(&g_clients[0].ps,&old,sizeof(old)));
  assert(r->mode==2&&!r->driver.epoch&&!r->driverBinding&&!r->driverLife&&!r->driverFollow&&!r->driverBlocked);
 }
 puts("PASS retirement of either endpoint without teleport, stale life, binding or allocation");
}
static void deaths(void){
 GscVehicleRow*r=gscVehicles;
 setup(17);assert(toggle(car,man)&&G_Cod1PlayerLinkEndFrame(g_entities));
 assert(GscVehicleEject(r,0,alive,&man)&&r->driverBinding&&activities==1);
 g_entities[0].health=g_clients[0].ps.stats[STAT_HEALTH]=0;
 assert(GscVehicleEject(r,0,alive,&man)&&!r->driverBinding&&activities==2);
 assert(GscVehicleEject(r,0,alive,&man)&&activities==2&&!G_Cod1EntityLinkPlayerBound(&man));
 for(int scriptTurn=0;scriptTurn<2;scriptTurn++){
  setup(17);assert(toggle(car,man)&&!G_Cod1VehicleAfterDeath(&car));
  seatScript=scriptTurn;g_entities[CAR].health=-17;
  assert(G_Cod1VehicleAfterDeath(&car)&&!r->driverBinding&&activities==2&&r->mode==2);
  assert(!G_Cod1EntityLinkPlayerBound(&man)&&g_clients[0].ps.origin[2]==85);
  assert(G_Cod1VehicleAfterDeath(&car)&&activities==2);
  {
   GscVehicleRead q={0};GscVehicleSample state={0};
   q.program=17;q.owner=car;q.kind=GSC_VEHICLE_GET_OWNER;
   gscVehicleBusy=1;
   assert(GscVehicleSampleRead(&q,r,&state)&&!state.driver.epoch);
   q.kind=GSC_VEHICLE_TURRET_READY;
   r->record.fireTime=220;
   assert(GscVehicleSampleRead(&q,r,&state)&&GscVehicleRef(&state.driver,&man)&&
          state.driverLife==42&&!state.driverBinding&&state.raw==220);
   r->mode=1;assert(!GscVehicleSampleRead(&q,r,&state));r->mode=2;
   g_entities[CAR].health=20;assert(!GscVehicleSampleRead(&q,r,&state));g_entities[CAR].health=-17;
   g_entities[man.slot].r.ownerNum=DUMMY;assert(!GscVehicleSampleRead(&q,r,&state));
   g_entities[man.slot].r.ownerNum=ENTITYNUM_NONE;
   ++cod1PlayerLife->receipt.completion;
   assert(!GscVehicleSampleRead(&q,r,&state));
   --cod1PlayerLife->receipt.completion;
   gscVehicleBusy=0;
  }
  if(!scriptTurn)assert(!toggle(car,man)&&activities==2);
  seatScript=1;
 }
 setup(17);assert(toggle(car,man));cod1PlayerBinding[0]++;
 g_entities[CAR].health=0;
 assert(!G_Cod1VehicleAfterDeath(&car)&&activities==1&&G_Cod1EntityLinkPlayerBound(&man));
 setup(17);assert(toggle(car,man)&&toggle(car,man));
 {
  GscVehicleRead q={0};GscVehicleSample state={0};
  g_entities[CAR].health=-17;assert(G_Cod1VehicleAfterDeath(&car));
  q.program=17;q.owner=car;q.kind=GSC_VEHICLE_TURRET_READY;
  gscVehicleBusy=1;assert(!GscVehicleSampleRead(&q,r,&state));gscVehicleBusy=0;
 }
 puts("PASS driver and vehicle death, late reload query, voluntary exit and stale seat");
}
static void staleReads(void){
 GscVehicleRow*r=gscVehicles;
 for(int k=0;k<4;k++){
  GscVehicleRead q={0};GscVehicleSample state={0};
  setup(17);assert(toggle(car,man));q.program=17;q.owner=car;
  q.kind=k&1?GSC_VEHICLE_TURRET_READY:GSC_VEHICLE_GET_OWNER;
  gscVehicleBusy=1;
  assert(GscVehicleSampleRead(&q,r,&state)&&state.driverLife==42&&state.driverBinding==cod1PlayerBinding[0]);
  if(k&2)cod1PlayerBinding[0]++;
  else cod1PlayerLife->receipt.completion++;
  assert(GscVehicleDriverCurrent(r,g_entities+CAR)&&!GscVehicleSampleRead(&q,r,&state));
  gscVehicleBusy=0;
 }
 puts("PASS owner and readiness refuse replaced player life or binding");
}
static void invalid(void){
 GscVehicleRow*r=gscVehicles;
 setup(17);r->record.tags[C1VT14_PLAYER]=-1;
 assert(!toggle(car,man)&&!activities&&!readsAt);
 setup(17);r->record.tags[C1VT14_BARREL]=-1;
 assert(!toggle(car,man)&&!activities&&readsAt==1);
 setup(17);g_entities[0].r.ownerNum=DUMMY;assert(!toggle(car,man)&&!readsAt);
 setup(17);g_entities[CAR].r.ownerNum=0;assert(!toggle(car,man)&&!readsAt);
 setup(17);assert(toggle(car,man));cod1PlayerBinding[0]++;
 assert(!toggle(car,man)&&G_Cod1EntityLinkPlayerBound(&man));
 setup(17);assert(toggle(car,man));cod1PlayerLife->receipt.completion++;
 assert(!toggle(car,man)&&G_Cod1EntityLinkPlayerBound(&man));
 for(int i=1;i<=4;i++)for(int j=1;j<=16;j++){
  setup(17);
  if(i==4)assert(toggle(car,man));
  failAt=i;mutation=j;
  assert(!toggle(car,man)&&readsAt==i&&!gscSeat);
  if(i<3)assert(!activities&&!r->driver.epoch&&!G_Cod1EntityLinkPlayerBound(&man));
  if(i==3)assert(activities==1&&!r->driver.epoch);
  if(i==4)assert(activities==1&&r->driver.epoch&&!G_Cod1EntityLinkPlayerBound(&man));
 }
 puts("PASS seat transforms, player tail, artillery, other receiver, exit fallback and 64 interrupted seat reads");
}
"""
SESSION = r"""
static int vq(void*u,const GscVehicleNodeQuery*q,GscVehicleNodeRef*r,size_t a,size_t*b,int*d,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int vv(void*u,const GscVehicleNodeRef*q,int t,int*b,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int vr(void*u,const GscVehicleNodeRef*q,const char*k,int t,GscVehicleNodeField*b,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int vm(void*u,const GscVehicleMethodRequest*q,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int checkSeat(void*u,const GscEntityRef*q,int t,char*e,size_t n,int(*f)(void*),void*c){
 assert(f(c)&&G_Cod1EntitySameAllocation(q));
 if(!events)assert(q->slot==CAR&&gscVehicles->driver.epoch);
 else assert(events==1&&q->slot==DUMMY&&!gscVehicles->driver.epoch);
 ++events;return 1;
}
static int wreck;
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/trip.gsc"))
  text="main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");"
       "thread listen(m,p,d); wait .05; maps\\vehicle::enter(m,p);wait .05;maps\\vehicle::enter(d,p);wait .05;}"
       "listen(m,p,d){m waittill(\"trigger\",actor);who=m getVehicleOwner();"
       "if(actor==p&&who==p&&m isTurretReady())m locklightvis();"
       "d waittill(\"trigger\",again);if(again==p&&!isdefined(m getVehicleOwner()))d locklightvis();}";
 if(wreck&&!strcmp(path,"maps/trip.gsc"))
  text="main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");"
       "wait .05;maps\\vehicle::enter(m,p);if(m isTurretReady())m locklightvis();wait .05;"
       "if(!isdefined(m getVehicleOwner())&&!m isTurretReady()){wait .05;if(m isTurretReady())d locklightvis();}}";
 if(!strcmp(path,"maps/vehicle.gsc"))text="enter(m,p){m useBy(p);}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void trial(int stack){
 char error[1024]={0};uint64_t id,generation,program;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscHudElemHost h={NULL,hud,check,retire};
 GscEntityCollisionHost collision={0};
 GscVehicleNodeHost nodes={NULL,vq,vv,vr};
 GscVehicleMethodHost methods={NULL,vm,GscVehicleReadState};
 GscSession *s;
 setup(17);controls.setorigin=entity_write;
 collision.notsolid=checkSeat;collision.lock_light_vis=checkSeat;collision.use_by=GscGameUseBy;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d t=%d events=%d %s\n",#call,stack,level.time,events,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 MUST(gsc_session_select_entity_links(s,G_Cod1EntityLinkHost(),error,sizeof(error)));
 MUST(gsc_session_select_startup_hud(s,&h,error,sizeof(error)));
 MUST(gsc_session_select_r200_entity_collision(s,&collision,error,sizeof(error)));
 MUST(gsc_session_select_connectpaths(s,collision.notsolid));
 MUST(gsc_session_select_game_vehicle_nodes(s,&nodes,error,sizeof(error)));
 MUST(gsc_session_select_vehicle_methods(s,&methods,error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error)));
 program=gsc_session_prepared_program_identity(s,id);MUST(program);
 gscVehicles[0].program=gscVehicles[1].program=program;
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 MUST(gsc_session_start(s,id,level.time,error,sizeof(error)));
 for(int i=1;i<=5;i++){
  level.time+=50;level.framenum++;
  MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
  MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
  MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
  MUST(G_Cod1PlayerLinkEndFrame(g_entities));
  if(i==2){
   MUST(events==1&&g_clients[0].ps.cod1LinkMode==1);
   if(wreck){
    gscVehicles->record.fireTime=450;g_entities[CAR].health=-999;
    MUST(G_Cod1VehicleAfterDeath(&car));
   }
  }
  if(wreck&&i==3)gscVehicles->record.fireTime=0;
 }
 MUST(activities==2&&events==2&&!g_clients[0].ps.cod1LinkMode);
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 printf("PASS mode=%d vehicle use, driver and reload after %s\n",stack,wreck?"destruction":"normal exit");
}
int main(void){positions();invalid();deaths();retired();staleReads();trial(0);trial(1);wreck=1;trial(0);trial(1);return 0;}
"""


def source():
    def read(name):
        return (GAME / name).read_text(encoding="utf-8")

    original = player_source()
    link = original[:original.index("static int lookup(")]
    link = link.replace("static int G_Cod1ScriptFrameEntered(void){return 1;}",
                        "static int seatScript=1;static int G_Cod1ScriptFrameEntered(void){return seatScript;}")
    link = link.replace(span(link, "static int G_Cod1VehicleScriptTree(", "static struct {GscTreeModel tree;"), """
static float tagX;
int G_Cod1VehicleScriptTree(const GscEntityRef*,GscTreeModel*);
int G_Cod1VehicleScriptTag(const GscEntityRef*,const GscTreeModel*,const char*,int,cod1ScriptTagResult_t*);
""")
    vehicle = read("gsc_host/g_cod1_vehicle_host.inc")
    methods = read("gsc_host/g_cod1_vehicle_methods.inc")
    path = (ROOT / "src/game/g_cod1_vehicle_nodes.h").read_text(encoding="utf-8")
    bind = {
        "PATH": span(path, "typedef struct {", "int G_Cod1VehiclePathCopy("),
        "ROW": span(vehicle, "typedef struct {", "/* BSP owners are allocated"),
        "PREDICATES": (span(vehicle, "static int GscVehicleRef(const GscEntityRef*a", "static int GscVehicleWeaponReady(")
                       + span(vehicle, "static int GscVehiclePreparedHull(", "/* GAME 3EEB0.")
                       + span(vehicle, "static void GscVehicleForgetDriver(", "static int GscVehicleDestroy(")
                       + span(vehicle, "static GscVehicleRow *GscVehicleRetireReferences(", "int G_Cod1VehicleBeforeFree(")),
        "TAGS": span(vehicle, "static const char *const gscVehicleTagName", "static int GscVehicleBindTags("),
        "LEASE": span(methods, "typedef struct {", '#include "../bg_cod1_vehicle_ground14.h"'),
        "SNAPSHOT": span(methods, "int G_Cod1VehicleScriptSnapshot(", "static int GscVehicleWheelOffset("),
        "OBSERVE": span(methods, "/* An observation is not", "static const GscVehicleMethodHost gscVehicleMethods="),
    }
    host = HOST
    for name, value in bind.items():
        host = host.replace("@" + name + "@", value)
    return "\n".join((link, span(original, "static void init(void)", "static void trial("), host, SETUP,
                      span(player_test, "static int lookup(", "static int script("),
                      span(model_check, "static int hud(", "static int script("), SESSION))


def run(source):
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game/gsc_host", "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    run(source)
