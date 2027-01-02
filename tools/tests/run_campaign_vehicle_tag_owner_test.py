"""Exercise tag validation on a newly committed vehicle and after tree selection."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"


def source():
    def read(name):
        p = GAME / name
        return (p if p.is_file() else ROOT / "src/game" / name).read_text(encoding="utf-8")

    def part(text, begin, end):
        start = text.index(begin)
        return text[start:text.index(end, start+len(begin))]

    game = read("gsc_host/g_cod1_gsc_test.c")
    vehicle = read("gsc_host/g_cod1_vehicle_host.inc")
    methods = read("gsc_host/g_cod1_vehicle_methods.inc")
    look = read("gsc_host/g_cod1_actor_look_host.inc")
    session = read("cod1_gsc/gsc_session_map_actor_look.inc")
    vm = read("cod1_gsc/gsc_vm_r232_actor_look.inc")
    driver = read("cod1_gsc/gsc_vm_r243_controller_driver.inc")
    parts = {
        "ROW": part(vehicle, "typedef struct {", "/* BSP owners are allocated"),
        "MODEL": part(read("g_cod1_entity_host.h"), "typedef struct {\n    cod1SpatialActorKey_t", "/* This state belongs"),
        "PATH": part(read("g_cod1_vehicle_nodes.h"), "typedef struct {", "int G_Cod1VehiclePathCopy("),
        "PREDICATES": (part(vehicle, "static int GscVehicleRef(const GscEntityRef*a", "static int GscVehicleWeaponReady(")
                       + part(vehicle, "static int GscVehiclePreparedHull(", "/* GAME 3EEB0.")),
        "SNAPSHOT": (part(methods, "int G_Cod1VehicleScriptSnapshot(", "/* Native entity fields")
                     + part(methods, "int G_Cod1VehicleScriptTree(", "static int GscVehicleWheelOffset(")),
        "VM": (part(driver, "static const R243ControllerLease*r243_controller_wake_current(", "static int r243_controller_step_current(")
               + part(vm, "typedef struct {\n    GscRuntime *runtime;Task *task;", "static int actor_look_current(")
               + part(vm, "static int map_look_nodes_current(", "/* A late spawn")
               + part(vm, "int R232MapTagOwner(", "GscActorCatalogView R232MapLookData(")),
        "SESSION": (part(session, "typedef struct {\n GscSession*s;GscRuntime*r;", "extern int R232MapPendingLookReceiver(")
                    + part(session, "static SessionMapActorLookLease*sessionMapLookValidation;", "int MapSessionBeginLook(")
                    + part(session, "extern int R232MapTagOwner(", "/* Forward the borrowed logical-time request")),
        "GATE": (part(game, "static int GscMapReceiverScope(", "Cod1TimeView G_Cod1MapTimeView(")
                 + part(game, "extern int MapSessionTagView(", "/* This decision only selects providers")),
        "CACHE": part(look, "typedef struct {\n    cod1ActorBankOwner_t bank;", "static int ActorLookPrivate("),
    }
    text = DRIVER
    for name, body in parts.items():
        text = text.replace("@"+name+"@", body)
    return text


DRIVER = r"""
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include "g_local.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "gsc_map_ordinary_source.h"
#include "bg_cod1_entity_link_math.h"
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_script_entity.h"
#include "cod1_dobj.h"
@MODEL@
@PATH@
@ROW@
typedef struct {uint64_t epoch,early,id,program;} cod1ActorBankOwner_t;
static GscVehicleRow gscVehicles[32];
static uint64_t gscVehicleBankEpoch=51;
static int gscVehicleBusy,deleting,entered=1;
static int GscVehiclePrivate(const void *p,size_t n){return 0;}
static int GscVehicleWeaponReady(const GscVehicleRow*r){return r->weaponItem==1;}
static int G_Cod1ScriptFrameEntered(void){return entered;}
static int GscVehicleDeleteInProgress(void){return deleting;}
static uint64_t G_Cod1EntityMapEpoch(void){return 51;}
static int GscCampaignProgramCurrent(uint64_t epoch){return epoch==51;}
enum {CAR=300};
static GscEntityRef car={51,CAR,1};
static int G_Cod1EntitySameAllocation(const GscEntityRef *q){
 return q&&!memcmp(&car,q,sizeof(car));
}
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
@PREDICATES@
@SNAPSHOT@
static int probes,bad;
static cod1PlaySpace_t serverSpace;
static uint64_t serverRevision,serverCursor;
int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
 GscVehicleRow *r=gscVehicles;
 assert(q->version==COD1_SCRIPT_TAG_API&&q->bytes==sizeof(*q));
 assert(q->model.gameTime==750&&q->model.key.slot==CAR&&q->model.key.generation==1&&
        q->model.key.lease==37&&q->model.topology==6&&q->model.expected==r->treeRevision);
 assert(!strcmp(q->name,"tag_range")&&q->model.modelIndex==5&&!strcmp(q->model.path,"xmodel/range"));
 assert(q->expectedIndex==-1||q->expectedIndex==8);++probes;
 if(q->model.expected!=serverRevision||q->cursor!=serverCursor||
    memcmp(&q->space,&serverSpace,sizeof(serverSpace)))return COD1_DOBJ_STALE;
 out->version=COD1_SCRIPT_TAG_API;out->bytes=sizeof(*out);out->frame=20;
 out->revision=serverRevision;out->topology=6;
 out->index=8;out->hasMatrix=q->expectedIndex==8;
 if(out->hasMatrix){
  float offset[3]={5,7,9},angles[3]={0,45,0},matrix[12];
  assert(C1EL_Frame(offset,angles,matrix));memcpy(out->matrix,matrix,sizeof(matrix));
 }
 switch(bad){
 case 1:return 0;
 case 2:out->revision++;break;
 case 3:out->topology++;break;
 case 4:out->frame+=probes;break;
 case 5:++r->serial;break;
 case 6:++r->treeRevision;break;
 case 7:r->treePending++;break;
 case 8:r->program++;break;
 case 9:r->treeCursor++;break;
 case 10:g_entities[CAR].s.modelindex++;break;
 case 11:g_entities[CAR].r.currentOrigin[1]++;break;
 case 12:r->treeSpace.definition++;break;
 case 13:out->index=-1;return COD1_DOBJ_TAG_ABSENT;
 }
 return COD1_DOBJ_OK;
}

