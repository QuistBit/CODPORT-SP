"""Exercise the map death controller's VM and Session prediction boundary.

All tasks, seals, clocks and allocation data are synthetic. Include the
two real translation units separately and never grant a test API to GAME.
No callback offered as a witness is allowed to be executed by the query.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_script_chain_test import CAMPAIGN, HOST, stage

SESSION = r"""
#include "gsc_session.c"
#include <assert.h>

static int map_gate(uint64_t id){abort();return 0;}

void check_forward(GscRuntime*r,const GscActorMethodRequest*input,int(*gate)(void*),void*ctx,
                   int entry,GscMapExecutionCertificate bootstrap){
 GscSession *s=calloc(1,sizeof(*s));
 SessionActorMethodLease l={0};
 SessionMapControllerCall c={0};
 GscActorMethodRequest *q=&l.forwarded;
 GscEntityClock key={0};
 assert(s);
 key.runtime=11;key.catalog=12;key.program=13;key.index=1;key.nodes=7;key.definition=14;
 l.session=s;l.runtime=s->runtime=r;l.session_id=s->view.session_id=15;
 l.origin=s->view.origin_host_ms=400;l.host_now=500;s->view.last_host_ms=500;
 l.input=input;l.original=*q=*input;q->now_ms=500;
 l.vm_current=gate;l.vm_context=ctx;
 s->view.logical_ms=100;s->view.state=GSC_SESSION_RUNNING;
 s->busy=s->actor_method_enabled=s->actor_program_enabled=s->actor_bootstrap_enabled=1;
 s->actor_program.epoch=l.map.receipt=20;l.map.current=map_gate;
 s->animation_namespace_map=s->actor_method_map=s->root_map=l.map;
 s->actor_bootstrap.map_certificate=bootstrap;s->actor_program.receipt=bootstrap.receipt;
 s->actor_method_active=&l;
 s->r243_controller_enabled=s->map_actor_animations_enabled=s->r237_frame_buckets_enabled=1;
 s->actor_construct_complete=s->root_map_enabled=s->actor_admission_attempted=1;
 s->actor_cache_ready=s->script_roots_ready=s->animation_namespace_enabled=1;
 s->map_animation_names.count=s->actor_presence_enabled=s->map_actor_presence_enabled=1;
 s->actor_cache_program=s->script_roots_program=key.program;
 c.s=s;c.r=r;c.id=15;c.generation=7;c.serial=16;c.owner=q->entity;
 c.origin=400;c.hostNow=500;c.key=key;c.root=l.map;c.bootstrap=bootstrap;
 sessionMapControllerCall=entry?&c:NULL;
#define FORWARD(addr) MapSessionPrediction(s,15,bootstrap.receipt,key,addr,session_actor_method_current,&l,16,17,7,entry?7:6)
#define FAULT(x) do{(x)++;assert(FORWARD(q)==-1);(x)--;}while(0)
 assert(FORWARD(q)==400);
 {GscActorMethodRequest other=*q;assert(FORWARD(&other)==-1);}
 FAULT(l.checking);FAULT(q->now_ms);FAULT(l.origin);FAULT(s->view.session_id);
 FAULT(q->entity.generation);FAULT(s->actor_program.receipt);FAULT(s->abort_requested);
 FAULT(key.catalog);FAULT(key.program);FAULT(key.runtime);FAULT(s->view.logical_ms);
 if(entry){FAULT(c.generation);FAULT(c.serial);FAULT(c.key.definition);FAULT(c.owner.slot);}
 sessionMapControllerCall=entry?NULL:&c;
 assert(FORWARD(q)==-1);
 sessionMapControllerCall=NULL;
 free(s);
#undef FORWARD
#undef FAULT
}
"""
VM = r"""
#include "gsc_fixture.c"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
#include <assert.h>
void check_forward(GscRuntime*,const GscActorMethodRequest*,int(*)(void*),void*,int,GscMapExecutionCertificate);
static int map_gate(uint64_t id){abort();return 0;}
static int actor_gate(const GscEntityRef*e,uint64_t serial){abort();return 0;}
static int select_gate(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*s,
 char*e,size_t n,int(*g)(void*),void*c,const GscMainReplacementService*h){abort();return 0;}

