"""Verify the campaign-only selection for the existing synchronous VM receiver scan."""
import argparse
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game"

PRELUDE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
typedef int (*GscDeveloperAfterProgram)(uint64_t,uint64_t,uint64_t);
typedef struct {uint64_t receipt;int(*current)(uint64_t);} GscMapExecutionCertificate;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {
 GscMapExecutionCertificate map,animation,developer;
 int(*frame_active)(void);
 int(*actor_current)(const GscEntityRef*,uint64_t);
 int(*vehicle_current)(const GscEntityRef*,uint64_t);
 int(*damage_trigger_current)(const GscEntityRef*,uint64_t);
 int(*script_model_current)(const GscEntityRef*,uint64_t);
 int(*spawner_current)(const GscEntityRef*,uint64_t);
 GscMapExecutionCertificate developer_program;
 GscDeveloperAfterProgram developer_after_program;
 int(*turret_current)(const GscEntityRef*,uint64_t);
 int(*touch_current)(const GscEntityRef*,uint64_t);
 int(*placed_model_current)(const GscEntityRef*,uint64_t);
} GscReadOnlyContext;
typedef struct {GscMapExecutionCertificate certificate;} Setting;
typedef struct {int developer_selected,map_developer_selected,developer_value_only;Setting developer;} GscProgram;
typedef struct {
 int map_actor_program_enabled,actor_bootstrap_enabled,turret_program_admitted,root_map_enabled;
 int map_developer_selected,developer_selected,animation_namespace_enabled;
 struct {unsigned count;} map_animation_names;
 GscMapExecutionCertificate root_map,animation_namespace_map;
 Setting developer;
 int actor_program_enabled;
 struct {GscMapExecutionCertificate map_certificate;} actor_bootstrap;
} GscSession;
enum {TASK_READY=0,TASK_DEAD=3,V_ENTITY=2};
typedef struct {int kind;GscEntityRef entity;} Value;
typedef struct {uint64_t serial;int(*current)(const GscEntityRef*,uint64_t);GscEntityRef owner;} GscEntityExecutionCertificate;
typedef struct {
 GscEntityExecutionCertificate certificate;
 uint64_t serial;
 int host_entry_pins,context_retired;
 GscMapExecutionCertificate map_certificate;
 int depth,status;
 Value initial_self;
 struct {Value self;} frames[5];
 struct {uint64_t serial;} returned_body;
} Task;
typedef struct {
 GscReadOnlyContext readonly_context;
 int native_readonly_scan,entities_enabled,anim_data_enabled,animation_namespace_enabled;
 int animation_refs_enabled,map_actor_animations_enabled,developer_admitted,state_enabled;
 int entity_certificate_busy,entity_prepare_busy,started;
 int advancing,execution_budget,r237_frame_buckets_enabled,r243_thread_start_enabled;
 int placed_cohort,r55_breakdown_scope,r237_start_draining,r237_frame_open,model_starting;
 struct {int words;} stack_program;
 GscMapExecutionCertificate anim_data;
 Setting developer_admission;
 GscProgram*program;
 Task*executing_task;
 void*readonly_entity_user;
 int (*readonly_entity_validate)(void*,const GscEntityRef*);
 struct {void*user;int(*validate)(void*,const GscEntityRef*);}entities;
 char error[128];
} GscRuntime;
static int active=1,calls,missing,mutate,checks,retired;
static int gsc_runtime_model_starting(const GscRuntime*r){return r->model_starting;}
static int frame(void){return active;}
static int valid(uint64_t a){return a>0;}
static int other(uint64_t a){return a>1;}
static int actor(const GscEntityRef*q,uint64_t serial){return q->generation==serial;}
static int vehicle(const GscEntityRef*q,uint64_t serial){return q->slot==1&&serial==74;}
static int damage(const GscEntityRef*q,uint64_t serial){return q->slot==1&&q->generation==serial;}
static int spawned(const GscEntityRef*q,uint64_t serial){return q->slot==1&&serial==q->generation&&q->epoch==3;}
static uint64_t intake=79;
static int spawner(const GscEntityRef*q,uint64_t serial){return q->slot==1&&serial==intake;}
static int unrelated(const GscEntityRef*q,uint64_t serial){return serial==74;}
static int allocation(void*u,const GscEntityRef*q){
 assert(u);
 calls++;
 if(mutate)((GscEntityRef*)q)->slot++;
 return q->slot!=missing;
}
static int state_ref_equal(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int rfail(GscRuntime*r,int i,const char*s){r->error[0]=1;return 0;}
static int entity_certificate_current(GscRuntime*r,Task*t){
 ++checks;
 if(t->certificate.current(&t->initial_self.entity,t->certificate.serial))return 1;
 t->status=TASK_DEAD;
 return 0;
}
static void r54_dirty_mark_task(GscRuntime*r,Task*t){++retired;}
static void entity_task_retire(GscRuntime*v,Task*t){r54_dirty_mark_task(v,t);t->status=TASK_DEAD;}
static int returning_self(GscRuntime*r,Task*t,const GscEntityRef*q){return 0;}
static int state_entity_live(GscRuntime*r,const GscEntityRef*q){assert(0);return -1;}
"""
CHECK = r"""
static void duplicates(const GscRuntime*input){
 unsigned saved=0,runs=0;
 for(unsigned code=0;code<4096;code++){
  Task t={0};
  Value*slots[6]={&t.initial_self};
  int distinct=0;
  t.depth=5;
  for(unsigned i=0;i<6;i++){
   unsigned k=(code>>(i*2))&3;
   if(i)slots[i]=&t.frames[i-1].self;
   slots[i]->kind=V_ENTITY;
   slots[i]->entity=(GscEntityRef){3+(k==3),1+(k==2),22+(k==1)};
   if(!i||!state_ref_equal(&slots[i]->entity,&slots[i-1]->entity))++distinct;
  }
  for(int native=0;native<=1;native++){
   int read=0;
   GscRuntime r=*input;r.native_readonly_scan=native;
   calls=missing=mutate=0;
   assert(readonly_receivers_live(&r,&t,&read)&&read&&calls==(native?distinct:6));
   saved+=6-calls;++runs;
   missing=slots[0]->entity.slot;calls=read=0;
   assert(!readonly_receivers_live(&r,&t,&read)&&read&&calls==1);
   missing=0;read=calls=0;mutate=1;
   assert(!readonly_receivers_live(&r,&t,&read)&&r.error[0]&&calls==1);
  }
 }
 calls=missing=mutate=0;
 assert(saved==5120);
 printf("PASS %u repeated receiver scans, %u native reads avoided, generation, epoch, stale, generic and mutation\n",runs,saved);
}
int main(void){
 GscProgram g={1,1,0,{{42,other}}};
 GscSession s={1,1,0,1,1,1,1,{2},{31,valid},{31,valid},{{42,other}},1,{{30,other}}};
 GscReadOnlyContext c={{30,other},{31,valid},{42,other},frame,actor,vehicle,damage,spawned,spawner};
 GscRuntime r={0};
 Task t={0};
 int i,kind,refused=0;
 assert(session_map_scan_matches(&s,&c));
#define NO(x) do{assert(!(x));refused++;}while(0)
 for(i=0;i<19;++i){
  GscSession a=s;
  GscReadOnlyContext b=c;
  switch(i){
  case 0:a.map_actor_program_enabled=0;break;
  case 1:a.actor_bootstrap_enabled=0;break;
  case 2:a.turret_program_admitted=1;break;
  case 3:a.root_map_enabled=0;break;
  case 4:a.map_developer_selected=0;break;
  case 5:a.developer_selected=0;break;
  case 6:a.animation_namespace_enabled=0;break;
  case 7:a.map_animation_names.count=0;break;
  case 8:b.map.receipt++;break;
  case 9:b.map.current=valid;break;
  case 10:a.animation_namespace_map.current=other;break;
  case 11:b.animation.receipt++;break;
  case 12:b.developer.receipt++;break;
  case 13:b.developer.current=valid;break;
  case 14:b.frame_active=NULL;break;
  case 15:b.actor_current=NULL;break;
  case 16:a.actor_program_enabled=0;break;
  case 17:a.root_map.receipt++;break;
  case 18:a.root_map.current=other;break;
  }
  NO(session_map_scan_matches(&a,&b));
 }
 r.program=&g;
 r.entities.user=&s;r.entities.validate=allocation;
 r.state_enabled=r.entities_enabled=r.anim_data_enabled=r.animation_namespace_enabled=r.map_actor_animations_enabled=1;
 r.anim_data=c.animation;
 gsc_runtime_bind_scan(&r,&c,&s,allocation,1);
 duplicates(&r);
 t.map_certificate=c.map;t.certificate.current=actor;t.certificate.serial=22;
 t.depth=5;t.initial_self.kind=V_ENTITY;
 t.initial_self.entity.epoch=3;t.initial_self.entity.slot=1;t.initial_self.entity.generation=22;
 for(i=0;i<5;i++){t.frames[i].self=t.initial_self;t.frames[i].self.entity.slot=i+2;}
 r.executing_task=&t;
 assert(readonly_context_selected(&r,&t));
 {
  GscRuntime a=r;Task b=t;
  a.executing_task=&b;a.readonly_context.turret_current=unrelated;
  a.advancing=a.execution_budget=a.r237_frame_buckets_enabled=a.r243_thread_start_enabled=1;
  b.serial=7;b.certificate.current=unrelated;b.certificate.owner=b.initial_self.entity;
  assert(!readonly_context_selected(&a,&b));
  a.r237_frame_open=1;assert(readonly_context_selected(&a,&b));
  a.r237_start_draining=1;assert(!readonly_context_selected(&a,&b));
  b.host_entry_pins=1;assert(!readonly_context_selected(&a,&b));
  a.model_starting=1;assert(readonly_context_selected(&a,&b));
  b.certificate.owner.generation++;assert(!readonly_context_selected(&a,&b));
 }
 for(i=0;i<18;i++){
  GscProgram changed=g;GscRuntime a=r;Task b=t;
  a.program=&changed;a.executing_task=&b;
  switch(i){
  case 0:active=0;break;
  case 1:b.certificate.current=NULL;break;
  case 2:a.anim_data.receipt++;break;
  case 3:b.map_certificate.current=valid;break;
  case 4:a.entities.user=NULL;break;
  case 5:a.entities.validate=NULL;break;
  case 6:a.native_readonly_scan=0;break;
  case 7:a.readonly_context.frame_active=NULL;break;
  case 8:a.entities_enabled=0;break;
  case 9:a.anim_data_enabled=0;break;
  case 10:a.map_actor_animations_enabled=0;break;
  case 11:a.animation_refs_enabled=1;break;
  case 12:a.developer_admitted=1;break;
  case 13:changed.developer.certificate.receipt++;break;
  case 14:changed.developer.certificate.current=valid;break;
  case 15:changed.map_developer_selected=0;break;
  case 16:a.executing_task=NULL;break;
  case 17:changed.developer_selected=0;break;
  }
  NO(readonly_context_selected(&a,&b));active=1;
 }
 assert(refresh_state_context(&r,&t)&&calls==6&&checks==1&&!retired);
 for(kind=0;kind<4;kind++){
  checks=calls=missing=0;t.status=1;
  t.certificate.serial=kind==3?79:kind?22:74;
  t.certificate.current=kind==3?spawner:kind==2?spawned:kind?damage:vehicle;
  assert(readonly_context_selected(&r,&t));
  assert(refresh_state_context(&r,&t)&&calls==6&&checks==1&&retired==kind);
  for(i=0;i<17;++i){
   GscProgram changed=g;GscRuntime a=r;Task b=t;
   a.program=&changed;a.executing_task=&b;
   switch(i){
   case 0:b.certificate.current=unrelated;break;
   case 1:
    if(kind==3)a.readonly_context.spawner_current=NULL;
    else if(kind==2)a.readonly_context.script_model_current=NULL;
    else if(kind)a.readonly_context.damage_trigger_current=NULL;
    else a.readonly_context.vehicle_current=NULL;
    break;
   case 2:b.map_certificate=c.animation;break;
   case 3:b.map_certificate.receipt=0;break;
   case 4:b.returned_body.serial=11;break;
   case 5:a.native_readonly_scan=0;break;
   case 6:a.entities.validate=NULL;break;
   case 7:a.map_actor_animations_enabled=0;break;
   case 8:active=0;break;
   case 9:a.readonly_context.frame_active=NULL;break;
   case 10:a.readonly_context.actor_current=NULL;break;
   case 11:b.map_certificate.current=valid;break;
   case 12:a.anim_data.receipt++;break;
   case 13:changed.developer_value_only=1;a.developer_admitted=1;a.developer_admission=g.developer;break;
   case 14:a.readonly_context.developer.receipt++;break;
   case 15:a.executing_task=&t;break;
   case 16:b.certificate.current=NULL;break;
   }
   NO(readonly_context_selected(&a,&b));active=1;
  }
  if(kind==3){
   checks=calls=0;intake++;
   assert(refresh_state_context(&r,&t)&&calls==0&&checks==1&&t.status==TASK_DEAD);
   intake--;t.status=1;
  }
  checks=calls=0;missing=4;
  assert(refresh_state_context(&r,&t)&&calls==4&&checks==2&&retired==kind+1&&t.status==TASK_DEAD);
 }
 checks=calls=0;t.status=1;t.certificate.serial=22;t.certificate.current=actor;
 assert(refresh_state_context(&r,&t)&&calls==4&&checks==2&&retired==5&&t.status==TASK_DEAD);
 checks=calls=missing=0;t.status=1;mutate=1;
 assert(!refresh_state_context(&r,&t)&&r.error[0]&&calls==1&&t.initial_self.entity.slot==1);
 r.error[0]=0;mutate=0;g.developer_value_only=1;r.developer_admitted=1;
 r.developer_admission=g.developer;r.map_actor_animations_enabled=0;
 assert(readonly_context_selected(&r,&t));
 r.developer_admission.certificate.receipt++;
 NO(readonly_context_selected(&r,&t));
 printf("PASS map scan guards=%d actor+vehicle+damage+spawned+spawner live=6 stale, mutation, previous admission\n",refused);
 return 0;
}
"""


def function(source, prefix):
    start = source.index(prefix)
    return source[start:source.index("\n}", start) + 2] + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    session = (GAME / "cod1_gsc/gsc_session.c").read_text(encoding="utf-8")
    vm = (GAME / "cod1_gsc/gsc_vm_state.inc").read_text(encoding="utf-8")
    code = PRELUDE + function(session, "static int session_map_scan_matches(")
    code += function(vm, "void gsc_runtime_bind_scan(")
    # Actor query-program dispatch has its own full fixture. This test
    # consumes the production certificate and receiver-scan functions.
    code += vm[vm.index("static int readonly_certificate_matches("):
               vm.index("static int actor_same_native_reader(")]
    code += function(vm, "static int readonly_receivers_live(GscRuntime *r,")
    code += function(vm, "static int refresh_state_context(GscRuntime *r,")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "scan.c").write_text(code + CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "scan.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "scan.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
