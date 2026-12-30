/* Actual public Session load/start/notify/advance and both production VM
 * executors with real GAME row/router/fences. Model/metadata/map phase and
 * validator faults are authored; no native bootstrap/world collision claim. */
#define C1_FACTORY_REAL_SESSION 1
#define main unused_factory_main
#include "factory_frame_test.c"
#undef main
#undef gsc_session_snapshot
#undef gsc_session_clock_r50
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t id,uint64_t receipt,const void*scope,char*err,size_t cap){(void)s;(void)id;(void)receipt;(void)scope;(void)err;(void)cap;check(0,"unrelated Actor cohort must never execute");return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t id,uint64_t receipt,const void*scope){(void)s;(void)id;(void)receipt;(void)scope;check(0,"unrelated Actor cohort must never validate");return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t id,uint64_t receipt,const void*scope,int ok){(void)s;(void)id;(void)receipt;(void)scope;(void)ok;check(0,"unrelated Actor cohort must never finish");return 0;}
static const char*notifySource;
static int notifyArmed,notifyMode,notifyCalls,notifyOutputs,notifyReentry,notifyBuckets;
static uint64_t notifyGeneration;
static int note_advance(int now){if(!notifyBuckets)return gsc_session_advance(realSession,gscTestId,now,error,sizeof(error));return gsc_session_r237_frame_begin(realSession,gscTestId,now,&notifyGeneration,error,sizeof(error))&&gsc_session_r237_run_current_bucket(realSession,gscTestId,notifyGeneration,error,sizeof(error))&&gsc_session_r237_advance_exclusive(realSession,gscTestId,notifyGeneration,error,sizeof(error));}
static GscEntityRef notifyOwner;
static int note_live(void*u,const GscEntityRef*ref){int mode;(void)u;
 if(notifyArmed){GscTurretFactoryRow*r=gscFactoryTurrets;mode=notifyMode;notifyArmed=0;notifyCalls++;
  check(r->due==1050&&r->record.state==2&&!(r->record.flags&0x48)&&!r->record.previousTarget&&r->record.soundMsec==50,"native scheduling/silent-sound/idle prefix visible during real Session validation before state0");
  switch(mode){case 1:return 0;case 2:slotGeneration[MAX_CLIENTS]++;g_entities[MAX_CLIENTS].health=777;break;
   case 3:r->serial++;break;case 4:r->controls[0]=77;break;case 5:GscItemMapBindingCancel();break;
   case 6:gscTestStopRequested=1;break;case 7:gscTestId++;break;case 8:level.time++;break;
   case 9:mapCurrent=0;break;case 10:notifyReentry=gsc_session_unload(realSession,gscTestId,error,sizeof(error));break;
   case 11:{int woken;notifyReentry=gsc_session_notify_entity(realSession,gscTestId,ref,"turretstatechange",&woken,error,sizeof(error));break;}
   case 12:fixtureDObjFree=1;G_FreeEntity(g_entities+MAX_CLIENTS);fixtureDObjFree=0;break;
   case 13:gscFactoryTurrets[1].present=1;break;
   case 14:strcpy(gscSoundIndices[253],"changed_during_validation");break;
   case 15:ownerFault=102;break;
   case 16:gscTestItem.operation_id++;break;
  }
 }
 return G_Cod1EntitySameAllocation(ref);
}
static int note_lookup(void*u,const char*name,const char*field,GscEntityRef*out,int*found,char*err,size_t cap){(void)u;(void)err;(void)cap;*found=!strcmp(field,"targetname")&&(!strcmp(name,"gun")||!strcmp(name,"other"));if(*found){*out=notifyOwner;if(!strcmp(name,"other"))out->slot++;}return 1;}
static int note_record(void*u,const GscEntityRef*ref,const float xyz[3],char*err,size_t cap){(void)u;(void)err;(void)cap;check(note_live(NULL,ref)&&xyz[0]==7,"real resumed script output");notifyOutputs++;return 1;}
static int note_read(void*u,const char*name,GscSessionSource*out,char*err,size_t cap){(void)u;(void)err;(void)cap;check(!strcmp(name,"diagnostic/state.gsc"),"one authored original-syntax module");out->data=notifySource;out->size=strlen(notifySource);out->token=(void*)notifySource;return 1;}
static void note_release(void*u,const GscSessionSource*src){(void)u;check(src->data==notifySource&&src->token==notifySource,"source lease returned");}
static int note_fog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)u;(void)id;(void)now;(void)v;check(0,"no fog callback requested");return 0;}
static int note_query(void*u,uint64_t id,int now,GscNativeQuery*q,char*err,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)err;(void)cap;check(0,"no scalar capability requested");return 0;}
static int note_player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*err,size_t cap,int(*current)(void*),void*ctx){(void)u;(void)q;(void)out;(void)err;(void)cap;(void)current;(void)ctx;check(0,"no Actor/player capability requested");return 0;}
static int note_gate(void*u,uint64_t id,int now,int kind,int phase,int*out,char*err,size_t cap){(void)u;(void)id;(void)now;(void)kind;(void)phase;(void)out;(void)err;(void)cap;check(0,"unrequested console gate");return 0;}
static int note_emit(void*u,uint64_t id,int now,const GscConsoleEvent*v,char*err,size_t cap){(void)u;(void)id;(void)now;(void)v;(void)err;(void)cap;check(0,"unrequested console output");return 0;}
static int note_draw(void*u,uint64_t id,int now,GscRandomFloatRequest*q,char*err,size_t cap){(void)u;(void)id;(void)now;(void)q;(void)err;(void)cap;check(0,"unrequested RNG");return 0;}
#include "state_session_constructor.inc"
static void note_setup(const char*source,int stack){GscTurretFactoryRow*r;uint64_t id;
 realSession=NULL;notifyArmed=notifyMode=notifyCalls=notifyOutputs=0;notifyReentry=-1;
 pose_setup(0);gscFactoryTurretBusy=0;fixture_entity_phase(1000,1);r=gscFactoryTurrets;
 r->handler=12;r->record.flags=0x48;r->record.previousTarget=71;r->record.state=2;r->record.soundMsec=100;r->record.loopSound=r->record.stopSound=0;
 firstThinkMode=poseCalls=traceCalls=0;notifyOwner=r->owner;
 g_entities[MAX_CLIENTS+1].inuse=1;g_entities[MAX_CLIENTS+1].s.number=MAX_CLIENTS+1;
 notifySource=source;realSession=note_create();check(realSession!=NULL,"public Session factory");
 {GscPlayerNativeHost p={NULL,note_player};check(gsc_session_select_r198_execution(realSession,&p,error,sizeof(error)),"public endon execution selection");}
 if(notifyBuckets)check(gsc_session_select_r237_frame_buckets(realSession,error,sizeof(error)),error);
 check(gsc_session_load(realSession,"diagnostic/state.gsc",1,&id,error,sizeof(error)),error);
 if(stack)check(gsc_session_select_stack_vm(realSession,id,error,sizeof(error)),error);
 check(gsc_session_start(realSession,id,900,error,sizeof(error)),error);
 gscTestId=id;check(note_advance(1000),error);
 gscTestSession=realSession;gscTestId=id;r->session=realSession;r->sessionId=id;
 gscTestItem.session=realSession;gscTestItem.id=id;gscMapItems.session=realSession;gscMapItems.id=id;gscItemMapBinding.session=realSession;gscItemMapBinding.id=id;
 check(GscTurretFactoryBody(r),"actual row body with authored map resource owner and real Session");
}
static void note_close(void){notifyArmed=0;check(gsc_session_destroy(realSession,error,sizeof(error)),"real Session cleanup/reap");realSession=NULL;cases++;}
static const char*waiter="main(){e=getent(\"gun\",\"targetname\");e waittill(\"turretstatechange\");e setorigin((7,0,0));wait 100;}";
int main(void){int stack,k,before;GscSessionSnapshot snap;GscTurretFactoryRow row;
 for(stack=0;stack<2;stack++){
  note_setup(waiter,stack);notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);
  check(!fixtureFatal&&notifyCalls==1&&!notifyOutputs&&gscFactoryTurrets[0].record.state==0&&gscFactoryTurrets[0].frameResult==1,"real notify wakes without running continuation; state0 follows successful delivery");
  before=notifyCalls;row=gscFactoryTurrets[0];G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!memcmp(&row,gscFactoryTurrets,sizeof(row))&&notifyCalls==before,"same frame stamp prevents repeat delivery");
  check(gsc_session_advance(realSession,gscTestId,1000,error,sizeof(error))&&notifyOutputs==1,"next VM turn executes actual waiter once");note_close();
  note_setup("main(){wait 100;}",stack);notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!fixtureFatal&&notifyCalls==1&&!gscFactoryTurrets[0].record.state,"zero listeners is successful real delivery");note_close();
  note_setup("main(){e=getent(\"gun\",\"targetname\");e endon(\"turretstatechange\");wait 100;}",stack);notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);
  check(!fixtureFatal&&!gscFactoryTurrets[0].record.state&&gsc_session_snapshot(realSession,&snap)&&snap.state==GSC_SESSION_RUNNING&&!snap.active_threads,"own endon cancels last task but public Session completion is deferred, no false running promotion");
  check(gsc_session_advance(realSession,gscTestId,1000,error,sizeof(error))&&gsc_session_snapshot(realSession,&snap)&&snap.state==GSC_SESSION_COMPLETED,"actual later VM boundary completes Session");
  fixture_entity_phase(1050,2);row=gscFactoryTurrets[0];G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(fixtureFatal&&!memcmp(&row,gscFactoryTurrets,sizeof(row)),"completed Session cannot reacquire entity execution or advance row");note_close();
  note_setup("main(){e=getent(\"gun\",\"targetname\");level thread watching();e endon(\"turretstatechange\");wait 100;}watching(){e=getent(\"gun\",\"targetname\");e waittill(\"turretstatechange\");e setorigin((7,0,0));wait 100;}",stack);notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!fixtureFatal&&!notifyOutputs&&!gscFactoryTurrets[0].record.state,"endon retires subscriber before remaining wait delivery");check(gsc_session_advance(realSession,gscTestId,1000,error,sizeof(error))&&notifyOutputs==1,"remaining entity waiter resumes in actual VM");note_close();
  note_setup("main(){e=getent(\"other\",\"targetname\");e waittill(\"turretstatechange\");e setorigin((7,0,0));}",stack);notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!fixtureFatal&&!gscFactoryTurrets[0].record.state,"distinct owner not retargeted");check(gsc_session_advance(realSession,gscTestId,1000,error,sizeof(error))&&!notifyOutputs,"unrelated entity waiter remains asleep");note_close();
  note_setup(waiter,stack);gscFactoryTurrets[0].record.soundMsec=50;gscFactoryTurrets[0].record.stopSound=14;row=gscFactoryTurrets[0];notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(fixtureFatal&&!notifyCalls&&gscFactoryTurrets[0].due==row.due&&!memcmp(&row.record,&gscFactoryTurrets[0].record,sizeof(row.record)),"native audio effect HOLD precedes unsupported sound and state delivery");note_close();
  for(k=1;k<=16;k++){
   note_setup(waiter,stack);notifyMode=k;notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);
   check(fixtureFatal&&notifyCalls==1&&!notifyOutputs,"changed validation/owner/row/clock/Session is owned refusal, never donor think or continuation");
   if(k!=12)check(gscFactoryTurrets[0].record.state==2&&gscFactoryTurrets[0].due==1050&&!(gscFactoryTurrets[0].record.flags&0x48)&&!gscFactoryTurrets[0].record.previousTarget,"failure retains committed native prefix and refuses stale final state0");
   if(k==2)check(g_entities[MAX_CLIENTS].health==777,"reused entity body not overwritten");
   if(k==10||k==11)check(notifyReentry==0&&gsc_session_snapshot(realSession,&snap)&&snap.state==GSC_SESSION_FAILED,"actual Session reentry fails/retire rather than granting running execution");
   if(k==4)check(gscFactoryTurrets[0].controls[0]==77,"changed row not overwritten");
   if(k==15)check(gsc_session_advance(realSession,gscTestId,1000,error,sizeof(error))&&notifyOutputs==1,"successful delivery retained when later currentness check refuses final state store");
   note_close();
  }
  notifyBuckets=1;note_setup(waiter,stack);notifyArmed=1;G_RunFrameEntity(MAX_CLIENTS,g_entities+MAX_CLIENTS);check(!fixtureFatal&&notifyCalls==1&&!notifyOutputs&&!gscFactoryTurrets[0].record.state,"real notification after actual current/exclusive VM phases queues without nested execution");check(note_advance(1050)&&notifyOutputs==1,"post-VM event delivered by real next R237 frame, no lost old bucket");note_close();notifyBuckets=0;
 }
 printf("STATE_NOTIFY_RESULT cases=%d passed executors=2 genuine_GAME=0 actual_Session=1\n",cases);return 0;
}
