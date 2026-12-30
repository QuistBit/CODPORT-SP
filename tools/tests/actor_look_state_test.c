/* Production Generic transaction/Core -> actual LookApply + MSVC x86 kernel.
 * Full original 2078-ordinal topology. E15 controller/current/resource leaves
 * remain explicit fixtures. Outer Look Invoke/VM/Session/pose are not executed.
 * Logical names, initialized prefix and every notify byte are owned; unused
 * name allocation tails are deliberately never read by this oracle. */
#include <stdint.h>
#include <inttypes.h>
typedef struct {uint64_t validations,validationRows,transactions,accepted;} LookCounters;
static LookCounters lookCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define LCOUNT(field,n) ((void)0)
#else
#define LCOUNT(field,n) (lookCounts.field+=(uint64_t)(n))
#endif
#include "look_setanim_fixture.inc"
#define memcpy SACopy
#include "../../src/game/bg_cod1_actor_look14.h"
#include "look_functions.inc"
#undef memcpy
#include "look_build.inc"
typedef struct {C1GARecord header;c1atl14Node_t nodes[C1GA_COUNT];C1GANotifyState notify;
 C1GANameEntry prefix[2];char names[C1GA_COUNT][64];cod1ActorRecord_t actor;cod1SentientRecord_t sentient;gentity_t entity;} LookSnapshot;
