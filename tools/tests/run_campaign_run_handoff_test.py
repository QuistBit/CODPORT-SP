"""A detached run keeps its real timed archive until normal MAIN replacement."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_script_chain_test import CAMPAIGN, HOST, stage

SESSION = r"""
#include "gsc_session.c"
static GscSession testSession;
static GscSession *gscTestSession=&testSession;
static uint64_t gscTestId=17;
static struct {int time;} level;
void set_clock(GscRuntime*r,int base,int delta){
 GscSession*s=gscTestSession;
 s->runtime=r;s->r237_frame_buckets_enabled=s->busy=1;
 s->view.session_id=gscTestId;s->view.state=GSC_SESSION_RUNNING;
 s->view.origin_host_ms=base;s->view.logical_ms=100;
 s->view.last_host_ms=level.time=base+100+delta;
}
@FRAME@
"""

VM = r"""
#define GAMEDLL 1
#include "gsc_fixture.c"
#include <assert.h>

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
void set_clock(GscRuntime*,int,int);
int G_Cod1MapDisarmedRunFrame(const GscEntityRef*,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,int);
/* Exercise the initializer that the campaign binds, without the
 * training wrapper. These four unrelated services are never called. */
#define ActorControllerInitReturn NULL
#define ActorControllerSelectMain NULL
#define ActorControllerAnimationStep NULL
#define ActorControllerNormalUpdate NULL
@CONTROLLER@
#undef ActorControllerInitReturn
#undef ActorControllerSelectMain
#undef ActorControllerAnimationStep
#undef ActorControllerNormalUpdate
static int proof,checks;
int G_Cod1MapDisarmedRun(const GscEntityRef*ref,uint64_t serial,uint64_t runtime,
 uint64_t catalog,uint64_t selection,uint64_t frame,int now){
 assert(ref->epoch==15&&ref->slot==7&&ref->generation==5&&serial==23);
 assert(runtime==11&&catalog==12&&selection==3&&frame==7&&now==950);checks++;
 return proof;
}
static int validate(void*u,const GscEntityRef*e){return e->epoch==15&&e->slot==7&&e->generation==5;}
static int actor_gate(const GscEntityRef*e,uint64_t serial){return validate(NULL,e)&&serial==23;}
static int map_gate(uint64_t id){return id==15;}
static int replacement_current(void*ctx){return ctx!=NULL;}
static int select_gate(void*u,const GscActorControllerRequest*q,GscActorControllerSelection*s,
 char*e,size_t n,int(*g)(void*),void*c,const GscMainReplacementService*h){abort();return 0;}

static void replace_main(GscRuntime*r,R243ControllerMainOwner*o){
 R243ControllerCall call={0};
 R243ControllerLease*l=&call.lease;
 R243MainReplacement x={0};
 Task*t=o->task;
 l->r=r;l->host=r->r243_controller;l->select=r->r243_select_with_cleanup;
 l->q.frame_generation=r->r237_frame_generation;l->q.entity=o->entity;l->q.actor_serial=o->actor_serial;
 l->map=o->map;l->animationMap=r->anim_data;l->instance=r->array_token;
 l->catalog=r->animation_namespace.identity;l->time_root=r->r237_frame_time_root;l->now=l->bucket=r->now_ms;
 call.copied=l->q;l->input=&call.copied;call.capture.lease=l;
 r->r243_controller_capture=&call.capture;r->r243_controller_capture_bytes=sizeof(call);
 r->r243_controller_busy=1;x.lease=l;x.owner=o;x.seal=*o;
 assert(r243_replace_main(&x,0,3,replacement_current,r));
 assert(t->status==TASK_SLEEP&&t->retained_owner_refs==1&&t->endon_count==1);
 assert(r243_replace_main(&x,1,3,replacement_current,r));
 assert(!o->used&&!t->retained_owner_refs&&!r243_replace_main(&x,1,3,replacement_current,r));
 r->r243_controller_busy=0;r->r243_controller_capture=NULL;r->r243_controller_capture_bytes=0;
}

