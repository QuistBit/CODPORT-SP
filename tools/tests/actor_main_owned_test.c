/* Exercise both adapters with an existing, retained ordinary MAIN at a closed
 * R237 frame. The program, task, time root and all VM/session code are real.
 * Only the GAME select/identity services are supplied by this driver. */
#include "../../src/game/cod1_gsc/gsc_fixture.c"
#include "../../src/game/cod1_gsc/gsc_session.h"
#include <stdio.h>
#include <stdarg.h>

GscSession *actor_main_test_session(GscProgram*,GscRuntime*,GscMapExecutionCertificate);
void actor_main_test_change_map(GscSession*);
int actor_main_session_state(GscSession*);
int actor_main_live(GscSession*);
int actor_map_controller_scope_test(GscRuntime*,GscMapExecutionCertificate);
unsigned test_ranges,test_functions,test_tasks;
void G_Printf(const char *fmt,...){(void)fmt;}
#define CHECK(condition) do{if(!(condition)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#condition);exit(1);}}while(0)

static int resolverMode,sourceReads;
static char capturedError[384];
static void capture_message(const char *format,...){
 va_list args;va_start(args,format);vsnprintf(capturedError,sizeof(capturedError),format,args);va_end(args);
}
static int resolver(void *u,const GscEntityRef *e,GscEntityExecutionCertificate *cert,char *error,size_t cap){
 (void)u;(void)e;(void)cert;
 if(resolverMode)snprintf(error,cap,"resolver details");
 return resolverMode==2;
}
static int source_rejected(const GscEntityRef *e,uint64_t serial,int now,int s,int *out,int(*current)(void*),void *u){
 (void)e;(void)serial;(void)now;(void)s;(void)out;(void)current;(void)u;++sourceReads;return 0;
}
static int resolver_frontdoor(int mode){
 GscEntityRef e={0};const GscEntityRef *owner=&e;const char *name="fixture";int source=2,now=0;
 GscSession *gscTestSession=NULL;uint64_t gscTestId=0;
 GscThreadEntityAuthorityHost host={NULL,resolver};const GscThreadEntityAuthorityHost *authority=&host;
 resolverMode=mode;sourceReads=0;capturedError[0]=0;
#define G_Cod1ActorLocomotionSource source_rejected
#define GscTestTurretCurrent NULL
#define G_Printf capture_message
#include "actor_main_caller.inc"
#undef G_Printf
#undef GscTestTurretCurrent
#undef G_Cod1ActorLocomotionSource
 return 0;
stop:
 return sourceReads==(mode==2)&&!strcmp(capturedError,mode?
  "[Training] fixture owned locomotion failed source=2: resolver details\n":
  "[Training] fixture owned locomotion failed source=2: \n");
}

enum Scenario { KEEP_EVENT, KEEP_SLEEP, STALE_INPUT, MUTATE_BORROWED, STALE_MAP,
               REUSE_ACTOR, REENTER, CHANGE_WITHOUT_RELEASE, MUTATE_EXTERNAL,
               LATE_MAP, REPLACE, RETIRE_AFTER_REPLACE, FIRST_ENTRY };
