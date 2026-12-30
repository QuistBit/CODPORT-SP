"""Build the campaign's immediate thread entry with path and vehicle node validators."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc"

FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

enum { V_UNDEFINED, V_ENTITY, V_LEVEL, V_STRUCT, V_NODE, V_VEHICLE_NODE };
enum { TASK_READY, TASK_SLEEP, TASK_EVENT, TASK_DEAD };
enum { MAX_PARAMS=5, GSC_NODE_QUERY_CAPACITY=128, GSC_VEHICLE_NODE_CAPACITY=64, CONFIGURED_PRECACHE_ACTIVE=7 };
typedef struct { uint64_t epoch; unsigned index, generation; } GscVehicleNodeRef;
typedef struct { uint64_t epoch; unsigned slot, generation; } GscEntityRef;
typedef GscVehicleNodeRef GscNodeRef;
typedef struct { int kind, object; GscEntityRef entity; GscVehicleNodeRef vehicle_node; GscNodeRef node; } Value;
typedef struct { uint64_t receipt; int (*current)(uint64_t); } GscMapExecutionCertificate;
typedef struct { uint64_t serial; GscEntityRef owner; int (*current)(void); } GscEntityExecutionCertificate;
typedef struct {
 void *user;
 int (*validate)(void *,const GscVehicleNodeRef *,int,int *,char *,size_t,int(*)(void *),void *);
} GscVehicleNodeHost;
typedef struct {
 int status, context_retired;
 unsigned host_entry_pins;
 uint64_t serial, map_path_main;
 GscEntityExecutionCertificate certificate;
 GscMapExecutionCertificate map_certificate;
 Value initial_self, *initial_thread_result;
} Task;
typedef GscVehicleNodeHost GscNodeQueryHost;
typedef struct { int vehicle_nodes_selected,node_queries_selected; } GscProgram;
typedef struct {
 Task *executing_task,*array_dispatch_root,*array_dispatch_child;
 int now_ms,advancing,*execution_budget,anim_data_enabled,configured_precache_phase;
 unsigned r243_thread_start_depth;
 uint64_t next_serial,root;
 int bucket,vehicle_nodes_enabled,arrays_enabled,state_enabled,vehicle_node_busy,entity_method_busy;
 int entity_field_busy,entity_inheritance_busy,entity_prepare_busy,entity_certificate_busy;
 GscProgram *program;
 GscMapExecutionCertificate anim_data;
 GscVehicleNodeHost vehicle_nodes;
 GscNodeQueryHost node_queries;
 int node_query_busy,node_queries_enabled;
 char error[128];
} GscRuntime;

static GscRuntime runtime;
static Task parent, newborn;
static GscProgram program, other;
static Value receiver;
static int budget, acquired, executed, queued, calls, mode, target_calls;

static int rfail(GscRuntime *r,int line,const char *why,...){
 (void)line;
 if(!r->error[0])snprintf(r->error,sizeof(r->error),"%s",why);
 return 0;
}
static uint64_t r237_owner_stamp(const GscRuntime*r){return r->root;}
static int r237_owner_current(const GscRuntime*r,uint64_t root){return root&&r->root==root;}
static int r237_bucket(const GscRuntime*r){return r->bucket;}
static int current_map(uint64_t id){return id==91;}
static int current_entity(void){return 1;}
static int entity_certificate_current(GscRuntime*r,Task*t){
 if(r->error[0]||t->status==TASK_DEAD)return 0;
 if(t->map_certificate.receipt&&!t->map_certificate.current(t->map_certificate.receipt)){
  t->status=TASK_DEAD;t->context_retired=1;return 0;
 }
 return 1;
}
static int entity_task_current(GscRuntime*r){return entity_certificate_current(r,r->executing_task);}
static int refresh_state_context(GscRuntime*r,Task*t){return entity_certificate_current(r,t);}
static int anim_data_current(GscRuntime*r,Task*t){return r->anim_data.current(r->anim_data.receipt)&&t==&parent;}
static int state_ref_equal(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int r243_thread_target(GscRuntime*r,Task*p,const GscEntityRef*e,GscEntityExecutionCertificate*out,int line){
 ++target_calls;return rfail(r,line,"wrong entity resolver");
}
static int world_handle(GscRuntime*r,int id){return id>8;}
static int struct_value_valid(GscRuntime*r,const Value*v){return v->object>0;}
static Task *task_acquire(GscRuntime*r,int line){
 assert(r->executing_task==&parent&&parent.host_entry_pins==1&&r->r243_thread_start_depth==1);
 assert(!r->vehicle_node_busy&&!r->entity_method_busy);++acquired;
 return &newborn;
}
static int push_frame(GscRuntime*r,Task*t,int fn,const Value*args,int argc,const Value*self,int line){
 assert(t==r->executing_task&&t==&newborn&&t->host_entry_pins==1);
 assert(!memcmp(self,&t->initial_self,sizeof(*self))&&self!=&receiver);
 assert(fn==8&&argc==1&&args[0].kind==V_LEVEL);
 return 1;
}
static int run_selected_task(GscRuntime*r,Task*t,int*b){
 assert(b==&budget&&t==&newborn&&r->executing_task==t);
 assert(t->map_certificate.receipt==91&&t->map_certificate.current==current_map);
 if(t->initial_self.kind==V_NODE){
  assert(!t->certificate.serial&&!t->certificate.current&&!t->map_path_main);
  assert(t->initial_self.node.index==17&&t->initial_self.node.generation==4);
  assert(t->initial_self.node.epoch==UINT64_C(0x1000000EF));
 }
 if(t->initial_self.kind==V_VEHICLE_NODE){
  assert(!t->certificate.serial&&!t->certificate.current&&!t->map_path_main);
  assert(t->initial_self.vehicle_node.index==17&&t->initial_self.vehicle_node.generation==4);
  assert(t->initial_self.vehicle_node.epoch==UINT64_C(0x1000000EF));
 }
 t->status=TASK_EVENT;++executed;return 1;
}
static int stack_event_queue_suspend_child(GscRuntime*r,Task*t,uint64_t s,Task*p,uint64_t ps,uint64_t root){
 assert(t==&newborn&&t->status==TASK_EVENT&&p==&parent&&p==r->executing_task);
 assert(t->serial==s&&s==46&&p->serial==ps&&ps==45&&root==r->root);
 assert(!t->host_entry_pins&&!p->host_entry_pins&&!t->initial_thread_result);
 ++queued;return 1;
}
#define stack_wait_queue_suspend_child(...) 1
#define task_retire_frames(t) ((void)0)
#define task_results_clear(t) ((void)0)
static int suspended;
static void task_results_finish(GscRuntime *r,Task *t){
 /* Every successful child in this fixture waits for an event. */
 (void)r;(void)t;assert(0);
}
static void task_results_suspend(GscRuntime *r,Task *t,uint64_t serial){
 assert(r==&runtime&&r->executing_task==&parent&&t==&newborn&&t->serial==serial);
 assert(serial==46&&t->status==TASK_EVENT&&!t->host_entry_pins&&!t->initial_thread_result);
 assert(queued==1&&!suspended);
 ++suspended;
}
#define configured_precache_child_begin(r,p,c) 0
#define configured_precache_child_end(r,c,j) ((void)(j))
#define configured_precache_close(r) ((void)0)
#define configured_precache_unwind(r) ((void)0)

/* implementation */

static int validate(void*u,const GscVehicleNodeRef*ref,int now,int*alive,char*error,size_t n,
                     int(*current)(void*),void*ctx){
 GscRuntime *r=u;
 assert(current(ctx)&&now==710&&r->entity_method_busy);
 assert((receiver.kind==V_NODE?r->node_query_busy:r->vehicle_node_busy)&&ref!=&receiver.node);
 assert(ref!=&receiver.vehicle_node&&r->executing_task==&parent&&parent.host_entry_pins==1);
 ++calls;
 *alive=ref->epoch==UINT64_C(0x1000000EF)&&ref->index==17&&ref->generation==4;
 switch(mode){
 case 1:return 0;
 case 2:*alive=2;break;
 case 3:++((GscVehicleNodeRef*)ref)->index;break;
 case 4:++r->now_ms;break;
 case 5:++r->bucket;break;
 case 6:++r->root;break;
 case 7:++parent.serial;break;
 case 8:++parent.certificate.serial;break;
 case 9:r->executing_task=&newborn;break;
 case 10:++r->anim_data.receipt;break;
 case 11:++parent.map_certificate.receipt;break;
 case 12:r->program=&other;break;
 case 13:r->execution_budget=NULL;break;
 case 14:--budget;break;
 case 15:r->node_queries.user=r->vehicle_nodes.user=NULL;break;
 case 16:parent.status=TASK_SLEEP;break;
 case 17:parent.context_retired=1;break;
 case 18:receiver.node.index=receiver.vehicle_node.index=1;break; /* caller storage is no longer borrowed */
 }
 return 1;
}
static void reset(void){
 acquired=executed=queued=mode=calls=target_calls=0;budget=100;
 memset(&runtime,0,sizeof(runtime));
 memset(&parent,0,sizeof(parent));memset(&newborn,0,sizeof(newborn));
 program.vehicle_nodes_selected=other.vehicle_nodes_selected=1;
 runtime.executing_task=&parent;runtime.execution_budget=&budget;runtime.program=&program;
 runtime.advancing=runtime.anim_data_enabled=runtime.vehicle_nodes_enabled=runtime.arrays_enabled=runtime.state_enabled=1;
 runtime.now_ms=710;runtime.bucket=700;runtime.root=9;runtime.next_serial=46;
 runtime.vehicle_nodes=(GscVehicleNodeHost){&runtime,validate};
 runtime.node_queries=runtime.vehicle_nodes;runtime.node_queries_enabled=1;
 program.node_queries_selected=other.node_queries_selected=1;
 parent.map_certificate=runtime.anim_data=(GscMapExecutionCertificate){91,current_map};
 parent.status=TASK_READY;parent.serial=45;parent.map_path_main=44;
 parent.certificate=(GscEntityExecutionCertificate){33,{99,17,4},current_entity};
 parent.initial_self.kind=V_ENTITY;parent.initial_self.entity=parent.certificate.owner;
 receiver=(Value){V_VEHICLE_NODE,0,{99,17,4},{UINT64_C(0x1000000EF),17,4}};
}
static void attempt(int expected,int validations){
 Value arg={V_LEVEL},result={0};
 suspended=0;
 int ok=r243_spawn_initial(&runtime,8,&arg,1,&receiver,83,&result);
 assert(suspended==expected);
 if(mode==11){ /* loss of the map retires the caller and unwinds without a script error */
  assert(ok&&!runtime.error[0]&&parent.context_retired&&parent.status==TASK_DEAD);
  assert(!acquired&&!executed&&!queued&&calls==1&&!target_calls&&runtime.next_serial==46);
  assert(!runtime.vehicle_node_busy&&!runtime.entity_method_busy&&!parent.host_entry_pins&&!runtime.r243_thread_start_depth);
  return;
 }
 if(ok!=expected)fprintf(stderr,"spawn=%d expected=%d mode=%d error=%s\n",ok,expected,mode,runtime.error);
 assert(ok==expected&&acquired==expected&&queued==expected&&executed==expected&&calls==validations);
 assert(runtime.next_serial==46+expected&&!target_calls&&runtime.executing_task==&parent);
 assert(!runtime.r243_thread_start_depth&&!parent.host_entry_pins&&!newborn.host_entry_pins);
 assert(!runtime.vehicle_node_busy&&!runtime.node_query_busy&&!runtime.entity_method_busy);
 if(!expected)assert(runtime.error[0]);
}
#define REJECT(change,n) do{reset();change;attempt(0,n);}while(0)
int main(void){
 int i;
 reset();attempt(1,1);
 reset();parent.map_certificate=(GscMapExecutionCertificate){0};attempt(1,1);
 reset();mode=18;attempt(1,1);
 for(i=1;i<=17;i++)REJECT(mode=i,1);
 REJECT(receiver.vehicle_node.epoch=0,0);
 REJECT(receiver.vehicle_node.generation=0,0);
 REJECT(receiver.vehicle_node.index=64,0);
 REJECT(receiver.vehicle_node.epoch=239,1);
 REJECT(receiver.vehicle_node.generation=3,1);
 REJECT(receiver.vehicle_node.index=16,1);
 REJECT(runtime.vehicle_nodes_enabled=0,0);
 REJECT(program.vehicle_nodes_selected=0,0);
 REJECT(runtime.entity_field_busy=1,0);
 REJECT(parent.map_certificate.receipt=runtime.anim_data.receipt=0,0);
 REJECT(receiver.kind=V_NODE,0);
 #define PATH_NODE() do{reset();receiver.kind=V_NODE;receiver.node=receiver.vehicle_node;}while(0)
 PATH_NODE();attempt(1,1);
 PATH_NODE();mode=18;attempt(1,1);
 PATH_NODE();parent.map_certificate=(GscMapExecutionCertificate){0};attempt(1,1);
 for(i=1;i<=17;i++){PATH_NODE();mode=i;attempt(0,1);}
 PATH_NODE();runtime.node_queries_enabled=0;attempt(0,0);
 PATH_NODE();program.node_queries_selected=0;attempt(0,0);
 PATH_NODE();receiver.node.generation=0;attempt(0,0);
 PATH_NODE();receiver.node.index=GSC_NODE_QUERY_CAPACITY;attempt(0,0);
 PATH_NODE();--receiver.node.generation;attempt(0,1);
 PATH_NODE();--receiver.node.index;attempt(0,1);
 PATH_NODE();++receiver.node.epoch;attempt(0,1);
 #undef PATH_NODE
 REJECT(receiver.kind=V_STRUCT,0);
 reset();receiver.kind=V_STRUCT;receiver.object=1;attempt(1,0);
 reset();receiver.kind=V_ENTITY;attempt(1,0);
 assert(newborn.certificate.serial==33&&newborn.map_path_main==44);
 puts("PASS path and vehicle node thread identity, map ownership, event suspension and stale contexts");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (CAMPAIGN / "gsc_vm_r243_thread_start.inc").read_text(encoding="utf-8")
    nodes = (CAMPAIGN / "gsc_vm_vehicle_nodes.inc").read_text(encoding="utf-8")
    limits = (CAMPAIGN / "gsc_fixture.c").read_text(encoding="utf-8").splitlines()
    depth, = (s for s in limits if s.startswith("#define R243_THREAD_DEPTH "))
    body = depth + "\n" + nodes[:nodes.index("static int vehicle_node_compare(")]
    path_nodes = (CAMPAIGN / "gsc_vm_node_queries.inc").read_text(encoding="utf-8")
    body += path_nodes[:path_nodes.index("static int node_compare(")]
    body += source[source.index("static uint64_t r243_map_path_child("):]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "node.c").write_text(FIXTURE.replace("/* implementation */", body), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "node.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "node.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