static void exercise(GscProgram*g,int archived,int left,int dispatch){
 GscRuntime*r=calloc(1,sizeof(*r));
 R243TimeRoot clock={0};
 StateField fields[2]={0};
 Value args[2]={0};
 int entries[]={0,2};
 StackLocalLayout locals={0};
 Task*t=r->tasks;
 R243ControllerMainOwner*o=r->r243_controller_main;
 GscEntityRef ref={0};
 uint64_t insertion;
 int before=checks;
 assert(r);
 r->program=clock.program=g;r->array_token=11;r->animation_namespace.identity=12;
 r->r243_time_root=r243_time_root_registry=&clock;clock.runtime=r;clock.incarnation=1;
 clock.bucket=50;clock.next_insertion=40;
 r->state_enabled=r->endon_enabled=r->r243_controller_enabled=r->r237_frame_buckets_enabled=1;
 r->entities_enabled=r->event_payloads_enabled=r->animation_namespace_enabled=r->anim_data_enabled=1;
 r->entities.validate=validate;g->animation_namespace_selected=g->r237_frame_buckets_selected=1;
 r->animation_namespace.program=g;r->animation_namespace.runtime_identity=r->array_token;
 r->anim_data.current=map_gate;r->anim_data.receipt=15;r->animation_namespace.map_certificate=r->anim_data;
 r->map_actor_animations_enabled=r->advancing=r->started=r->r237_frame_open=1;
 r->r243_select_with_cleanup=select_gate;r->r243_previous_host_ms=50;
 r->r243_controller=cod1ControllerHost;
 assert(r->r243_controller.disarmed_run_frame==G_Cod1MapDisarmedRunFrame);
 r->r237_frame_generation=7;r->r237_frame_time_root=1;
 r->execution_budget=&r->r237_frame_budget;r->now_ms=r->r237_frame_target_ms=100;
 r->task_count=2;r->stack_wait_queue_enabled=archived;
 ref.epoch=15;ref.slot=7;ref.generation=5;
 o->entity=o->certificate.owner=ref;o->certificate.current=actor_gate;o->map.current=map_gate;
 o->map.receipt=15;o->runtime=11;o->selection=3;o->last_frame=6;o->actor_serial=o->certificate.serial=23;
 o->task=t;o->task_serial=t->map_path_main=t->serial=21;
 o->used=1;o->ordinary_source=2;o->receipt=61;
 t->directory_slot=1;t->certificate=o->certificate;t->map_certificate=o->map;
 t->initial_self.kind=V_ENTITY;t->initial_self.entity=ref;t->status=TASK_SLEEP;
 t->retained_owner_refs=t->depth=t->endon_count=1;t->endon[0].scope=EVENT_ENTITY;
 t->endon[0].owner=ref;strcpy(t->endon[0].event,"killanimscript");
 t->frames[0].allocation=1;t->frame_sequence=1;
 if(archived){
  r->stack_program.function_count=1;r->stack_program.entry=entries;
  t->frames[0].compact=calloc(1,sizeof(*t->frames[0].compact));
  t->frames[0].compact->layout=&locals;t->frames[0].compact->strings=&r->stack_strings;
  t->stack=calloc(1,sizeof(*t->stack));t->stack->strings=&r->stack_strings;
  t->stack->frames[0].pc=1;
 }
 r->state_fields=fields;r->state_field_capacity=2;r->state_field_scan_end_plus1=3;
 fields[0].used=fields[1].used=1;fields[0].owner=fields[1].owner=ref;
 fields[0].owner_kind=fields[1].owner_kind=V_ENTITY;
 strcpy(fields[0].name,"anim_gunHand");strcpy(fields[1].name,"anim_gunInHand");
 fields[0].value.kind=fields[1].value.kind=args[0].kind=args[1].kind=V_STRING;
 strcpy(fields[0].value.str,left?"left":"right");strcpy(fields[1].value.str,"weapon");
 strcpy(args[0].str,"weapon");strcpy(args[1].str,left?"tag_weapon_left":"TAG_WEAPON_RIGHT");
 assert(r237_queue_offer(r,t,75,0)&&stack_wait_queue_suspend(r,t,1));
 assert(!!t->wait_archive==archived);insertion=t->r237_insertion;
 r->executing_task=t+1;
#define REMOVE() r243_run_attachment(r,&t->initial_self,GSC_ENTITY_METHOD_DETACH,args,2)
#define INIT(a) r243_run_scripted(r,&o->certificate,a)
#define EMPTY() do{strcpy(fields[0].value.str,"none");fields[1].value.kind=V_UNDEFINED;}while(0)
#define ARMED() do{strcpy(fields[0].value.str,left?"left":"right");fields[1].value.kind=V_STRING;}while(0)
 INIT(1);assert(!o->disarm.frame);
 args[1].str[0]='x';REMOVE();assert(!o->disarm.frame);args[1].str[0]=left?'t':'T';
 args[0].str[0]='x';REMOVE();assert(!o->disarm.frame);args[0].str[0]='w';
 t->host_entry_pins=1;REMOVE();assert(!o->disarm.frame);t->host_entry_pins=0;
 t->status=TASK_READY;REMOVE();assert(!o->disarm.frame);t->status=TASK_SLEEP;
 t->wake_ms=100;REMOVE();assert(!o->disarm.frame);t->wake_ms=75;
 r->r243_controller.disarmed_run_frame=NULL;REMOVE();assert(!o->disarm.frame);
 r->r243_controller.disarmed_run_frame=G_Cod1MapDisarmedRunFrame;
 REMOVE();assert(o->disarm.frame==7&&!o->disarm.admitted);
 r243_run_attachment(r,&t->initial_self,GSC_ENTITY_METHOD_ATTACH,args,2);
 assert(!o->disarm.frame);
 REMOVE();INIT(1);assert(!o->disarm.frame);
 REMOVE();EMPTY();INIT(0);assert(!o->disarm.frame);
 ARMED();REMOVE();EMPTY();t->r237_insertion++;INIT(1);assert(!o->disarm.frame);t->r237_insertion--;
 ARMED();REMOVE();EMPTY();INIT(1);assert(o->disarm.admitted);
 r->executing_task=NULL;clock.bucket=75;set_clock(r,850,0);
 if(dispatch){
  proof=1;
  assert(r237_dispatch_task53(r,t,r->execution_budget,1,NULL)&&checks==before+1);
 }else{
 assert(stack_wait_queue_resume(r,t,1));r237_queue_take(r,t);
#define HOLD() r243_run_handoff(r,t,1,insertion)
#define BAD(x) do{++(x);assert(HOLD()==0);--(x);}while(0)
 BAD(t->serial);BAD(t->retained_owner_refs);BAD(t->map_path_main);BAD(t->host_entry_pins);
 BAD(t->context_retired);BAD(t->initial_self.entity.generation);BAD(t->map_certificate.receipt);
 BAD(t->certificate.serial);BAD(o->ordinary_source);BAD(o->last_frame);BAD(o->initial_stop);
 BAD(o->task_serial);BAD(o->disarm.frame);BAD(o->disarm.wake);BAD(o->disarm.insertion);
 BAD(t->endon[0].owner.generation);BAD(r->r237_frame_generation);BAD(clock.incarnation);
 o[1]=*o;assert(!HOLD());o[1].used=0;
 r->r243_controller.disarmed_run_frame=NULL;assert(!HOLD());
 r->r243_controller.disarmed_run_frame=G_Cod1MapDisarmedRunFrame;
 set_clock(r,850,1);assert(!HOLD());set_clock(r,850,0);
 assert(checks==before);
 proof=0;assert(!HOLD()&&checks==before+1);
 proof=-1;assert(!HOLD()&&checks==before+2);
 proof=1;assert(HOLD()==1&&checks==before+3);
 }
 assert(t->wake_ms==100&&t->r237_insertion==insertion+1&&t->r237_enqueued&&
   t->status==TASK_SLEEP&&t->retained_owner_refs==1&&!!t->wait_archive==archived);
 assert(!o->disarm.frame&&!HOLD());clock.bucket=100;r->r237_frame_open=0;
 replace_main(r,o);
 assert(t->status==TASK_DEAD&&t->retained_owner_refs==0&&t->context_retired&&
        !t->wait_archive&&!t->retained_archive_refs&&!t->endon_count);
 assert(t->wake_ms==100&&t->r237_insertion==insertion+1&&!r->error[0]);
 endon_collect_retired(r);
 r243_time_root_registry=NULL;free(r);
}
int main(void){
 GscProgram*g=gsc_program_create();assert(g);
 for(int archive=0;archive<2;archive++)for(int left=0;left<2;left++)
  for(int dispatch=0;dispatch<2;dispatch++)exercise(g,archive,left,dispatch);
 gsc_program_free(g);
 puts("PASS detached run, both hands, timed archive, dispatch and single MAIN replacement with killanimscript");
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
        host = (CAMPAIGN / "src/game/gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
        start = host.index("static const GscActorScriptedControllerHost cod1ControllerHost=")
        controller = host[start:host.index("};", start) + 2]
        (path / "handoff.c").write_text(VM.replace("@CONTROLLER@", controller), encoding="utf-8")
        source = (CAMPAIGN / "src/game/gsc_host/g_cod1_native_thread_frame.inc").read_text(encoding="utf-8")
        start = source.index("int G_Cod1MapDisarmedRunFrame(")
        frame = source[start:source.index("\n}", start) + 2]
        (path / "clock.c").write_text(SESSION.replace("@FRAME@", frame), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", HOST, "/I", CAMPAIGN / "src/game", "/I", HOST.parent, "handoff.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "clock.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "handoff.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