static GscEntityExecutionCertificate actor;
static GscMapExecutionCertificate map;
static GscSession *session;
static GscRuntime *runtime;
static enum Scenario mode;
static int selected,generation,mapCalls,actorCalls,validateCalls,typed;
static int cleanups,animSteps;
static char order[2048];static size_t orderLength;
#ifndef TEST_FROZEN
static GscLocomotionMainResult innerFailure;
#endif
static void mark(char c){CHECK(orderLength+1<sizeof(order));order[orderLength++]=c;order[orderLength]=0;}
static int map_current(uint64_t id){mark('m');++mapCalls;return id==17||(mode==LATE_MAP&&id==18);}
static int cert_current(const GscEntityRef *e,uint64_t serial){
 mark('c');++actorCalls;
 if(mode==LATE_MAP&&actorCalls==3)actor_main_test_change_map(session);
 if(mode==MUTATE_BORROWED&&actorCalls==1){((GscEntityRef*)e)->slot++;return 1;}
 return serial==9&&e->epoch==77&&e->generation==(uint32_t)generation;
}
static int alive(void *user,const GscEntityRef *e){
 (void)user;mark('v');++validateCalls;return e->epoch==77&&e->generation==(uint32_t)generation;
}
static int select_main(void *user,const GscActorControllerRequest *q,GscActorControllerSelection *out,
 char *error,size_t cap,int(*current)(void*),void *context,const GscMainReplacementService *service){
 (void)user;(void)error;(void)cap;CHECK(q->entity.slot==8&&q->entity.generation==(uint32_t)generation);
 mark('s');CHECK(current(context));++selected;
#ifndef TEST_FROZEN
 CHECK(!gsc_session_take_locomotion(runtime).actor.serial);
 CHECK(!gsc_runtime_owned_locomotion_main(runtime).ok);
#endif
 if(mode!=FIRST_ENTRY)CHECK(service&&service->run);else CHECK(!service);
 memset(out,0,sizeof(*out));out->certificate=actor;out->selection_serial=5;
 if(mode==STALE_MAP)actor_main_test_change_map(session);
 if(mode==REUSE_ACTOR)++generation;
 if(mode==MUTATE_EXTERNAL)actor.serial++;
 if(mode==REENTER){
  char why[64];
  mark('i');
#ifndef TEST_FROZEN
  if(typed){
   innerFailure=gsc_session_owned_locomotion_main(session,31,actor,0);
   CHECK(!innerFailure.ok&&!strcmp(innerFailure.error,"reentrant adapter operation"));
  }else
#endif
   CHECK(!gsc_session_locomotion_main(session,31,&actor,0,why,sizeof(why)));
  mark('r');
 }
 if(mode==CHANGE_WITHOUT_RELEASE)out->source_changed=1;
 if(mode==REPLACE||mode==RETIRE_AFTER_REPLACE){
  mark('0');CHECK(service->run(service->context,0,5,current,context));
  mark('1');CHECK(service->run(service->context,1,5,current,context));++cleanups;
  out->selection_serial=6;out->source_changed=1;
 }else if(mode==FIRST_ENTRY){out->selection_serial=1;out->source_changed=1;}
 return 1;
}
static int animation_step(void *u,const GscActorControllerRequest *q,const GscActorControllerAnimationServices *api,
 char *e,size_t cap,int(*current)(void*),void *ctx){
 (void)u;(void)e;(void)cap;mark('a');CHECK(q->locomotion_source==1&&api&&current(ctx));++animSteps;
 if(mode==RETIRE_AFTER_REPLACE)++generation;
 return 1;
}
typedef struct {
 int ok,state,selectCount,mapChecks,certChecks,validChecks,frame,retained,cleared,steps;
 uint64_t serial,receipt;int status;
 unsigned ranges,funcs,tasks;
 char error[GSC_SESSION_ERROR_CAP];
 char callbacks[2048];
} Observation;