static LookSnapshot lookBefore[32];static unsigned lookCases,lookObserve=1,lookCallback,lookInject,lookFault,lookFired;
static GscActorLookRequest*lookBorrowed;
enum {LF_REQUEST=1,LF_ACTOR,LF_ENTITY,LF_LEASE,LF_REVISION,LF_RESET,LF_REFUSE,LF_MAP};
static int LookCurrent(void*ctx){unsigned actor=*(unsigned*)ctx;LCOUNT(transactions,0);SACOUNT(callbacks,1);
 if(lookObserve){++lookCallback;
  if(lookCallback==2){CHECK(cod1NativeAnimEnabled==1&&cod1GenericOperation.stage&&cod1GenericOperation.stage!=cod1GenericActors[actor].nodes);
   CHECK(cod1GenericOperation.commandGuard&&!cod1GenericOperation.commandGuard->direct);}
  if(lookCallback==lookInject){lookFired=1;switch(lookFault){
   case LF_REQUEST:lookBorrowed->scalar_bits[0]^=1;break;
   case LF_ACTOR:cod1Actors[actor].defaults.lifeWords[0]^=1;break;
   case LF_ENTITY:++g_entities[cod1Actors[actor].owner.slot].health;break;
   case LF_LEASE:++cod1EntityGeneration[cod1Actors[actor].owner.slot];break;
   case LF_REVISION:++cod1GenericActors[actor].revision;break;
   case LF_RESET:ActorGenericReset();break;
   case LF_REFUSE:return 0;
   case LF_MAP:mapAuthority=0;break;
  }}
 }return 1;
}
static int LookInvoke(unsigned actor,float a,float b,float blend){C1ALMutation m;GscActorLookRequest borrowed;int ok;memset(&m,0,sizeof(m));
 m.q.entity=cod1Actors[actor].owner;m.q.runtime_identity=71;m.q.catalog_identity=73;m.q.now_ms=level.time;
 m.q.precision_bits=53;m.q.method=GSC_ACTOR_LOOK_YAW_LIMITS;
 memcpy(m.q.scalar_bits,&a,4);memcpy(m.q.scalar_bits+1,&b,4);memcpy(m.q.scalar_bits+2,&blend,4);
 borrowed=m.q;if(lookObserve){lookCallback=0;lookBorrowed=&borrowed;}
 LCOUNT(transactions,1);ok=ActorGenericTransaction(&m.q.entity,71,73,level.time,&borrowed,sizeof(borrowed),saError,sizeof(saError),LookCurrent,&actor,ActorLookApply,&m);if(ok)LCOUNT(accepted,1);
 if(lookObserve)lookBorrowed=NULL;return ok;
}
static void LookSave(unsigned actor){LookSnapshot*s=lookBefore+actor;const C1GARecord*r=cod1GenericActors+actor;unsigned n;
 CHECK(r->notify->nameCount<=2);s->header=*r;memcpy(s->nodes,r->nodes,sizeof(s->nodes));s->notify=*r->notify;
 memcpy(s->prefix,r->names,r->notify->nameCount*sizeof(*r->names));for(n=0;n<C1GA_COUNT;++n)memcpy(s->names[n],ActorGenericName(r,n),64);
 s->actor=cod1Actors[actor];s->sentient=cod1Sentients[actor];s->entity=g_entities[cod1Actors[actor].owner.slot];
}
static void LookMatch(unsigned actor,uint64_t revisionDelta,const uint32_t expected[16]){LookSnapshot*s=lookBefore+actor;C1GARecord now=cod1GenericActors[actor],prior=s->header;unsigned n;
 CHECK(now.revision==prior.revision+revisionDelta);
 CHECK(!memcmp(now.lookCells,expected,64)&&!memcmp(now.nodes,s->nodes,sizeof(s->nodes))&&!memcmp(now.notify,&s->notify,sizeof(s->notify)));
 CHECK(!memcmp(now.names,s->prefix,now.notify->nameCount*sizeof(*now.names)));
 for(n=0;n<C1GA_COUNT;++n)CHECK(!memcmp(ActorGenericName(&now,n),s->names[n],64));
 now.nodes=prior.nodes=NULL;now.notify=prior.notify=NULL;now.names=prior.names=NULL;now.revision=prior.revision=0;
 memset(now.lookCells,0,64);memset(prior.lookCells,0,64);CHECK(!memcmp(&now,&prior,sizeof(now)));
 CHECK(!memcmp(&cod1Actors[actor],&s->actor,sizeof(s->actor))&&!memcmp(&cod1Sentients[actor],&s->sentient,sizeof(s->sentient))&&!memcmp(g_entities+s->actor.owner.slot,&s->entity,sizeof(s->entity)));
}
static void LookRefused(unsigned actor,uint64_t externalRevisionDelta){LookSnapshot*s=lookBefore+actor;C1GARecord*r=cod1GenericActors+actor,expected=s->header;unsigned n;
 expected.revision+=externalRevisionDelta;CHECK(!memcmp(r,&expected,sizeof(expected)));
 CHECK(!memcmp(r->nodes,s->nodes,sizeof(s->nodes))&&!memcmp(r->notify,&s->notify,sizeof(s->notify))&&!memcmp(r->names,s->prefix,r->notify->nameCount*sizeof(*r->names)));
 for(n=0;n<C1GA_COUNT;++n)CHECK(!memcmp(ActorGenericName(r,n),s->names[n],64));
 CHECK(!memcmp(cod1Actors+actor,&s->actor,sizeof(s->actor))&&!memcmp(cod1Sentients+actor,&s->sentient,sizeof(s->sentient))&&!memcmp(g_entities+s->actor.owner.slot,&s->entity,sizeof(s->entity)));
}
static void LookWorld(unsigned actors){unsigned i;saObserve=traceEnabled=0;SAWorld(actors,0);lookInject=lookFault=lookFired=0;lookObserve=1;
 for(i=0;i<actors;++i){memset(cod1GenericActors[i].lookCells,0,64);SARegister(i,saTargets[0]);SARegister(i,saTargets[1]);
  CHECK(ActorXAnimAcquire(cod1GenericActors+i));CHECK(cod1NativeAnimEnabled==1&&cod1GenericActors[i].tick==level.time);}
}
static void LookCase(const char*name,int accepted){CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.command&&!cod1GenericOperation.commandGuard&&!cod1GenericOperation.stage&&!lookBorrowed);
 printf("LOOK_STATE_CASE {\"case\":%u,\"name\":\"%s\",\"accepted\":%s,\"callbacks\":%u,\"fault_fired\":%u}\n",lookCases++,name,accepted?"true":"false",lookCallback,lookFired);
}
static int LookKernelFP(void){unsigned char saved[108];unsigned short originalCW,hostileCW,observedCW;uint32_t originalMX,hostileMX,observedMX,expected[16]={0};unsigned mode;int passed=1;
 c1al14State_t state; c1al14Result_t result;memset(&state,0,sizeof(state));expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;
 __asm fnstcw originalCW
 __asm stmxcsr originalMX
 __asm fnsave saved
 /* All exception masks remain enabled. DAZ/FTZ and reserved MXCSR bits are
  * inherited from the working caller environment, never guessed. No CHECK
  * or early return may bypass restoration of the original environment. */
 for(mode=0;mode<4;++mode){int ok;hostileCW=(unsigned short)((originalCW|0x003f)&~0x0c00);hostileCW|=(unsigned short)(mode<<10);
  hostileMX=(originalMX&~UINT32_C(0x603f))|UINT32_C(0x1f84)|(mode<<13);
  __asm fldcw hostileCW
  __asm ldmxcsr hostileMX
  ok=C1AL14_Limits(&state,30,60,0,1000,&result);
  __asm fnstcw observedCW
  __asm stmxcsr observedMX
  if(ok!=1||observedCW!=hostileCW||observedMX!=hostileMX||result.count||memcmp(&result.state,expected,64))passed=0;
 }
 __asm ldmxcsr originalMX
 __asm frstor saved
 return passed;
}
static void LookFunctional(void){uint32_t expected[16];unsigned fault,callback,i;uint64_t imports;C1GARecord*row;
 LookWorld(1);LookSave(0);memset(expected,0,64);expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;
 CHECK(LookInvoke(0,30,60,0));LookMatch(0,1,expected);LookCase("literal_zero_blend",1);
 LookWorld(1);LookSave(0);memset(expected,0,64);expected[8]=0x42000000;expected[9]=0x42800000;expected[13]=1250;expected[14]=0x3e03126f;expected[15]=0x3e83126f;
 CHECK(LookInvoke(0,32,64,.25f));LookMatch(0,1,expected);LookCase("literal_power_two_blend",1);
 LookSave(0);CHECK(LookInvoke(0,32,64,.5f));LookMatch(0,1,expected);LookCase("unchanged_limits_keep_all64",1);
 for(i=0;i<2;++i){float invalid;uint32_t bits=i?0x80000000u:0x7fc00001u;LookWorld(1);LookSave(0);memcpy(&invalid,&bits,4);
  CHECK(!LookInvoke(0,invalid,60,0));LookRefused(0,0);LookCase(i?"negative_zero_refused":"nan_refused",0);}
 for(callback=1;callback<=2;++callback)for(fault=1;fault<=LF_MAP;++fault){int accepted;char name[48];LookWorld(1);LookSave(0);lookInject=callback;lookFault=fault;
  accepted=LookInvoke(0,30,60,0);CHECK(lookFired);CHECK(accepted==(fault==LF_REVISION&&callback==1));
  if(fault==LF_RESET)CHECK(!cod1GenericActors[0].used&&!cod1GenericActors[0].nodes&&!cod1GenericActors[0].notify&&!cod1GenericActors[0].names);
  else{LookSnapshot*s=lookBefore;row=cod1GenericActors;
   if(fault==LF_ACTOR)s->actor.defaults.lifeWords[0]^=1;if(fault==LF_ENTITY)++s->entity.health;
   if(accepted){memset(expected,0,64);expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;LookMatch(0,2,expected);}
   else LookRefused(0,fault==LF_REVISION?1:0);
  }
  sprintf(name,"callback%u_fault%u",callback,fault);LookCase(name,accepted);
 }
 LookWorld(1);row=cod1GenericActors;imports=saCounts.imports;CHECK(LookInvoke(0,30,60,0));CHECK(saCounts.imports==imports&&cod1ActorXAnim[0].importedRevision!=row->revision);
 CHECK(ActorXAnimAcquire(row)&&cod1ActorXAnim[0].importedRevision==row->revision);
#ifndef ACTOR_FLOAT_QUERY_TIMING
 CHECK(saCounts.imports==imports+1);
#endif
 LookCase("explicit_followup_import",1);
 LookWorld(32);for(i=0;i<32;++i)LookSave(i);for(i=0;i<32;++i)CHECK(LookInvoke(i,30,60,0));
 memset(expected,0,64);expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;for(i=0;i<32;++i)LookMatch(i,1,expected);LookCase("all32_owners",1);
 CHECK(LookKernelFP());lookCallback=lookFired=0;LookCase("direct_kernel_fp_control",1);
 puts("LOOK_STATE_FP {\"cases\":4,\"rounding_modes\":4,\"cw_preserved\":true,\"mxcsr_preserved\":true,\"raw_output\":true,\"scope\":\"direct_kernel_only\"}");
}
static void LookPrintCounters(const SACounters*c,const LookCounters*l){
 printf("LOOK_STATE_COUNTERS {\"allocations\":%" PRIu64 ",\"allocated_bytes\":%" PRIu64 ",\"frees\":%" PRIu64 ",\"copy_calls\":%" PRIu64 ",\"copy_bytes\":%" PRIu64 ",\"clones\":%" PRIu64 ",\"clone_bytes\":%" PRIu64 ",\"pool_hits\":%" PRIu64 ",\"pool_misses\":%" PRIu64 ",\"imports\":%" PRIu64 ",\"import_rows\":%" PRIu64 ",\"dense_validation_calls\":%" PRIu64 ",\"dense_validation_rows\":%" PRIu64 ",\"callbacks\":%" PRIu64 ",\"transactions\":%" PRIu64 ",\"accepted\":%" PRIu64 ",\"journal_stages\":%" PRIu64 ",\"ordinary_commits\":%" PRIu64 ",\"specialized_commits\":%" PRIu64 "}\n",c->allocations,c->allocatedBytes,c->frees,c->copies,c->copiedBytes,c->clones,c->cloneBytes,c->poolHits,c->poolMisses,c->imports,c->importRows,l->validations,l->validationRows,c->callbacks,l->transactions,l->accepted,c->stages,c->ordinaryCommits,c->specializedCommits);
}
static int LookBenchmark(unsigned queries,unsigned actors){unsigned i;uint64_t accepted=0,checksum=0,imports,rows;SACounters work;LookCounters lc;int(*volatile invoke)(unsigned,float,float,float)=LookInvoke;
 LookWorld(actors);for(i=0;i<actors;++i){CHECK(LookInvoke(i,90,90,0));CHECK(ActorXAnimAcquire(cod1GenericActors+i));LookSave(i);}
 lookObserve=traceEnabled=saObserve=0;memset(&saCounts,0,sizeof(saCounts));memset(&lookCounts,0,sizeof(lookCounts));
 for(i=0;i<queries;++i){unsigned actor=i%actors,turn=i/actors;accepted+=invoke(actor,turn&1?60:30,turn&1?30:60,0)==1;checksum+=(uint64_t)cod1GenericActors[actor].lookCells[8]*(actor+1);}
 work=saCounts;lc=lookCounts;CHECK(accepted==queries);
 for(i=0;i<actors;++i){unsigned turns=queries/actors+(i<queries%actors);uint32_t expected[16];memcpy(expected,lookBefore[i].header.lookCells,64);
  if(turns){expected[8]=(turns-1)&1?0x42700000:0x41f00000;expected[9]=(turns-1)&1?0x41f00000:0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;LookMatch(i,turns,expected);}
  CHECK(cod1ActorXAnim[i].importedRevision!=cod1GenericActors[i].revision);
 }
 imports=saCounts.imports;rows=saCounts.importRows;for(i=0;i<actors;++i)CHECK(ActorXAnimAcquire(cod1GenericActors+i)&&cod1ActorXAnim[i].importedRevision==cod1GenericActors[i].revision);
 printf("LOOK_STATE_BENCHMARK {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"queries\":%u,\"actors\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 ",\"native\":true,\"ready\":0,\"ordinals\":2078,\"semantic_names\":2078}\n",LOOK_CONFIGURATION,LOOK_BUILD_ID,queries,actors,accepted,checksum);LookPrintCounters(&work,&lc);
 printf("LOOK_STATE_RECONCILE {\"actors\":%u,\"imports\":%" PRIu64 ",\"rows\":%" PRIu64 ",\"revision_current\":true}\n",actors,saCounts.imports-imports,saCounts.importRows-rows);return 0;
}
int main(int argc,char**argv){unsigned queries=0,actors=0,i;int result=0;
 if(argc!=1&&(argc!=4||strcmp(argv[1],"benchmark")||!(queries=Positive(argv[2],1000000))||!(actors=Positive(argv[3],32))||(actors!=1&&actors!=32)||queries<actors))return 2;
 SAAssets();printf("LOOK_STATE_LAYOUT {\"actor\":%zu,\"entity\":%zu,\"generic_header\":%zu,\"request\":%zu,\"look_state\":%zu,\"clone_block\":%zu,\"ordinals\":2078,\"name_capacity\":2078,\"native_on\":true}\n",sizeof(cod1ActorRecord_t),sizeof(gentity_t),sizeof(C1GARecord),sizeof(GscActorLookRequest),sizeof(c1al14State_t),sizeof(ActorCloneBlock45));
 if(argc==1){LookFunctional();printf("LOOK_STATE_RESULT {\"schema\":1,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"actual_core\":true,\"actual_apply\":true,\"outer_invoke\":false,\"semantic_names\":2078}\n",LOOK_CONFIGURATION,LOOK_BUILD_ID,lookCases);puts("PASS actor Look state");}
 else result=LookBenchmark(queries,actors);
 SACleanup();CHECK(!actorClonePool[0].nodes&&!actorClonePool[1].nodes&&!cod1GenericOperation.busy);
 for(i=0;i<COD1_ACTOR_CAPACITY;++i)CHECK(!cod1GenericActors[i].used&&!cod1GenericActors[i].nodes&&!cod1GenericActors[i].notify&&!cod1GenericActors[i].names&&!cod1ActorXAnim[i].identity);
 C1AGO14_Retire(&cod1GenericSourceOrder);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);puts("LOOK_STATE_CLEANUP PASS");return result;
}
