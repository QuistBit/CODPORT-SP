/* The Session admission expression is the one compiled into GAME.
 * This boundary test has no right to run or complete the prelude. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "gsc_session.c"
#include "gsc_host/g_cod1_campaign_features47.h"
static int importGate(GscSession *s){
#if CANDIDATE
#include "objects-gate.inc"
#else
#include "base-objects-gate.inc"
#endif
}
static int born(void*u,const GscActorBootstrapServices*a,char*e,size_t n){abort();return 0;}
static int done(void*u,const GscPlacedInitReturnRequest*r,char*e,size_t n,int(*f)(void*),void*c){abort();return 0;}
static void drop(uint64_t a){abort();}
static unsigned negatives;
static int actors(void){
 static GscSession state;
 GscSession*s=&state;
 s->actor_construct_complete=s->actor_bootstrap_enabled=1;
 assert(importGate(s));
 s->actor_bootstrap.placed_cohort=1;
 assert(!importGate(s));
 s->root_map_enabled=s->map_actor_program_enabled=s->actor_program_enabled=1;
 s->actor_bootstrap.construct=born;
 s->actor_bootstrap.placed_init_initial=1;
 s->actor_bootstrap.placed_init_return=done;
 s->bsp_promoted=1;
 s->bsp_count=s->actor_bootstrap.placed_count=s->actor_construct_count=1;
 s->r237_frame_buckets_enabled=s->r243_thread_start_enabled=1;
 s->r243_thread_entities_enabled=s->r243_scripted_init_dependency_enabled=1;
 s->configured_precache_interval_enabled=s->node_scripts_enabled=1;
 s->node_script_phase=3;
 s->node_graph_id=s->view.session_id=8;
 s->node_graph_receipt=77;
 s->node_graph_retire=drop;
 int admitted=importGate(s);assert(admitted==CANDIDATE);
#define TRY(field,bad,good) do{s->field=bad;assert(!importGate(s));s->field=good;assert(importGate(s)==admitted);++negatives;}while(0)
 TRY(actor_bootstrap_enabled,0,1);TRY(actor_construct_complete,0,1);
 TRY(root_map_enabled,0,1);TRY(map_actor_program_enabled,0,1);
 TRY(actor_program_enabled,0,1);TRY(actor_bootstrap.construct,NULL,born);
 TRY(actor_bootstrap.placed_init_initial,0,1);TRY(actor_bootstrap.placed_init_return,NULL,done);
 TRY(bsp_promoted,0,1);TRY(bsp_count,0,1);
 TRY(actor_bootstrap.placed_count,2,1);TRY(actor_construct_count,2,1);
 TRY(actor_bootstrap_attempted,1,0);TRY(actor_bootstrap_running,1,0);
 TRY(r237_frame_buckets_enabled,0,1);TRY(r243_thread_start_enabled,0,1);
 TRY(r243_thread_entities_enabled,0,1);TRY(r243_scripted_init_dependency_enabled,0,1);
 TRY(configured_precache_interval_enabled,0,1);TRY(node_scripts_enabled,0,1);
 TRY(node_script_phase,2,3);TRY(node_graph_id,9,8);
 TRY(node_graph_receipt,0,77);TRY(node_graph_retire,NULL,drop);
 TRY(node_graph_pin,77,0);TRY(node_graph_pin_id,8,0);
#undef TRY
 s->actor_bootstrap.placed_cohort=0;
 assert(importGate(s));
 return admitted;
}
/* Real loader logic and feature table with controlled provider outcomes.
 * Count attempts, including failed loads and retirement during a report. */
static struct {int spawning,restarted;} level;
static int gscVehicleFramesSelected,features[C1CP47_F_COUNT];
static int dependency,buckets,inlineThreads,loads,reports,pending,valid,fail,retiring;
static int G_Cod1GscFeature47(int key){assert(key>=0&&key<C1CP47_F_COUNT);return features[key];}
static int GscTestEarlyPending(void){return pending;}
static int GscTestEarlyCurrent(void){return valid;}
static int GscLoadPlacedBanks(void){++loads;return fail!=1;}
static int GscMapActorBankReport(int r){assert(!r);++reports;if(retiring)valid=0;return fail!=2;}
#define gsc_session_r243_scripted_init_dependency_selected(x) (dependency)
#define gsc_session_r237_frame_buckets_selected(x) (buckets)
#define gsc_session_r243_thread_start_selected(x) (inlineThreads)
#define G_Printf(x) ((void)0)
#if CANDIDATE
#include "objects-prepare.inc"
#else
#include "base-objects-prepare.inc"
#endif
static void profile(int p){
 for(int i=0;i<C1CP47_F_COUNT;i++)assert(C1CP47_ExpectedFeature(p,i,&features[i]));
 level.spawning=pending=valid=buckets=inlineThreads=dependency=1;
 gscVehicleFramesSelected=(p==C1CP47_PROFILE_PATHFINDER);
 level.restarted=loads=reports=retiring=fail=0;
}
static void verify(int accepted,int n,int k){
 assert(probeResources()==accepted&&loads==n&&reports==k);
 loads=reports=0;
}
int main(void){
 int n=actors();
 profile(C1CP47_PROFILE_TRAINING);verify(1,1,0);
 features[C1CP47_F_NATIVE_THREADS]=0;verify(0,0,0);
 profile(C1CP47_PROFILE_US_INTRO);verify(1,0,0);
 profile(C1CP47_PROFILE_PATHFINDER);
 assert(!features[C1CP47_F_NATIVE_THREADS]&&!features[C1CP47_F_TURRET]&&!features[C1CP47_F_RIGS]);
 assert(features[C1CP47_F_PLACED_INIT]==CANDIDATE&&features[C1CP47_F_PLACED_COHORT]==CANDIDATE&&features[C1CP47_F_PLACED_STATE]==CANDIDATE);
 verify(1,1,1);
 pending=0;verify(0,0,0);pending=1;
 valid=0;verify(0,0,0);valid=1;
 fail=1;verify(0,1,0);fail=2;verify(0,1,1);fail=0;
 retiring=1;verify(0,1,1);retiring=0;valid=1;
 level.spawning=0;verify(0,1,1);level.spawning=1;
 level.restarted=1;verify(0,1,1);level.restarted=0;
 features[C1CP47_F_PLACED_INIT]=features[C1CP47_F_PLACED_STATE]=features[C1CP47_F_PLACED_COHORT]=1;
 verify(CANDIDATE,1,1);
 dependency=0;verify(0,0,0);dependency=1;
#if CANDIDATE
 buckets=0;verify(0,0,0);buckets=1;
 inlineThreads=0;verify(0,0,0);inlineThreads=1;
 features[C1CP47_F_PLACED_INIT]=0;verify(0,0,0);features[C1CP47_F_PLACED_INIT]=1;
 features[C1CP47_F_PLACED_COHORT]=0;verify(0,0,0);features[C1CP47_F_PLACED_COHORT]=1;
 features[C1CP47_F_PLACED_STATE]=2;verify(0,0,0);features[C1CP47_F_PLACED_STATE]=1;
#endif
 assert(negatives==26);
 printf("PASS bsp=%d guards=%u profiles=3 singleLoad=1 mapCohort=%d loaderGuards=%u\n",n,negatives,CANDIDATE,9+5*CANDIDATE);
 return 0;
}