static Observation run(int stack,int own,enum Scenario action){
 char why[256]={0};Observation result={0};GscProgram *p;GscRuntime *r;
#ifndef TEST_FROZEN
 GscLocomotionMainResult outerResult={0};
#endif
 Task *task;R243ControllerMainOwner *owner;int entering=action>=REPLACE;
 mode=action;typed=own;generation=2;selected=mapCalls=actorCalls=validateCalls=cleanups=animSteps=0;orderLength=0;order[0]=0;
 memset(&actor,0,sizeof(actor));actor.owner.epoch=77;actor.owner.slot=8;actor.owner.generation=2;
 actor.serial=9;actor.current=cert_current;map.receipt=17;map.current=map_current;
 p=gsc_program_create();CHECK(p);
 CHECK(gsc_module_compile(p,"animscripts/stop",
   "main(){ wait 0.05; } extra(arg){ label = \"example\"; }",why,sizeof(why)));
 CHECK(gsc_program_link(p,"animscripts/stop",why,sizeof(why)));
 r=gsc_runtime_new(p,NULL,NULL,why,sizeof(why));if(!r)fprintf(stderr,"runtime: %s\n",why);CHECK(r);runtime=r;
#ifndef TEST_FROZEN
 /* The minimal stop fixture does not enable arrays. A composed Actor
  * program owns a runtime identity even before its first command. */
 {GscRuntime*bound=gsc_runtime_new(p,NULL,NULL,why,sizeof(why));
  CHECK(bound&&!bound->array_token&&array_token_new(&bound->array_token));
  CHECK(actor_map_controller_scope_test(bound,map));
  gsc_runtime_free(bound);
 }
#endif
 if(stack)CHECK(gsc_runtime_select_stack_vm(r,why,sizeof(why)));
 r->entities.validate=alive;r->r243_select_with_cleanup=select_main;
 r->r243_controller_enabled=r->r237_frame_buckets_enabled=1;
 r->advancing=r->entity_sequence_busy=1;CHECK(r243_time_root_construct(r));
 r->advancing=r->entity_sequence_busy=0;r->r237_frame_time_root=r237_owner_stamp(r);
 r->started=1;r->r237_frame_generation=8;r->r243_next_main_receipt=8;
 p->animation_namespace_selected=r->animation_namespace_enabled=r->anim_data_enabled=1;
 r->animation_namespace.program=p;r->animation_namespace.identity=23;
 r->animation_namespace.runtime_identity=r->array_token;
 r->animation_namespace.map_certificate=r->anim_data=map;
 if(entering){
  r->r243_controller.animation_step=animation_step;
  r->lifetime_enabled=r->results_enabled=r->scalar_switch_enabled=r->state_enabled=r->names_enabled=1;
  r->event_payloads_enabled=r->endon_enabled=p->r237_frame_buckets_selected=1;
  r->r237_frame_budget=MAX_STEPS;r->r243_previous_host_ms=0;r->now_ms=1;
  CHECK(r237_bucket_set(r,1,r->r237_frame_time_root));r->next_serial=7;
 }
 task=task_acquire(r,0);CHECK(task);task->serial=6;task->retained_owner_refs=1;
 task->status=action==KEEP_SLEEP?TASK_SLEEP:TASK_EVENT;
 task->certificate=actor;task->map_certificate=map;
 owner=r->r243_controller_main;owner->used=1;owner->ordinary_source=2;owner->entity=actor.owner;
 owner->certificate=actor;owner->actor_serial=actor.serial;owner->map=map;owner->selection=5;
 owner->runtime=r->array_token;owner->task=task;owner->task_serial=task->serial;owner->receipt=7;
 if(entering){
  task->endon_count=1;task->endon[0].scope=EVENT_ENTITY;task->endon[0].owner=actor.owner;
  strcpy(task->endon[0].event,"killanimscript");
  if(action==FIRST_ENTRY){memset(owner,0,sizeof(*owner));task->retained_owner_refs=0;task->status=TASK_DEAD;}
 }
 session=actor_main_test_session(p,r,map);CHECK(session);
#ifndef TEST_FROZEN
 CHECK(!gsc_session_take_locomotion(r).actor.serial&&!gsc_runtime_owned_locomotion_main(r).ok);
#endif
 if(action==STALE_INPUT)++generation;
 test_ranges=test_functions=test_tasks=0;
#ifndef TEST_FROZEN
 if(own){
  outerResult=gsc_session_owned_locomotion_main(session,31,actor,entering?1:0);
  result.ok=outerResult.ok;strcpy(result.error,outerResult.error);
 }else
#endif
 result.ok=gsc_session_locomotion_main(session,31,&actor,entering?1:0,result.error,sizeof(result.error));
 strcpy(result.callbacks,order);
 result.ranges=test_ranges;result.funcs=test_functions;result.tasks=test_tasks;
 result.mapChecks=mapCalls;result.certChecks=actorCalls;result.validChecks=validateCalls;
 result.selectCount=selected;result.state=actor_main_session_state(session);
 result.cleared=cleanups;result.steps=animSteps;
 if(actor_main_live(session)){
  result.frame=(int)owner->last_frame;result.retained=(int)task->retained_owner_refs;
  result.serial=owner->task_serial;result.receipt=owner->receipt;result.status=task->status;
  CHECK(!r->r243_controller_capture&&!r->r243_controller_busy&&!r->advancing);
  if(action==KEEP_EVENT&&!own){
   GscEntityScriptRun out={0},sentinel={0};
   strcpy(why,"unchanged");sentinel.task_serial=123;out=sentinel;
   CHECK(!gsc_session_locomotion_main(session,31,&task->certificate,0,why,sizeof(why)));
   CHECK(!strcmp(why,"unchanged"));
   CHECK(!gsc_session_locomotion_main(session,31,&actor,0,(char*)task,sizeof(*task)));
   CHECK(!gsc_session_locomotion_main(session,31,&actor,0,(char*)&actor,sizeof(actor)));
   CHECK(!gsc_runtime_locomotion_main(r,&task->certificate,&map,0,&out));
   CHECK(!gsc_runtime_locomotion_main(r,&actor,&task->map_certificate,0,&out));
   CHECK(!gsc_runtime_locomotion_main(r,&actor,&map,0,(GscEntityScriptRun*)task));
   CHECK(!gsc_runtime_locomotion_main(r,&actor,&map,0,(GscEntityScriptRun*)&actor));
   CHECK(p->funcs[1].params);
   CHECK(!gsc_session_locomotion_main(session,31,&actor,0,(char*)p->funcs[1].params,1));
   CHECK(!gsc_session_locomotion_main(session,31,&actor,0,(char*)p->code,1));
   if(stack){
    CHECK(r->stack_strings.atoms&&r->stack_program.locals[1].names);
    CHECK(!gsc_session_locomotion_main(session,31,&actor,0,(char*)r->stack_program.locals[1].names,1));
    CHECK(!gsc_session_locomotion_main(session,31,&actor,0,r->stack_strings.atoms[0].text,1));
    CHECK(!strcmp(r->stack_strings.atoms[0].text,"example"));
   }
   CHECK(!memcmp(&out,&sentinel,sizeof(out))&&task->serial==6&&actor.serial==9);
  }
 }
 printf("OBS\t%d\t%d\t%s\t%d\t%d\t%d\t%d\t%llu\t%llu\t%d\t%d\t%d\t%s\t%s\n",stack,action,own?"owned":"public",
   result.ok,result.state,result.selectCount,result.frame,(unsigned long long)result.serial,
   (unsigned long long)result.receipt,result.retained,result.cleared,result.steps,result.error,result.callbacks);
 CHECK(gsc_session_destroy(session,why,sizeof(why)));
#ifndef TEST_FROZEN
 if(own){
  CHECK(!strcmp(outerResult.error,result.error));
  if(action==REENTER)CHECK(!strcmp(innerFailure.error,"reentrant adapter operation"));
 }
#endif
 return result;
}
int main(void){
 int stack,mode;
 for(mode=0;mode<=2;mode++)CHECK(resolver_frontdoor(mode));
#ifdef TEST_FROZEN
 for(stack=0;stack<=1;stack++)for(mode=KEEP_EVENT;mode<=FIRST_ENTRY;mode++)(void)run(stack,0,mode);
#else
 for(stack=0;stack<=1;stack++){
  for(mode=KEEP_EVENT;mode<=CHANGE_WITHOUT_RELEASE;mode++){
   Observation a=run(stack,0,mode),b=run(stack,1,mode);
   int good=mode==KEEP_EVENT||mode==KEEP_SLEEP;
   if(a.ok!=good||b.ok!=good||strcmp(a.error,b.error))
     fprintf(stderr,"mode=%d expected=%d public=%d %s owned=%d %s\n",mode,good,a.ok,a.error,b.ok,b.error);
   CHECK(a.ok==good&&b.ok==good&&!strcmp(a.error,b.error));
   CHECK(!strcmp(a.callbacks,b.callbacks));
   CHECK(a.state==b.state&&a.selectCount==b.selectCount&&a.mapChecks==b.mapChecks&&
         a.certChecks==b.certChecks&&a.validChecks==b.validChecks&&a.frame==b.frame&&a.retained==b.retained);
   if(good){
    CHECK(a.frame==8&&a.retained==1&&a.selectCount==1);
    CHECK(a.ranges==6&&a.funcs==12&&a.tasks==6);
    CHECK(!b.ranges&&!b.funcs&&!b.tasks);
   }
   printf("%s case=%d ok=%d selects=%d current=%d/%d/%d guards=%u/%u\n",
    stack?"stack":"classic",mode,a.ok,a.selectCount,a.mapChecks,a.certChecks,a.validChecks,a.ranges,b.ranges);
  }
  {Observation a=run(stack,0,MUTATE_EXTERNAL);CHECK(!a.ok&&strstr(a.error,"resources retired"));}
  /* The historical pointer API checks the caller's map before the final
   * owner-current callback. Keep it unchanged. The owned map itself must
   * still be attached after that callback, even if both receipts validate. */
  {Observation a=run(stack,0,LATE_MAP),b=run(stack,1,LATE_MAP);CHECK(a.ok&&!b.ok);}
  for(mode=REPLACE;mode<=FIRST_ENTRY;mode++){
   Observation a=run(stack,0,mode),b=run(stack,1,mode);
   if(!a.ok||!b.ok)fprintf(stderr,"case %d public %d '%s', owned %d '%s'\n",mode,a.ok,a.error,b.ok,b.error);
   CHECK(a.ok==(mode!=RETIRE_AFTER_REPLACE)&&a.ok==b.ok&&!strcmp(a.error,b.error));
   CHECK(!strcmp(a.callbacks,b.callbacks));
   CHECK(a.mapChecks==b.mapChecks&&a.certChecks==b.certChecks&&a.validChecks==b.validChecks);
   CHECK(a.steps==1&&b.steps==1&&a.cleared==(mode!=FIRST_ENTRY)&&a.cleared==b.cleared);
   if(a.ok){
    CHECK(a.serial==7&&b.serial==7&&a.receipt==8&&b.receipt==8);
    CHECK(a.status==TASK_SLEEP&&b.status==TASK_SLEEP&&a.frame==8&&b.frame==8);
   }
   printf("%s case=%d accepted=%d oldRelease=%d animation=%d task=%llu receipt=%llu guards=%u/%u\n",
    stack?"stack":"classic",mode,a.ok,a.cleared,a.steps,(unsigned long long)a.serial,(unsigned long long)a.receipt,a.ranges,b.ranges);
  }
 }
#endif
 return 0;
}
