/* Complete actual GAME storage-privacy closure in an inactive process.
 * No VM initialization, dllEntry, map load or ENGINE import is invoked. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor.h"
#include "g_cod1_actor_thread_authority.h"
#include "g_cod1_grenade_player.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "actor_storage_build.h"
_Static_assert(sizeof(void*)==4,"actual GAME x86 ABI required");
static int(*volatile storageQuery)(const void*,size_t)=G_Cod1EntityStorageProtected;
static unsigned cases,positive;
static unsigned char externalStatic[64];
static void check(const char*target,const char*kind,const void*p,size_t n,int expected){
 int result=storageQuery(p,n);
 if(result!=expected){fprintf(stderr,"FAIL storage case %u %s/%s got%d expected%d\n",cases,target,kind,result,expected);exit(1);}
 printf("STORAGE_CASE {\"case\":%u,\"target\":\"%s\",\"kind\":\"%s\",\"bytes\":%zu,\"protected\":%s}\n",cases++,target,kind,n,result?"true":"false");positive+=result!=0;
}
int main(int argc,char**argv){
 unsigned i;unsigned char externalStack[64],before[7][1024],goalBefore[1024],stackBefore[64],heapBefore[64],staticBefore[64];void*externalHeap;const GscActorGoalHost*goalHost=G_Cod1ActorGoalHost();struct Target{const char*name;const void*p;size_t bytes;}targets[]={
  {"entity_host",G_Cod1EntityHost(),sizeof(GscEntityHost)},
  {"entity_access",G_Cod1EntityAccessHost(),sizeof(GscEntityAccessHost)},
  {"entity_control",G_Cod1EntityControlHost(),sizeof(GscEntityControlHost)},
  {"actor_thread",G_Cod1ActorThreadAuthorityHost(),sizeof(GscThreadEntityAuthorityHost)},
  {"script_thread",G_Cod1ScriptThreadAuthorityHost(),sizeof(GscThreadEntityAuthorityHost)},
  {"grenade_player",G_Cod1GrenadePlayerNativeHost(),sizeof(GscPlayerNativeHost)},
  {"gametype",&g_gametype,sizeof(g_gametype)}};
 (void)argv;if(argc!=1)return 2;
 if(G_Cod1EntityMapEpoch()!=0||G_Cod1MapEntities()!=qfalse||level.time||level.num_entities){fputs("FAIL inactive GAME profile\n",stderr);return 1;}
 printf("STORAGE_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"source_head\":\"%s\",\"production_src_tree\":\"%s\"}\n",STORAGE_BUILD_ID,STORAGE_CONFIGURATION,STORAGE_HEAD,STORAGE_SRC_TREE);
 printf("STORAGE_ABI {\"pointer_bytes\":%zu",sizeof(void*));for(i=0;i<7;++i)printf(",\"%s\":%zu",targets[i].name,targets[i].bytes);printf(",\"goal_host\":%zu}\n",sizeof(*goalHost));
 if(!goalHost||sizeof(*goalHost)>sizeof(goalBefore)){fputs("FAIL GoalHost snapshot capacity\n",stderr);return 1;}memcpy(goalBefore,goalHost,sizeof(*goalHost));
 for(i=0;i<7;++i){if(targets[i].bytes>sizeof(before[i])){fputs("FAIL target snapshot capacity\n",stderr);return 1;}memcpy(before[i],targets[i].p,targets[i].bytes);}
 for(i=0;i<7;++i){const struct Target*t=targets+i;uintptr_t address=(uintptr_t)t->p;if(!address||!t->bytes||address==UINTPTR_MAX){fputs("FAIL actual facade extent\n",stderr);return 1;}
  check(t->name,"full",t->p,t->bytes,1);check(t->name,"first",t->p,1,1);check(t->name,"last",(const void*)(address+t->bytes-1),1,1);
  check(t->name,"right_cross",(const void*)(address+t->bytes-1),2,1);check(t->name,"left_cross",(const void*)(address-1),2,1);check(t->name,"size_zero",t->p,0,0);
 }
 externalHeap=malloc(64);if(!externalHeap){fputs("FAIL external test allocation\n",stderr);return 1;}
 memset(externalStack,0x6d,sizeof(externalStack));memset(externalHeap,0x3e,64);memcpy(stackBefore,externalStack,64);memcpy(heapBefore,externalHeap,64);memcpy(staticBefore,externalStatic,64);
 check("external_stack","disjoint",externalStack,sizeof(externalStack),0);check("external_heap","disjoint",externalHeap,64,0);check("external_static","disjoint",externalStatic,sizeof(externalStatic),0);check("null","size_zero",NULL,0,0);check("goal_host","upstream_only",goalHost,sizeof(*goalHost),0);
 if(memcmp(stackBefore,externalStack,64)||memcmp(heapBefore,externalHeap,64)||memcmp(staticBefore,externalStatic,64)){fputs("FAIL external buffer changed\n",stderr);return 1;}free(externalHeap);
 for(i=0;i<7;++i)if(memcmp(before[i],targets[i].p,targets[i].bytes)){fputs("FAIL actual target extent changed\n",stderr);return 1;}
 if(memcmp(goalBefore,goalHost,sizeof(*goalHost))){fputs("FAIL upstream-only GoalHost changed\n",stderr);return 1;}
 if(G_Cod1EntityMapEpoch()!=0||G_Cod1MapEntities()!=qfalse||level.time||level.num_entities){fputs("FAIL GAME profile changed\n",stderr);return 1;}
 printf("STORAGE_RESULT {\"schema\":1,\"cases\":%u,\"positive\":%u,\"negative\":%u,\"targets\":7,\"inactive_profile_unchanged\":true,\"target_extents_unchanged\":true,\"goal_host_extent_unchanged\":true,\"external_buffers_unchanged\":true,\"game_init_called\":false,\"vm_main_called\":false,\"dll_entry_called\":false,\"inactive_profile_only\":true,\"production_changed\":false,\"performance_claim\":false}\n",cases,positive,cases-positive);
 return 0;
}
