/* Actual GAME pre-ready allocation lifecycle. The sole GAME setup cut is the
 * three canonical context assignments from G_InitGame1439/1444/1454. It is not
 * an ENGINE-owned initialization or a native actor/Generic-state constructor. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor.h"
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "actor_entity_lifecycle_build.h"
_Static_assert(sizeof(void*)==4&&sizeof(gentity_t)==3128&&sizeof(gclient_t)==2248&&MAX_CLIENTS==128,"actual x86 entity/client ABI");
void dllEntry(int(QDECL*)(int,...));
static unsigned cases,locates,unlinks,spawns,frees,action;
static gentity_t*boundEntities,*callbackEntity;
static playerState_t*boundClients;
static int boundCount,entityStride,clientStride;
static GscEntityRef callbackRef;
static gentity_t callbackBody;
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL lifecycle line%d: %s\n",__LINE__,#x);exit(1);}}while(0)
static int capture(gentity_t*e,GscEntityRef*r){memset(r,0x6d,sizeof(*r));return G_Cod1EntityCapture(e,r);}
static void zero_capture(gentity_t*e){GscEntityRef r,z={0};CHECK(!capture(e,&r)&&!memcmp(&r,&z,sizeof(r)));}
static gentity_t*spawn(void){++spawns;return G_Spawn();}
static void release(gentity_t*e){++frees;G_FreeEntity(e);}
static int QDECL engine(int command,...){va_list v;va_start(v,command);
 if(command==G_LOCATE_GAME_DATA){gentity_t*entities=va_arg(v,gentity_t*);int count=va_arg(v,int),stride=va_arg(v,int);playerState_t*clients=va_arg(v,playerState_t*);int cs=va_arg(v,int);
  CHECK(entities==g_entities&&entities==level.gentities&&clients==&g_clients[0].ps&&level.clients==g_clients&&count==level.num_entities&&count>=MAX_CLIENTS&&count<ENTITYNUM_MAX_NORMAL&&stride==sizeof(gentity_t)&&cs==sizeof(gclient_t));
  boundEntities=entities;boundClients=clients;boundCount=count;entityStride=stride;clientStride=cs;++locates;
 }else if(command==G_UNLINKENTITY){gentity_t*e=va_arg(v,gentity_t*);unsigned selected=action;CHECK(boundEntities==g_entities&&boundClients==&g_clients[0].ps&&boundCount==level.num_entities&&e>=g_entities+MAX_CLIENTS&&e<g_entities+boundCount&&!e->r.linked&&!e->neverFree);++unlinks;action=0;
  /* The adapter has no server spatial record/worldsector: no Link/Spatial or
   * actor service is admitted. Thus SV_Cod1SpatialDropSlot and unlink are empty.
   * Reentry is an explicit fault allowed by FreeEntity's post-trap contract. */
  if(selected==1){release(e);CHECK(!e->inuse);zero_capture(e);callbackEntity=spawn();CHECK(callbackEntity==e&&capture(e,&callbackRef));memcpy(&callbackBody,e,sizeof(callbackBody));}
  else if(selected==2){G_Cod1EntityMapEnd();CHECK(!G_Cod1EntityMapEpoch());callbackEntity=e;memcpy(&callbackBody,e,sizeof(callbackBody));}
 }else{va_end(v);fprintf(stderr,"FAIL unexpected ENGINE import%d\n",command);exit(1);}
 va_end(v);return 0;
}
static void record(const char*name,int owner,uint64_t epoch,unsigned generation){
 CHECK(G_Cod1RngOwnerPolicy()==COD1_RNG_POLICY_LEGACY&&!G_Cod1RngOwnerReady()&&!G_Cod1MapEntities());
 printf("LIFECYCLE_CASE {\"case\":%u,\"name\":\"%s\",\"owner_current\":%s,\"epoch\":%llu,\"generation\":%u,\"entity_count\":%d,\"locates\":%u,\"unlinks\":%u}\n",cases++,name,owner?"true":"false",(unsigned long long)epoch,generation,level.num_entities,locates,unlinks);
}
static void reserve_refused(const GscEntityRef*r){cod1ActorLease_t out,before;char error[256];memset(&out,0x6d,sizeof(out));memcpy(&before,&out,sizeof(before));memset(error,0,sizeof(error));CHECK(!G_Cod1ActorReserve(r,&out,error,sizeof(error))&&!memcmp(&out,&before,sizeof(out))&&error[0]);}
int main(int argc,char**argv){gentity_t*a,*b,*again;GscEntityRef a1,b1,a2,b2,a3,bad;gentity_t body;uint64_t epoch;(void)argv;if(argc!=1)return 2;
 CHECK(!G_Cod1EntityMapEpoch()&&!level.num_entities&&!level.gentities&&!level.clients);zero_capture(NULL);record("inactive_capture",0,0,0);dllEntry(engine);
 G_Cod1EntityMapBegin();epoch=G_Cod1EntityMapEpoch();CHECK(epoch==1);
 /* Exactly one source-grounded GAME-prefix fixture cut. Never repeated over
  * a dirty entity table. All records and generations below are actual APIs. */
 level.gentities=g_entities;level.clients=g_clients;level.num_entities=MAX_CLIENTS;
 record("map_begin_prefix",0,epoch,0);
 G_Cod1EntityMapReady();CHECK(!G_Cod1EntityCollectionReady(epoch,level.num_entities));record("pre_ready_refusal",0,epoch,0);
 a=spawn();CHECK(a==g_entities+MAX_CLIENTS&&capture(a,&a1)&&a1.epoch==epoch&&a1.generation==1&&G_Cod1EntitySameAllocation(&a1)&&locates==1);record("first_spawn",1,epoch,a1.generation);
 b=spawn();CHECK(b==g_entities+MAX_CLIENTS+1&&capture(b,&b1)&&b1.generation==1&&locates==2);record("second_spawn",1,epoch,b1.generation);
 reserve_refused(&a1);CHECK(G_Cod1EntitySameAllocation(&a1)&&!G_Cod1EntityCollectionReady(epoch,level.num_entities));record("actor_admission_refusal",1,epoch,a1.generation);
 bad=a1;++bad.epoch;CHECK(!G_Cod1EntitySameAllocation(&bad));bad=a1;++bad.generation;CHECK(!G_Cod1EntitySameAllocation(&bad));bad=a1;bad.slot=MAX_GENTITIES;CHECK(!G_Cod1EntitySameAllocation(&bad));CHECK(G_Cod1EntitySameAllocation(&a1));record("copied_ref_refusals",1,epoch,a1.generation);
 release(a);CHECK(!a->inuse&&!G_Cod1EntitySameAllocation(&a1));zero_capture(a);record("actual_free",0,epoch,a1.generation);
 again=spawn();CHECK(again==a&&capture(a,&a2)&&a2.epoch==epoch&&a2.generation==2&&!G_Cod1EntitySameAllocation(&a1)&&locates==2);record("same_slot_reuse",1,epoch,a2.generation);
 memcpy(&body,a,sizeof(body));CHECK(!G_Cod1EntityFree(&a1)&&G_Cod1EntitySameAllocation(&a2)&&!memcmp(&body,a,sizeof(body)));record("stale_free_refusal",1,epoch,a2.generation);
 action=1;release(b);CHECK(!action&&callbackEntity==b&&capture(b,&b2)&&!memcmp(&callbackRef,&b2,sizeof(b2))&&b2.generation==2&&!G_Cod1EntitySameAllocation(&b1)&&!memcmp(&callbackBody,b,sizeof(*b)));record("unlink_replacement_protected",1,epoch,b2.generation);
 release(b);CHECK(!b->inuse&&!G_Cod1EntitySameAllocation(&b2)&&G_Cod1EntitySameAllocation(&a2));zero_capture(b);record("replacement_normal_free",0,epoch,b2.generation);
 action=2;release(a);CHECK(!action&&!G_Cod1EntityMapEpoch()&&!G_Cod1EntitySameAllocation(&a2)&&!memcmp(&callbackBody,a,sizeof(*a)));zero_capture(a);record("unlink_map_end_protected",0,0,a2.generation);
 release(a);CHECK(!a->inuse);zero_capture(a);record("inactive_physical_cleanup",0,0,0);
 G_Cod1EntityMapBegin();epoch=G_Cod1EntityMapEpoch();CHECK(epoch==2&&level.num_entities==MAX_CLIENTS+2&&!G_Cod1EntitySameAllocation(&a2));G_Cod1EntityMapReady();CHECK(!G_Cod1EntityCollectionReady(epoch,level.num_entities));record("second_epoch_begin",0,epoch,0);
 again=spawn();CHECK(again==a&&capture(a,&a3)&&a3.epoch==epoch&&a3.generation==1&&!G_Cod1EntitySameAllocation(&a2)&&locates==2);record("second_epoch_spawn",1,epoch,a3.generation);
 release(a);CHECK(!a->inuse);G_Cod1EntityMapEnd();CHECK(!G_Cod1EntityMapEpoch()&&!G_Cod1EntitySameAllocation(&a3));record("second_epoch_cleanup",0,0,0);
 G_Cod1EntityMapBegin();CHECK(G_Cod1EntityMapEpoch()==3);G_Cod1EntityBorn(NULL);G_Cod1EntityMapEnd();CHECK(!G_Cod1EntityMapEpoch()&&!a->inuse&&!b->inuse&&spawns==5&&frees==7&&locates==2&&unlinks==7);record("third_epoch_cleanup",0,0,0);
 printf("LIFECYCLE_ABI {\"entity_bytes\":%d,\"client_bytes\":%d,\"ref_bytes\":%zu,\"lease_bytes\":%zu,\"max_clients\":%d,\"max_entities\":%d}\n",entityStride,clientStride,sizeof(GscEntityRef),sizeof(cod1ActorLease_t),MAX_CLIENTS,MAX_GENTITIES);
 printf("LIFECYCLE_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"source_head\":\"%s\",\"production_src_tree\":\"%s\"}\n",STORAGE_BUILD_ID,STORAGE_CONFIGURATION,STORAGE_HEAD,STORAGE_SRC_TREE);
 puts("LIFECYCLE_RESULT {\"schema\":1,\"cases\":18,\"map_epochs\":3,\"spawns\":5,\"frees\":7,\"locates\":2,\"unlinks\":7,\"game_prefix_assignments\":3,\"prefix_applied_once\":true,\"private_actor_generic_writes\":false,\"map_profile_ready\":false,\"actor_reserved\":false,\"warm_animation_executed\":false,\"game_init_called\":false,\"vm_main_called\":false,\"dll_entry_called\":true,\"all_test_entities_freed\":true,\"engine_empty_spatial_domain\":true,\"production_changed\":false,\"performance_claim\":false}");return 0;
}