static void exercise(GscProgram*g,int entry,int child,int returned,int method){
 GscRuntime *r=calloc(1,sizeof(*r));
 R243ControllerCall call={0};
 R243ControllerLease*l=&call.lease;
 R243MainCapture*c=&call.capture;
 R243TimeRoot clock={0};
 ActorMethodVmLease a={0};
 GscActorMethodRequest q={0},copy;
 GscMapExecutionCertificate map={41,map_gate};
 assert(r);
 Task*t=r->tasks,*run=t+child;
 R243ControllerMainOwner*o=r->r243_controller_main;
 r->program=clock.program=g;r->array_token=11;r->animation_namespace.identity=12;
 r->r243_time_root=r243_time_root_registry=&clock;clock.runtime=r;clock.incarnation=1;clock.bucket=50;
 r->actor_method_enabled=r->entity_method_busy=r->r243_controller_enabled=1;
 r->map_actor_animations_enabled=r->advancing=r->started=1;r->r243_select_with_cleanup=select_gate;
 r->r243_previous_host_ms=50;r->r237_frame_generation=7;r->r237_frame_time_root=1;
 r->execution_budget=&r->r237_frame_budget;r->now_ms=r->r237_frame_target_ms=100;
 r->task_count=2;r->executing_task=run;
 q.method=method;q.runtime_identity=11;q.now_ms=100;
 q.entity.epoch=20;q.entity.slot=25;q.entity.generation=4;
 t->serial=t->map_path_main=200;t->initial_self.kind=V_ENTITY;t->initial_self.entity=q.entity;
 t->depth=1;t->frames[0].fn=find_func(g,find_module(g,"animscripts/death"),"main");
 t->certificate.owner=q.entity;t->certificate.serial=16;t->certificate.current=actor_gate;
 t->map_certificate=map;
 if(child){*run=*t;run->serial++;}
 a.request=&q;a.snapshot=copy=q;a.runtime=r;a.task=run;a.serial=run->serial;r->actor_method_active=&a;
 if(entry){
  l->r=r;l->input=&l->q;l->instance=11;l->catalog=12;l->time_root=1;l->now=100;
  l->select=select_gate;l->map=map;l->q.entity=q.entity;l->q.actor_serial=16;
  l->q.frame_generation=7;l->q.locomotion_source=GSC_MAP_DEATH;
  c->lease=l;c->owner=o;c->armed=1;c->ordinary_source=GSC_MAP_DEATH;
  c->selection.source_changed=1;c->selection.selection_serial=17;c->selection.certificate=t->certificate;
  c->running=t;c->runningSerial=t->serial;c->runningFunction=t->frames[0].fn;
  r->r243_controller_capture=c;r->r243_controller_capture_bytes=sizeof(call);
  r->r243_controller_busy=r->r243_actor_script_scope=r->entity_entry_depth=1;
  r->r243_thread_start_depth=child;t->host_entry_pins=1+child;if(child)run->host_entry_pins=1;
 }else{
  r->r237_frame_open=1;t->retained_owner_refs=1;
  if(returned){t->status=TASK_DEAD;t->depth=0;}
  o->used=1;o->entity=q.entity;o->actor_serial=16;o->runtime=11;o->receipt=9;
  o->ordinary_source=GSC_MAP_DEATH;o->selection=17;o->last_frame=6;o->task_serial=200;
  o->task=t;o->map=map;o->certificate=t->certificate;
 }
#define VERIFY(p) R243MapPrediction(r,p,actor_method_vm_current,&a,12,16,17,7,entry?7:6,map)
#define FAULT(x) do{(x)++;assert(!VERIFY(&q));(x)--;}while(0)
 assert(VERIFY(&q));assert(!VERIFY(&copy));
 check_forward(r,&q,actor_method_vm_current,&a,entry,map);
 FAULT(q.entity.generation);FAULT(a.checking);FAULT(a.serial);FAULT(a.retired);FAULT(q.now_ms);
 FAULT(r->r237_frame_generation);FAULT(clock.incarnation);FAULT(run->serial);FAULT(run->map_path_main);
 FAULT(run->initial_self.entity.slot);FAULT(t->certificate.serial);FAULT(t->map_certificate.receipt);
 r->actor_method_active=NULL;assert(!VERIFY(&q));r->actor_method_active=&a;
 q.invalid_operands=a.snapshot.invalid_operands=1;assert(!VERIFY(&q));
 q.invalid_operands=a.snapshot.invalid_operands=0;
 q.method=a.snapshot.method=GSC_ACTOR_TELEPORT;assert(!VERIFY(&q));q.method=a.snapshot.method=method;
 if(entry){
  FAULT(c->runningSerial);FAULT(c->selection.selection_serial);FAULT(c->initial_stop);
  FAULT(l->q.actor_serial);FAULT(c->ordinary_source);FAULT(t->frames[0].fn);
 }else{
  FAULT(o->actor_serial);FAULT(o->ordinary_source);FAULT(o->last_frame);FAULT(o->selection);
  FAULT(o->task_serial);FAULT(t->retained_owner_refs);FAULT(o->initial_stop);
  o[1]=*o;assert(!VERIFY(&q));o[1].used=0;
 }
 assert(VERIFY(&q));assert(!r->error[0]);
 r243_time_root_registry=NULL;free(r);
}
int main(void){
 char why[1024]={0};int n=0;
 GscProgram*g=gsc_program_create();
 assert(g&&gsc_module_compile(g,"animscripts/death","main(){wait .05;}",why,sizeof(why)));
 for(int m=GSC_ACTOR_BEGIN_PREDICTION;m<=GSC_ACTOR_IS_DEFLECTED;m++)
  for(int entry=0;entry<=1;entry++)for(int child=0;child<=1;child++)
   for(int returned=0;returned<=(!entry&&child);returned++){
    exercise(g,entry,child,returned,m);n++;
   }
 gsc_program_free(g);
 printf("PASS prediction leases %d cases across entry, resume and descendants with stale owner rejection\n",n);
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
        (path / "prediction_vm.c").write_text(VM, encoding="utf-8")
        (path / "prediction_session.c").write_text(SESSION, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", HOST, "/I", CAMPAIGN / "src/game", "/I", HOST.parent, "prediction_vm.c", "prediction_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "prediction_vm.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
