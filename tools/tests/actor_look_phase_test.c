/* Real Generic/Look Core, real face ownership predicates and trigger queue.
 * Resource/controller/VM boundary services remain authored fixture leaves. */
#include "phase_fixture.inc"
#include "bg_cod1_actor_look14.h"
#include "phase_look.inc"
#include "g_cod1_trigger_queue.h"
#include <windows.h>
static unsigned cases,callbackCount,inject,fault,fired;
static GscActorLookRequest*borrowedRequest;static C1ALMutation phaseMutation;
static unsigned char nodeBefore[C1GA_COUNT*sizeof(c1atl14Node_t)];
static C1GANotifyState notifyBefore;static C1FaceFrame faceBefore;static C1GARecord headerBefore;
static int current(void*u){(void)u;callbackCount++;if(callbackCount==inject){fired=1;
 switch(fault){case 1:borrowedRequest->scalar_bits[0]^=1;break;case 2:cod1EntityGeneration[cod1Actors[0].owner.slot]++;break;case 3:cod1FaceFrames[0].poisoned=1;break;case 4:cod1FaceFrames[0].count=1;break;case 5:cod1FaceFrames[0].tick++;break;case 6:level.time++;break;case 7:return 0;case 8:cod1GenericActors[0].revision++;break;}
 }return level.time==phaseMutation.q.now_ms;}
