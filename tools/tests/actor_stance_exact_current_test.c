/* Genuine normal Session/Task/Frame differential guard replay. The included
 * E20 fixture provides full GAME records and controlled source/entity/map
 * services. No opaque VM/Session object is accessed or manufactured here.
 * Deliberate writes to the provider's request and world are defensive fault
 * injection, not claims that a public delete/write API admits those writes. */
#define main ExactCurrentOriginalSemanticMain
#include "actor_stance_session_test.c"
#undef main
#include "stance_exact_build.inc"

enum { EX_TRUE, EX_FALSE, EX_SET, EX_GUARDS_READ, EX_GUARDS_SET,
 EX_NEST_RAW, EX_NEST_EXACT, EX_VALIDATE_REFUSE, EX_MAP_ACTIVE,
 EX_SLOT_ACTIVE, EX_REQUEST_ACTIVE, EX_LATE_COMMIT, EX_PUBLIC_REENTRY,
 EX_WAIT, EX_WAIT_SLOT, EX_WAIT_MAP, EX_WAIT_TIME, EX_WAIT_RETIRED, EX_SCENARIOS };
static const char*exNames[]={"read_true","read_false","setter","guards_read","guards_setter",
 "checking_raw","checking_exact","validate_refused","map_active","slot_active","request_active",
 "resource_after_commit","public_reentry","wait_read","wait_slot","wait_map","wait_time","wait_retired"};
typedef struct {int kind;uint64_t a,b,c;int result;} ExEvent;
static ExEvent exEvents[8192];static unsigned exEventsUsed,exCase,exScenario,exGuardRejects,exGuardAccepts,exWrongCalled;
static unsigned exFault,exArmed,exNested,exCancelled,exAfterRetired,exQueryCount,exEntities;
static R243StanceRequest exRequest;static int(*exCurrent)(void*);static void*exContext;
static const R243StanceRequest*exBorrowed;