enum {TASK_READY=0,TASK_DEAD=7,MAX_FRAMES=4,V_ENTITY=3};
typedef struct {int kind;GscEntityRef entity;} Value;
typedef struct {
 int context_retired,status,depth;uint64_t serial,map_path_main;Value initial_self;
 struct {int fn,pc;Value self;}frames[MAX_FRAMES];
} Task;
struct GscRuntime {
 int map_actor_look_enabled,map_actor_animations_enabled,r243_source_step_active;
 int r243_source_failed,r243_source_dispatch,r402_source_dispatch,r243_actor_script_scope,advancing,execution_budget;
 const void *r243_source_step_owner,*r243_source_step_lease;
 size_t r243_source_step_owner_bytes,r243_source_step_lease_bytes;
 int animation_namespace_busy,entity_method_busy,actor_look_enabled,now_ms;
 char error[2];
 uint64_t array_token,program;
 struct {GscMapExecutionCertificate map_certificate;uint64_t identity;} animation_namespace;
 Task*executing_task;GscActorLookHost actor_look;
};
typedef struct {
 int lease,depth,fn,pc;
 const GscEntityRef*borrowed;
 int(*current)(void*);
 void*context;
 const GscActorLookRequest*look,*lookExpected;
 uint64_t serial,program;
} MapValidationInput;
static MapValidationInput val,*mapValidationInput;
static int actor_look_current(void*);
#define gsc_runtime_program_identity(r) ((r)->program)
#define actor_look_tag(m) ((m)==GSC_ACTOR_LOOK_TAG_ORIGIN||(m)==GSC_ACTOR_LOOK_TAG_ANGLES)
#define animation_namespace_scope(r) ((r)->animation_namespace.identity==66)
typedef struct {GscRuntime*r;int checking,cancelled;GscActorControllerRequest q;} R243ControllerLease;
typedef struct {R243ControllerLease*lease;} R243ControllerStep;
static int r243_controller_scope(const R243ControllerLease*l){return !l->cancelled;}
static int state_ref_equal(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
@VM@
static R232ActorLookLease look;
static int actor_look_current(void*ctx){return ctx==&look&&actor_look_scope(&look);}
struct GscSession {
 int busy,abort_requested,map_actor_look_enabled,actor_look_enabled,map_actor_program_enabled;
 int actor_program_enabled,actor_bootstrap_enabled,root_map_enabled;
 GscMapExecutionCertificate root_map;
 uint64_t actor_cache_program,script_roots_program,program;
 GscRuntime*runtime;
 GscActorLookHost actor_look;
 struct {char error[2];int state,logical_ms,last_host_ms,origin_host_ms;uint64_t session_id;}view;
};
static GscSession session,*gscTestSession=&session;
static GscRuntime vm;
static Task task;
static int sessionMapValidation;
static uintptr_t sessionMapValidationSerial;
#define gsc_runtime_instance_identity(r) ((r)->array_token)
#define gsc_program_identity(p) (p)
#define session_r237_frame_resources_current(s) ((s)->view.session_id==57)
#define session_actor_program_current(s) ((s)->program==61)
#define session_animation_namespace_private(s,p,n) 0
#define session_animation_namespace_overlap(p,n,q,k) C1V14_Overlap(p,n,q,k)
#define MapSessionResources(s,early,map,live,presence) ((early)==52&&(map).receipt==(live).receipt)
@SESSION@
static struct {int prepared,consumed,cancelled;uint64_t epoch,id,receipt;}gscTestEarlyProgram={1,1,0,51,57,52};
static uint64_t gscTestId=57;
static int gscVehicleFramesSelected=1,gscTestStopRequested,gscTestPreparingEarly;
static cod1ActorBankOwner_t cod1GenericMapOwner={51,52,57,61};
#define G_Cod1ActorPresenceHost() NULL
@GATE@
static struct {int busy,cancelled;uint64_t serial;}cod1ActorLookOperation;
static struct {int busy,cancelled;}cod1GenericOperation;
static struct {uint64_t generation;}cod1MapTrees={53};
static int cod1EntityReady=1;
typedef struct {GscTreeModel tree;}ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
#define ActorGenericMapMatches(b) (!memcmp(b,&cod1GenericMapOwner,sizeof(*(b))))
#define G_Cod1ScriptTreeCurrent(r,m) 0
#define G_Cod1ScriptTag(...) 0
#define ScriptTagQuery(...) 0
#define ActorGoalBuffers(...) 1
#define ActorGenericPrivate(...) 0
#define EntityError(p,n,s) snprintf(p,n,"%s",s)
@CACHE@
#include "gsc_host/g_cod1_script_model_tags.inc"
static GscActorLookRequest expected,request;
static GscActorLookReply result,prior;
static int permit(int validate,const GscEntityRef*ref,uint64_t runtime,int now,
 const GscActorLookRequest *q,GscActorLookReply*out,char*e,size_t cap,int(*current)(void*),void*ctx){
 GscEntityRef copy=*ref;
 int ok,stage;
 SessionMapActorLookLease*l=sessionMapLookValidation;
 if(!MapSessionLookCaller(current))return 0;
 if(validate&&MapSessionLookReceiverMethod(ref,runtime,now,current,ctx)!=expected.method)return 0;
 if(!MapSessionTagReader(ref,q,runtime,now,current,ctx))return 0;
 stage=l->taken;
 assert(!MapSessionTagReader(&copy,q,runtime,now,current,ctx));
 assert(!MapSessionTagReader(ref,q,runtime+1,now,current,ctx));
 assert(!MapSessionTagReader(ref,q,runtime,now+1,current,ctx));
 assert(!MapSessionTagReader(ref,q,runtime,now,current,NULL));
 l->taken=1;assert(MapSessionTagReader(ref,q,runtime,now,current,ctx));
 l->taken=3;assert(!MapSessionTagReader(ref,q,runtime,now,current,ctx));
 l->taken=stage;l->committed=1;
 assert(!MapSessionTagReader(ref,q,runtime,now,current,ctx));l->committed=0;
 ok=ScriptTagReadMap(ref,runtime,now,q,out,e,cap,current,ctx);
 if(ok){
  assert(l->taken==2&&l->committed==!!q);
  assert(!MapSessionLookReceiverMethod(ref,runtime,now,current,ctx));
  assert(MapSessionTagReader(ref,q,runtime,now,current,ctx));
  ++task.frames[0].pc;assert(!MapSessionTagReader(ref,q,runtime,now,current,ctx));--task.frames[0].pc;
 }
 return ok;
}
static int validate(void*u,const GscEntityRef*ref,uint64_t runtime,int32_t now,
 char*e,size_t cap,int(*current)(void*),void*ctx){
 return permit(1,ref,runtime,now,NULL,NULL,e,cap,current,ctx);
}
static int invoke(void*u,const GscActorLookRequest*q,GscActorLookReply*out,
 char*e,size_t cap,int(*current)(void*),void*ctx){
 return permit(0,&q->entity,q->runtime_identity,q->now_ms,q,out,e,cap,current,ctx);
}
static char error[256];
static void setup(unsigned method,uint64_t revision){
 int sound[2]={2047,2047};
 GscVehicleRow*r=gscVehicles;
 gentity_t*e=g_entities+CAR;
 memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
 gscVehicleBusy=deleting=probes=bad=0;entered=1;gscVehicleBankEpoch=51;
 memset(&scriptTagCache,0,sizeof(scriptTagCache));
 memset(&serverSpace,0,sizeof(serverSpace));serverRevision=revision;serverCursor=0;
 level.time=750;level.framenum=7;level.spawning=level.restarted=0;
 e->classname="script_vehicle";e->model="xmodel/range";e->targetname="range";
 e->s.density=COD1_VEHICLE_NET_MARKER;e->s.modelindex=5;
 e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;e->r.contents=0x2080;
 e->s.effect2Time=car.generation;e->s.effect3Time=car.epoch;
 e->r.ownerNum=ENTITYNUM_NONE;e->r.linked=qtrue;e->clipmask=0x810211;e->takedamage=qtrue;
 e->r.currentOrigin[0]=100;e->r.currentOrigin[2]=30;e->r.currentAngles[1]=90;
 e->health=400;
 r->owner=car;r->serial=37;r->present=r->dobj=r->committed=1;r->modelIndex=5;r->program=61;
 r->topology.topologySerial=6;r->topology.boneCount=23;r->treeRevision=revision;r->weaponItem=1;
 strcpy(r->model,e->model);strcpy(r->targetname,e->targetname);
 assert(C1V14_RecordInit(car.slot,0,e->r.currentOrigin,e->r.currentAngles,sound,&r->record));
 assert(GscVehiclePrepared(r));
 memset(&session,0,sizeof(session));memset(&vm,0,sizeof(vm));memset(&task,0,sizeof(task));
 memset(&look,0,sizeof(look));memset(&val,0,sizeof(val));memset(&request,0,sizeof(request));
 memset(&result,0x33,sizeof(result));prior=result;error[0]=0;
 session.busy=session.actor_bootstrap_enabled=session.root_map_enabled=1;
 session.view.state=GSC_SESSION_RUNNING;session.view.session_id=57;
 session.view.last_host_ms=session.view.origin_host_ms=750;session.runtime=&vm;
 session.actor_program_enabled=session.map_actor_program_enabled=1;
 session.actor_cache_program=session.script_roots_program=session.program=vm.program=val.program=61;
 session.actor_look_enabled=session.map_actor_look_enabled=1;
 session.actor_look.validate=validate;session.actor_look.invoke=invoke;
 session.root_map.current=GscCampaignProgramCurrent;session.root_map.receipt=51;
 vm.animation_namespace.map_certificate=session.root_map;
 vm.executing_task=&task;vm.actor_look_enabled=vm.map_actor_look_enabled=1;
 vm.map_actor_animations_enabled=vm.entity_method_busy=1;
 look.runtime=&vm;look.task=&task;look.serial=task.serial=99;task.depth=val.depth=1;
 look.instance=vm.array_token=request.runtime_identity=67;
 look.catalog=vm.animation_namespace.identity=request.catalog_identity=66;
 look.entity=request.entity=car;request.method=method;request.precision_bits=53;
 strcpy(request.tag,"tag_range");expected=request;
 val.borrowed=&car;val.current=map_look_nodes_current;val.context=&look;val.lookExpected=&expected;
 mapValidationInput=&val;
}
static void setup_selected(unsigned method,uint64_t cursor){
 setup(method,10);
 serverSpace.runtime=request.runtime_identity;serverSpace.program=val.program;
 serverSpace.catalog=request.catalog_identity;serverSpace.index=2;
 serverSpace.definition=73;serverSpace.nodes=3;serverCursor=cursor;
 gscVehicles[0].treeSpace=serverSpace;gscVehicles[0].treeCursor=cursor;
}
static int start(void){
 int ok=session_map_actor_look_validate(&session,&car,67,0,error,sizeof(error),map_look_nodes_current,&look);
 assert(!cod1ActorLookOperation.busy&&!sessionMapLookValidation&&!probes);
 return ok;
}
static int finish(void){
 val.borrowed=&request.entity;val.look=&request;
 int ok=session_map_actor_look_invoke(&session,&request,&result,error,sizeof(error),map_look_nodes_current,&look);
 assert(!cod1ActorLookOperation.busy&&!sessionMapLookValidation);
 if(!ok)assert(!memcmp(&result,&prior,sizeof(result)));
 return ok;
}
static void reject(int i){
 GscVehicleRow*r=gscVehicles;gentity_t*e=g_entities+CAR;
 switch(i){
 case 0:r->serial=0;break;
 case 1:r->owner.generation++;break;
 case 2:r->owner.epoch++;break;
 case 3:r->record.entity++;break;
 case 4:r->deleteAttempted=1;break;
 case 5:r->committed=0;break;
 case 6:r->topology.topologySerial=0;break;
 case 7:r->treePending=1;break;
 case 8:r->treeCursor=1;break;
 case 9:r->treeSpace.definition=1;break;
 case 10:r->treeSpace.runtime=1;break;
 case 11:r->program++;break;
 case 12:r->broken=1;break;
 case 13:r->freeing=1;break;
 case 14:e->classname="script_model";break;
 case 15:e->s.density=0;break;
 case 16:e->r.linked=0;break;
 case 17:e->s.modelindex=0;break;
 case 18:e->s.effect2Time++;break;
 case 19:entered=0;break;
 case 20:deleting=1;break;
 case 21:gscVehicleBankEpoch++;break;
 case 22:gscVehicleBusy=1;break;
 case 23:session.abort_requested=1;break;
 case 24:vm.array_token++;break;
 case 25:task.context_retired=1;break;
 case 26:task.serial++;break;
 case 27:task.frames[0].pc++;break;
 case 28:vm.animation_namespace.map_certificate.receipt++;break;
 case 29:val.program++;break;
 case 30:level.time++;break;
 case 31:r->present=0;break;
 default:abort();
 }
}
int main(void){
 int i,j;
 _set_error_mode(_OUT_TO_STDERR);
 _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);
 for(i=0;i<2;++i){
  unsigned method=i?GSC_ACTOR_LOOK_TAG_ANGLES:GSC_ACTOR_LOOK_TAG_ORIGIN;
  /* Initial, detached, selected before LOAD, selected with playback. */
  for(j=0;j<4;++j){
   float v[3];
   if(j<2)setup(method,j?9:0);else setup_selected(method,j==3?17:0);
   assert(start()&&val.serial==37&&look.tagTopology==6&&look.tagRevision==serverRevision);
   assert(finish()&&probes==2&&result.kind==GSC_ACTOR_LOOK_RESULT_VECTOR);
   memcpy(v,result.vector_bits,sizeof(v));
   if(i)assert(fabs(v[0])<0.001&&fabs(v[1]-135)<0.001&&fabs(v[2])<0.001);
   else assert(fabs(v[0]-93)<0.001&&fabs(v[1]-5)<0.001&&fabs(v[2]-39)<0.001);
  }
  for(j=0;j<3;++j){
   setup_selected(method,17);assert(start());
   if(j==0)++serverRevision;
   else if(j==1)++serverSpace.definition;
   else ++serverCursor;
   assert(!finish()&&probes==1&&!scriptTagCache.tag[0]);
  }
  for(j=0;j<32;++j){
   setup(method,0);reject(j);assert(!start());
   setup(method,0);assert(start());reject(j);assert(!finish()&&!probes);
  }
  for(j=1;j<=13;++j){
   setup(method,0);assert(start());bad=j;
   assert(!finish()&&probes&&!scriptTagCache.tag[0]);
   if(j==13)assert(strstr(error,"tag argument not found"));
  }
  setup(method,0);assert(start());gscVehicles->treeRevision=1;assert(!finish()&&!probes);
  setup(method,1);assert(start());gscVehicles->treeRevision=0;assert(!finish()&&!probes);
  setup(method,0);assert(start());gscVehicles->topology.topologySerial++;assert(!finish()&&!probes);
  setup(method,0);assert(start());gscVehicles->serial++;assert(!finish()&&!probes);
  setup(method,0);assert(start());request.tag[1]++;assert(!finish()&&!probes);
  setup(method,0);
  assert(!R232MapTagOwner(&vm,session.root_map,&car,val.current,&look,NULL,61,37,6,0,0,1));
  assert(!R232MapTagOwner(&vm,session.root_map,&car,val.current,&look,NULL,61,37,6,0,2,1));
  assert(!R232MapTagOwner(&vm,session.root_map,&car,val.current,&look,NULL,61,37,6,1,1,1));
  assert(!R232MapTagOwner(&vm,session.root_map,&car,val.current,&look,NULL,61,37,6,0,1,0));
  assert(!val.serial);
  {
   R243ControllerLease controller={0};
   R243ControllerStep step={&controller},other={&controller};
   controller.r=&vm;controller.q.locomotion_source=GSC_MAP_COMBAT;controller.q.entity=car;
   vm.r243_source_step_active=vm.advancing=vm.execution_budget=vm.r243_actor_script_scope=1;
   vm.r243_source_step_owner=&step;vm.r243_source_step_owner_bytes=sizeof(step);
   vm.r243_source_step_lease=&controller;vm.r243_source_step_lease_bytes=sizeof(controller);
#define METHOD() R232MapLookMethod(&vm,&car,val.current,&look,NULL)
   assert(!METHOD());assert(actor_look_step_begin(&look,1)&&look.tagStep==&step&&!look.tagVehicleLease);
   assert(METHOD()==method);
   for(int source=-1;source<=GSC_MAP_TRAVERSE_LIMIT;source++){
    controller.q.locomotion_source=source;
    assert(r243_controller_side_current(&vm,&car,GSC_MAP_WAKE_FACE)==
           (source==0||source==GSC_MAP_COMBAT));
    assert(r243_controller_side_current(&vm,&car,GSC_MAP_WAKE_EYE_POSE)==
           (source==0||source==GSC_MAP_COMBAT));
    assert(!r243_controller_side_current(&vm,&car,GSC_MAP_WAKE_SHOT));
    assert(!r243_controller_side_current(&vm,&car,GSC_MAP_WAKE_SCRIPT_TARGET));
    assert(METHOD()==(source==GSC_MAP_COMBAT?method:0));
   }
   controller.q.locomotion_source=GSC_MAP_COMBAT;
#define STALE(field) do{++(field);assert(!METHOD());--(field);assert(METHOD()==method);}while(0)
   STALE(controller.q.entity.generation);STALE(controller.q.locomotion_source);
   STALE(controller.cancelled);STALE(controller.checking);STALE(vm.r243_source_failed);
   STALE(vm.r243_source_dispatch);STALE(vm.r402_source_dispatch);STALE(vm.r243_source_step_lease_bytes);
   STALE(vm.r243_source_step_owner_bytes);STALE(task.frames[0].pc);
   vm.r243_source_step_owner=&other;assert(!METHOD());vm.r243_source_step_owner=&step;
   vm.r243_source_step_active=0;assert(!METHOD());look.tagStep=NULL;assert(METHOD()==method);
#undef STALE
#undef METHOD
  }
  /* Actor fire awakens the struck vehicle task in the same STEP. Check
   * the independent vehicle row at initial bind, after a model swap and
   * with an active tree. No cross-Actor gaze or new command is granted. */
  for(j=0;j<3;j++){
   R243ControllerLease controller={0},other;
   R243ControllerStep step={&controller},replacement={&controller};
   if(j<2)setup(method,j?9:0);else setup_selected(method,17);
   if(j==1)g_entities[CAR].health=-4; /* destruction script, still a committed vehicle */
   controller.r=&vm;controller.q.entity=car;controller.q.entity.slot++;
   vm.r243_source_step_active=vm.advancing=vm.execution_budget=vm.r243_actor_script_scope=1;
   vm.r243_source_step_owner=&step;vm.r243_source_step_owner_bytes=sizeof(step);
   vm.r243_source_step_lease=&controller;vm.r243_source_step_lease_bytes=sizeof(controller);
   assert(!actor_look_step_begin(&look,1));
   task.initial_self.kind=V_ENTITY;task.initial_self.entity=car;
   task.frames[0].self=task.initial_self;
   assert(!actor_look_step_begin(&look,0));
   controller.q.entity.slot=car.slot;controller.q.entity.generation++;
   assert(!actor_look_step_begin(&look,1));controller.q.entity.slot++;
   assert(actor_look_step_begin(&look,1)&&look.tagStep==&step&&look.tagVehicleLease==&controller);
#define METHOD() R232MapLookMethod(&vm,&car,val.current,&look,NULL)
   assert(METHOD()==method);
   assert(!R232MapTagOwner(&vm,session.root_map,&car,val.current,&look,NULL,61,37,6,9,0,0));
   assert(!R232MapTagOwner(&vm,session.root_map,&car,val.current,&look,NULL,61,37,6,9,0,2));
   assert(!val.serial);
   assert(start()&&val.serial==37&&look.tagRevision==serverRevision);
#define STALE(field) do{++(field);assert(!METHOD());--(field);assert(METHOD()==method);}while(0)
   STALE(task.serial);STALE(task.map_path_main);STALE(task.context_retired);STALE(task.status);
   STALE(task.frames[0].pc);STALE(task.frames[0].self.kind);STALE(task.frames[0].self.entity.generation);
   STALE(task.initial_self.kind);STALE(task.initial_self.entity.slot);STALE(task.initial_self.entity.epoch);
   STALE(controller.q.entity.epoch);STALE(controller.cancelled);STALE(controller.checking);
   STALE(vm.r243_source_failed);STALE(vm.r243_source_dispatch);STALE(vm.r402_source_dispatch);
   STALE(vm.r243_source_step_lease_bytes);STALE(vm.r243_source_step_owner_bytes);
   vm.r243_source_step_owner=&replacement;assert(!METHOD());vm.r243_source_step_owner=&step;
   other=controller;vm.r243_source_step_lease=step.lease=&other;assert(!METHOD());
   vm.r243_source_step_lease=step.lease=&controller;
   vm.r243_source_step_active=0;assert(!METHOD());vm.r243_source_step_active=1;
   if(j==1){
    /* The callback cannot cross a controller replacement even when
     * the replacement addresses the same slot and generation. */
    vm.r243_source_step_lease=step.lease=&other;
    assert(!finish()&&!probes&&!scriptTagCache.tag[0]);
    vm.r243_source_step_lease=step.lease=&controller;
   }
   assert(finish()&&probes==2&&result.kind==GSC_ACTOR_LOOK_RESULT_VECTOR);
#undef STALE
#undef METHOD
  }
 }
 puts("PASS tag angles and origin, initial, detached, selected and playback, Actor and vehicle STEP ownership");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"gate.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1",
                        "/DCOD1_GSC_R216_GAMEPLAY_WIP=1", "/I", GAME, "/I", GAME/"cod1_gsc",
                        "/I", ROOT/"src/game", "/I", ROOT/"src/game/cod1_gsc",
                        "gate.c", "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path/"gate.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