static void reset(int tick,int now){C1GARecord*r;C1FaceFrame*f;c1al14State_t state;
 SAWorld(1,0);memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));r=cod1GenericActors;r->tick=tick;level.time=now;
 memset(&state,0,sizeof(state));state.ready=1;state.nodes[0]=ActorGenericOrdinal("look_straight");state.nodes[1]=ActorGenericOrdinal("look_left");state.nodes[2]=ActorGenericOrdinal("look_right");state.speed=20;memcpy(r->lookCells,&state,64);
 f=cod1FaceFrames;f->selected=1;f->tick=tick;f->lease=r->lease;f->runtime=r->runtime;f->catalog=r->catalog;f->identity=r->notify->ownerIdentity;
 memset(&phaseMutation,0,sizeof(phaseMutation));phaseMutation.q.entity=r->lease.entity;phaseMutation.q.runtime_identity=r->runtime;phaseMutation.q.catalog_identity=r->catalog;phaseMutation.q.now_ms=now;phaseMutation.q.precision_bits=53;phaseMutation.q.method=GSC_ACTOR_LOOK_TARGET;
 {float vector[3]={10,20,30},speed=45;memcpy(phaseMutation.q.vector_bits,vector,12);memcpy(phaseMutation.q.scalar_bits,&speed,4);}
 callbackCount=inject=fault=fired=0;saError[0]=0;headerBefore=*r;notifyBefore=*r->notify;faceBefore=*f;memcpy(nodeBefore,r->nodes,sizeof(nodeBefore));
}
static int invoke(void){GscActorLookRequest q=phaseMutation.q;int ok;borrowedRequest=&q;ok=ActorGenericTransaction(&q.entity,q.runtime_identity,q.catalog_identity,q.now_ms,&q,sizeof(q),saError,sizeof(saError),current,NULL,ActorLookApply,&phaseMutation);borrowedRequest=NULL;return ok;}
static void unchanged(int accepted){C1GARecord r=cod1GenericActors[0],before=headerBefore;
 CHECK(!memcmp(r.nodes,nodeBefore,sizeof(nodeBefore))&&!memcmp(r.notify,&notifyBefore,sizeof(notifyBefore)));CHECK(!memcmp(cod1FaceFrames,&faceBefore,sizeof(faceBefore)));
 CHECK(r.tick==before.tick&&r.revision==before.revision+(accepted?1u:0u));r.revision=before.revision=0;r.nodes=before.nodes=NULL;r.notify=before.notify=NULL;r.names=before.names=NULL;memset(r.lookCells,0,64);memset(before.lookCells,0,64);CHECK(!memcmp(&r,&before,sizeof(r)));
 if(accepted){c1al14Result_t expected;float vector[3],scalar[3];int valid;memcpy(vector,phaseMutation.q.vector_bits,12);memcpy(scalar,phaseMutation.q.scalar_bits,12);valid=phaseMutation.q.method==GSC_ACTOR_LOOK_YAW_LIMITS?C1AL14_Limits((const c1al14State_t*)headerBefore.lookCells,scalar[0],scalar[1],scalar[2],phaseMutation.q.now_ms,&expected):C1AL14_Target((const c1al14State_t*)headerBefore.lookCells,vector,scalar[0],&expected);CHECK(valid&&!expected.count&&!memcmp(cod1GenericActors[0].lookCells,&expected.state,64));}
 else CHECK(!memcmp(cod1GenericActors[0].lookCells,headerBefore.lookCells,64));
}
static int queueCurrent(void*u){(void)u;return 1;}static int queueLive(void*u,const GscEntityRef*r){(void)u;(void)r;return 1;}
static int queueNotify(void*u,const C1TQRecord*r){(void)u;(void)r;CHECK(0);return 0;}
static int queueRun(void*u){(void)u;return invoke();}
static void functional(void){unsigned i,j;int ok;const int starts[]={750,37500,1000};
 for(i=0;i<3;i++){reset(starts[i],starts[i]+50);ok=invoke();CHECK(ok==PHASE_EXPECT_ACCEPT);unchanged(ok);cases++;}
 reset(750,800);{C1TQ q={0};C1TQHost h={NULL,queueCurrent,queueLive,queueNotify,queueRun,NULL};CHECK(C1TQ_Bind(&q,1,1));ok=C1TQ_Drain(&q,1,&h);CHECK(ok==PHASE_EXPECT_ACCEPT);unchanged(ok);cases++;}
 reset(1000,1050);phaseMutation.q.method=GSC_ACTOR_LOOK_YAW_LIMITS;{float limits[3]={30,60,.25f};memcpy(phaseMutation.q.scalar_bits,limits,12);}ok=invoke();CHECK(ok==PHASE_EXPECT_ACCEPT);unchanged(ok);cases++;
 reset(1000,1050);cod1NativeAnimEnabled=0;ok=invoke();CHECK(ok==PHASE_EXPECT_ACCEPT);unchanged(ok);cases++;
 reset(1000,1000);ok=invoke();CHECK(ok);unchanged(1);cases++;
 reset(1050,1000);CHECK(!invoke());unchanged(0);cases++;
 reset(1000,1050);CHECK(!SAInvoke(0,saTargets[0],.25f));unchanged(0);cases++; /* Real tree phaseMutation keeps the clock guard. */
 for(i=1;i<=2;i++)for(j=1;j<=8;j++){reset(1000,1050);inject=i;fault=j;ok=invoke();
  if(PHASE_EXPECT_ACCEPT){CHECK(fired);if(ok!=(j==8&&i==1))fprintf(stderr,"phase fault callback=%u kind=%u accepted=%d\n",i,j,ok);CHECK(ok==(j==8&&i==1));}
  else CHECK(!ok);if(!ok)CHECK(!memcmp(cod1GenericActors[0].lookCells,headerBefore.lookCells,64));CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);cases++;
 }
 reset(1000,1050);cod1FaceFrames[0].count=1;CHECK(!invoke());cases++;
 reset(1000,1050);cod1FaceFrames[0].poisoned=1;CHECK(!invoke());cases++;
 reset(1000,1050);((c1al14State_t*)cod1GenericActors[0].lookCells)->ready=0;CHECK(!invoke());cases++;
}
static void originalTarget(const char*path){HMODULE dll=LoadLibraryExA(path,NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);unsigned i;unsigned short prior,cw=0x027f;unsigned char actor[0x280],expected[0x280];void*native;float speeds[8]={0,1,20,45,-1,.5f,100,0};CHECK(dll);native=(unsigned char*)dll+0x5eb30;
 __asm fnstcw prior
 __asm fldcw cw
 for(i=0;i<8;i++){c1al14State_t state={0};c1al14Result_t result;float vector[3]={10+(float)i,-20,30};float speed=speeds[i];void*ap=actor;const float*vp=vector;
  state.ready=1;state.nodes[0]=1;state.nodes[1]=2;state.nodes[2]=3;state.speed=20;
  CHECK(C1AL14_Target(&state,vector,speed,&result)&&!result.count);memset(actor,0x5a,sizeof(actor));memcpy(actor+0x1dc,&state,64);memcpy(expected,actor,sizeof(actor));memcpy(expected+0x1dc,&result.state,64);
  __asm push speed
  __asm mov ecx,ap
  __asm mov eax,vp
  __asm call native
  __asm add esp,4
  CHECK(!memcmp(actor,expected,sizeof(actor)));
 }
 __asm fldcw prior
 FreeLibrary(dll);
}
int main(int argc,char**argv){unsigned i;CHECK(argc==2);SAAssets();originalTarget(argv[1]);functional();SACleanup();for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);printf("LOOK_PHASE_RESULT cases=%u original_target_cases=8 expected_accept=%d passed unchanged_tree_clock=1\n",cases,PHASE_EXPECT_ACCEPT);return 0;}