static void ExEventAdd(int kind,uint64_t a,uint64_t b,uint64_t c,int result){
 CHECK(exEventsUsed<sizeof(exEvents)/sizeof(exEvents[0]));exEvents[exEventsUsed++]=(ExEvent){kind,a,b,c,result};
}
static int ExEntityValid(void*u,const GscEntityRef*e){int result=EntityValid(u,e);++exEntities;
 ExEventAdd(5,e?e->epoch:0,e?e->slot:0,e?e->generation:0,result);return result;
}
static int ExMap(uint64_t receipt){int result;
 ++certificates;
 if(!exFault&&exScenario==EX_MAP_ACTIVE&&exArmed){exFault=1;mapLive=0;}
 if(!exFault&&exScenario==EX_LATE_COMMIT&&gameReturned){exFault=1;mapLive=0;}
 if(!exFault&&exScenario==EX_PUBLIC_REENTRY&&r243StanceGameActive){char why[384]={0};exFault=1;
  CHECK(activeSession&&activeID&&!gsc_session_advance(activeSession,activeID,level.time,why,sizeof(why)));++nestedRefusals;}
 result=receipt==77&&mapLive&&cod1EntityEpoch==77&&cod1EntityReady;
 ExEventAdd(1,receipt,0,0,result);return result;
}
static int ExValidate(void*u,const GscEntityRef*e){const R243StanceHost*h=R243GameStanceHost();GscEntityRef arg=*e;int result;(void)u;++validations;
 if(exArmed&&!exFault){
  if(exScenario==EX_NEST_RAW||exScenario==EX_NEST_EXACT){unsigned before;
   exFault=1;before=exEventsUsed;
   CHECK((exScenario==EX_NEST_RAW?exCurrent(exContext):R243StanceExactCallCurrent(&exRequest,exCurrent,exContext))==0);
   CHECK(exEventsUsed==before);++exNested;
  }else if(exScenario==EX_VALIDATE_REFUSE){exFault=1;ExEventAdd(2,arg.epoch,arg.slot,arg.generation,0);return 0;
  }else if(exScenario==EX_SLOT_ACTIVE){exFault=1;++cod1EntityGeneration[MAX_CLIENTS];++cod1Actors[0].serial;
  }else if(exScenario==EX_REQUEST_ACTIVE){GscEntityRef changed=*e;exFault=1;changed.generation^=1;memcpy((void*)e,&changed,sizeof(changed));}
 }
 result=h->validate(h->user,e);ExEventAdd(2,arg.epoch,arg.slot,arg.generation,result);return result;
}
static int ExWrongCurrent(void*ctx){(void)ctx;++exWrongCalled;return 1;}
static void ExRejected(int result,unsigned events){CHECK(result==0&&exEventsUsed==events);++exGuardRejects;}
static void ExGuardProbes(const R243StanceRequest*q,int(*current)(void*),void*ctx){
 R243StanceRequest copy;size_t i;unsigned before;void*wrong=(void*)((uintptr_t)ctx+1);
 before=exEventsUsed;ExRejected(R243StanceExactCallCurrent(NULL,current,ctx),before);
 before=exEventsUsed;ExRejected(R243StanceExactCallCurrent(q,NULL,ctx),before);
 before=exEventsUsed;ExRejected(R243StanceExactCallCurrent(q,ExWrongCurrent,ctx),before);CHECK(!exWrongCalled);
 before=exEventsUsed;ExRejected(R243StanceExactCallCurrent(q,current,NULL),before);
 before=exEventsUsed;ExRejected(R243StanceExactCallCurrent(q,current,wrong),before);
 before=exEventsUsed;ExRejected(current(wrong),before);
 for(i=0;i<sizeof(copy);++i){copy=*q;((unsigned char*)&copy)[i]^=1;before=exEventsUsed;ExRejected(R243StanceExactCallCurrent(&copy,current,ctx),before);}
 copy=*q;CHECK(R243StanceExactCallCurrent(&copy,current,ctx)==1);++exGuardAccepts;
 CHECK(current(ctx)==1);++exGuardAccepts;
 CHECK(!memcmp(q,&exRequest,sizeof(*q))&&!exWrongCalled);
}
static int ExQuery(void*u,const R243StanceRequest*q,R243StanceReply*out,char*error,size_t n,int(*current)(void*),void*ctx){
 const R243StanceHost*h=R243GameStanceHost();unsigned before;(void)u;++queries;++exQueryCount;
 CHECK(q->program==expectedProgram&&q->program&&q->runtime&&q->catalog&&q->call&&q->now==level.time-1000);
 exRequest=*q;exCurrent=current;exContext=ctx;exBorrowed=q;
 lastProgram=q->program;lastRuntime=q->runtime;lastCatalog=q->catalog;lastTask=q->task;lastCall=q->call;lastNow=q->now;
 ExEventAdd(3,q->now,q->bit,q->writeMask,0);
 if(exScenario==EX_GUARDS_READ||exScenario==EX_GUARDS_SET)ExGuardProbes(q,current,ctx);
 if(exScenario>=EX_NEST_RAW&&exScenario<=EX_REQUEST_ACTIVE){
  exArmed=1;CHECK(R243StanceExactCallCurrent(q,current,ctx)==0);exArmed=0;
  CHECK(exFault);before=exEventsUsed;CHECK(!R243StanceExactCallCurrent(&exRequest,current,ctx)&&!current(ctx));
  CHECK(exEventsUsed==before);exCancelled=1;
 }
 gameAccepted=h->query(h->user,q,out,error,n,current,ctx);gameAllowed=out->allowed;gameMask=cod1Actors[0].nativeData.actor.cell0234;gameReturned=1;
 ExEventAdd(4,gameMask,(uint64_t)gameAllowed,0,gameAccepted);exBorrowed=NULL;return gameAccepted;
}
static void ExHex(const void*p,size_t n){const unsigned char*b=p;size_t i;putchar('"');for(i=0;i<n;++i)printf("%02x",b[i]);putchar('"');}
static void ExString(const char*s){const unsigned char*p=(const unsigned char*)s;putchar('"');for(;*p;++p){if(*p=='"'||*p=='\\'){putchar('\\');putchar(*p);}else if(*p<32)printf("\\u%04x",*p);else putchar(*p);}putchar('"');}
static void ExRun(unsigned scenario,int stack){
 static const char*names[]={"generic_human.atr","animation_rig_gear_trainingjump.atr","animation_rig_wire_trainingjump.atr"};
 static const char*read="main(){a=getent(\"stance_actor\",\"targetname\");if(a isstanceallowed(\"stand\")){a setorigin((1,0,0));}else{a setorigin((2,0,0));}}";
 static const char*set="main(){a=getent(\"stance_actor\",\"targetname\");a allowedstances(\"stand\",\"prone\");a setorigin((5,0,0));}";
 static const char*wait="main(){a=getent(\"stance_actor\",\"targetname\");wait 0.05;if(a isstanceallowed(\"stand\")){a setorigin((1,0,0));}}";
 GscSessionHost host={1,NULL,Read,Release,Fog};GscEntityHost entities={0};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionAnimationNamespaceSelection ns={0};R243StanceHost stance={NULL,ExValidate,ExQuery,1};GscSession*s;GscSessionSnapshot view;
 unsigned char*raw[3]={0};uint64_t id=0;unsigned i,before;int sessionOK,isSet=scenario==EX_SET||scenario==EX_GUARDS_SET||scenario==EX_LATE_COMMIT||scenario==EX_PUBLIC_REENTRY;
 int positive=scenario<=EX_GUARDS_SET||scenario==EX_WAIT;unsigned mask=scenario==EX_FALSE?2:1,finalMask=isSet&&positive?5:scenario==EX_LATE_COMMIT?5:mask;
 cod1ActorRecord_t expectedActor;cod1SentientRecord_t expectedSentient;gentity_t expectedEntity,semanticEntity;char error[512]={0};
 World(mask);expectedActor=cod1Actors[0];expectedSentient=cod1Sentients[0];expectedEntity=g_entities[MAX_CLIENTS];exScenario=scenario;exEventsUsed=exGuardRejects=exGuardAccepts=exWrongCalled=exEntities=0;
 exFault=exArmed=exNested=exCancelled=exAfterRetired=exQueryCount=0;exCurrent=NULL;exContext=NULL;exBorrowed=NULL;memset(&exRequest,0,sizeof(exRequest));
 script=scenario>=EX_WAIT?wait:isSet?set:read;
 entities.lookup=Lookup;entities.setorigin=SetOrigin;entities.validate=ExEntityValid;controls.setorigin=SetOrigin;
 for(i=0;i<3;++i){raw[i]=Load(names[i],&ns.catalogs[i].atr_size);ns.catalogs[i].atr_bytes=raw[i];}ns.map_certificate.receipt=77;ns.map_certificate.current=ExMap;
 s=FixtureCreate(&host,&entities,&access,&controls,error,sizeof(error));CHECK(s);activeSession=s;
 CHECK(gsc_session_select_r211_animation_namespace(s,&ns,error,sizeof(error)));for(i=0;i<3;++i){free(raw[i]);raw[i]=NULL;}
 CHECK(gsc_session_select_r243_stance(s,&stance,error,sizeof(error)));
 CHECK(gsc_session_prepare_program(s,"stance_session.gsc",1,&id,error,sizeof(error)));activeID=id;expectedProgram=gsc_session_prepared_program_identity(s,id);CHECK(expectedProgram);
 CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));if(stack)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 sessionOK=gsc_session_start(s,id,level.time,error,sizeof(error));
 if(scenario>=EX_WAIT){CHECK(sessionOK&&gsc_session_snapshot(s,&view)&&view.state==GSC_SESSION_RUNNING&&!queries&&!markers);
  if(scenario==EX_WAIT_SLOT){++cod1EntityGeneration[MAX_CLIENTS];++cod1Actors[0].serial;exFault=1;}
  if(scenario==EX_WAIT_MAP){mapLive=0;exFault=1;}
  if(scenario==EX_WAIT_RETIRED){cod1Actors[0].alive=0;exFault=1;}
  level.time=scenario==EX_WAIT_TIME?999:1050;if(scenario==EX_WAIT_TIME)exFault=1;
  sessionOK=gsc_session_advance(s,id,level.time,error,sizeof(error));
 }
 CHECK(gsc_session_snapshot(s,&view)&&view.session_id==id&&!r243StanceGameActive);
 if(positive){CHECK(sessionOK&&view.state==GSC_SESSION_COMPLETED&&!view.error[0]&&view.active_threads==0);
  CHECK(queries==1&&markers==1&&marker==(isSet?5:scenario==EX_FALSE?2:1)&&gameAccepted==1&&gameAllowed==(scenario==EX_FALSE?0:1));
 }else{CHECK(!sessionOK&&view.state==GSC_SESSION_FAILED&&view.error[0]&&view.active_threads==0&&!markers&&marker==-1&&exFault);
  if(scenario<EX_WAIT){CHECK(queries==1&&gameAccepted==(scenario==EX_LATE_COMMIT?1:0)&&gameAllowed==(scenario==EX_LATE_COMMIT?1:2));}
  else CHECK(!queries&&gameAccepted==-1);
 }
 if(scenario==EX_SLOT_ACTIVE||scenario==EX_WAIT_SLOT)++expectedActor.serial;
 if(scenario==EX_WAIT_RETIRED)expectedActor.alive=0;
 expectedActor.nativeData.actor.cell0234=finalMask;if(positive)expectedEntity.r.currentOrigin[0]=(float)marker;
 CHECK(!memcmp(&expectedActor,&cod1Actors[0],sizeof(expectedActor))&&!memcmp(&expectedSentient,&cod1Sentients[0],sizeof(expectedSentient))&&!memcmp(&expectedEntity,&g_entities[MAX_CLIENTS],sizeof(expectedEntity)));
 CHECK(gameMask==finalMask&&cod1Actors[0].nativeData.actor.cell0234==finalMask);
 CHECK(exNested==((scenario==EX_NEST_RAW||scenario==EX_NEST_EXACT)?1u:0u));
 CHECK(nestedRefusals==(scenario==EX_PUBLIC_REENTRY?1u:0u));
 CHECK(exGuardRejects==((scenario==EX_GUARDS_READ||scenario==EX_GUARDS_SET)?6+sizeof(R243StanceRequest):0));
 CHECK(exGuardAccepts==((scenario==EX_GUARDS_READ||scenario==EX_GUARDS_SET)?2u:0u));
 if(exCurrent){before=exEventsUsed;CHECK(!R243StanceExactCallCurrent(&exRequest,exCurrent,exContext)&&!exCurrent(exContext));CHECK(exEventsUsed==before);exAfterRetired=1;}
 /* Do not keep/dereference a provider's borrowed stack request after return. */
 CHECK(!exBorrowed);CHECK(gsc_session_destroy(s,error,sizeof(error)));activeSession=NULL;activeID=0;
 CHECK(!memcmp(&expectedActor,&cod1Actors[0],sizeof(expectedActor))&&!memcmp(&expectedSentient,&cod1Sentients[0],sizeof(expectedSentient))&&!memcmp(&expectedEntity,&g_entities[MAX_CLIENTS],sizeof(expectedEntity))&&!r243StanceGameActive);
 /* World initializes exactly one entity pointer: targetname. Retain all raw
  * bytes; normalize only that pointer in a second cross-process representation.
  * The raw whole-entity oracle above still includes its exact original value. */
 CHECK(!strcmp(g_entities[MAX_CLIENTS].targetname,"stance_actor"));semanticEntity=g_entities[MAX_CLIENTS];semanticEntity.targetname=NULL;
 printf("STANCE_EXACT_CASE {\"case\":%u,\"scenario\":\"%s\",\"stack\":%s,\"session_ok\":%s,\"state\":\"%s\",\"session_id\":%" PRIu64 ",\"public_program\":%" PRIu64 ",\"query_now\":%d,\"queries\":%u,\"markers\":%u,\"marker\":%d,\"final_mask\":%u,\"game_accepted\":%d,\"game_allowed\":%d,\"game_mask\":%u,\"fault\":%u,\"nested\":%u,\"cancelled_observed\":%u,\"busy_refusals\":%u,\"retired_checks\":%u,\"guard_rejects\":%u,\"guard_accepts\":%u,\"wrong_callback_calls\":%u,\"validations\":%u,\"certificates\":%u,\"entity_validations\":%u,\"program\":%" PRIu64 ",\"runtime\":%" PRIu64 ",\"catalog\":%" PRIu64 ",\"task\":%" PRIu64 ",\"call\":%" PRIu64 ",\"error\":",exCase,exNames[scenario],stack?"true":"false",sessionOK?"true":"false",positive?"completed":"failed",id,expectedProgram,lastNow,queries,markers,marker,finalMask,gameAccepted,gameAllowed,gameMask,exFault,exNested,exCancelled,nestedRefusals,exAfterRetired,exGuardRejects,exGuardAccepts,exWrongCalled,validations,certificates,exEntities,lastProgram,lastRuntime,lastCatalog,lastTask,lastCall);
 ExString(view.error);printf(",\"request_hex\":");ExHex(&exRequest,sizeof(exRequest));printf(",\"actor_hex\":");ExHex(&cod1Actors[0],sizeof(cod1Actors[0]));printf(",\"sentient_hex\":");ExHex(&cod1Sentients[0],sizeof(cod1Sentients[0]));printf(",\"entity_hex\":");ExHex(&g_entities[MAX_CLIENTS],sizeof(g_entities[MAX_CLIENTS]));printf(",\"entity_semantic_hex\":");ExHex(&semanticEntity,sizeof(semanticEntity));printf(",\"events\":[");
 for(i=0;i<exEventsUsed;++i){const ExEvent*e=exEvents+i;printf("%s[%d,%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%d]",i?",":"",e->kind,e->a,e->b,e->c,e->result);}puts("]}");++exCase;
}
int main(int argc,char**argv){int stack;unsigned scenario;(void)argv;if(argc!=1)return 2;
 for(stack=0;stack<2;++stack)for(scenario=0;scenario<EX_SCENARIOS;++scenario)ExRun(scenario,stack);
 printf("STANCE_EXACT_RESULT {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"request_bytes\":%u,\"actor_bytes\":%u,\"sentient_bytes\":%u,\"entity_bytes\":%u,\"entity_targetname_offset\":%u,\"pointer_bytes\":%u,\"normal_session\":true,\"actual_authorities\":true,\"full_actor_equality\":true,\"full_sentient_equality\":true,\"full_entity_equality\":true}\n",STANCE_EXACT_CONFIGURATION,STANCE_EXACT_BUILD_ID,exCase,(unsigned)sizeof(R243StanceRequest),(unsigned)sizeof(cod1ActorRecord_t),(unsigned)sizeof(cod1SentientRecord_t),(unsigned)sizeof(gentity_t),(unsigned)offsetof(gentity_t,targetname),(unsigned)sizeof(g_entities[0].targetname));
 puts("PASS actor stance ExactCurrent");return 0;}
