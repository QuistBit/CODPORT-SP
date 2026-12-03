/* Existing production weapon-bank checks only; no GAME lifecycle/candidate. */
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"
#include "q_stricmpn_actual.inc"
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "bg_cod1_weapondef.h"
#include "bg_cod1_ammo_registry.h"
#include "weapon_mask_current.inc"
#include "weapon_registry_cost_build.h"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL weapon-registry line%d: %s (%s)\n",__LINE__,#x,CW_Error());exit(1);}}while(0)
static cod1AmmoRegistryReceipt_t wrReceipt;
static cwDef_t wrBefore[CW_MAX_DEFS];
static int wrRoots[CW_MAX_DEFS];
static unsigned wrRecoveries;
static const unsigned wrSlot=17;
static int WRCurrent(void*u){(void)u;return 1;}
static int WRList(void*u,char*out,int cap){FILE*f;size_t n,i;int count=0,bad;(void)u;f=fopen("weapons-list.bin","rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;if(bad||!n||n>=(size_t)cap||out[n-1])return -1;for(i=0;i<n;i++)if(!out[i])count++;return count;}
static int WRRead(void*u,const char*path,char*out,int cap){FILE*f;size_t n;int bad;(void)u;if(strncmp(path,"weapons/sp/",11)||!CW_NameValid(path+11))return -1;f=fopen(path,"rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;if(bad||n>=(size_t)cap)return -1;return (int)n;}
static int WRMask(void){return Cod1WeaponMaskCurrent(wrSlot);}
static void WRLoad(void){cwTableHost_t host={NULL,WRCurrent,WRList,WRRead};CHECK(CW_LoadOriginalTable(&host)==48&&CW_Count()==48);}
static void WRPrime(void){C1WeaponMaskBinding*b=cod1WeaponMaskBindings+wrSlot;CHECK(CAR_BuildFull(&wrReceipt)&&CAR_Current(&wrReceipt)&&carCurrentCache.valid);CHECK(Cod1WeaponRegistrySnapshot(CW_RegistryRevision(),CW_Count()));b->revision=CW_RegistryRevision();b->cwIndex=CW_Find("thompson");b->nativeItemIndex=b->cwIndex+1;CHECK(b->cwIndex>=0&&CAR_CacheMatches()&&WRMask());}
static void WRRecover(void){CHECK(CAR_CacheMatches()==1&&WRMask()==1);++wrRecoveries;}
static uint64_t WRNames(void){int i;const unsigned char*p;uint64_t h=UINT64_C(14695981039346656037);for(i=0;i<CW_Count();i++){p=(const unsigned char*)CW_Get(i)->name;do{h=(h^*p)*UINT64_C(1099511628211);}while(*p++);}return h;}
/* Diagnostic observer formula from bg_cod1_weapon_io.h: no GAME init call. */
static unsigned WRRegistryFingerprint(int*families){unsigned h=2166136261u;int i;*families=0;for(i=0;i<CW_Count();i++){int root=CW_FamilyRoot(i);h=(h^CW_Get(i)->hash)*16777619u;h=(h^(unsigned)(root+1))*16777619u;if(root==i)++*families;}return h;}
static void WRLayout(void){int families;unsigned fingerprint=WRRegistryFingerprint(&families);int avx2=R325_HasAvx2();CHECK(families==43&&fingerprint==0x56ad0aa0u);
 printf("WEAPON_REGISTRY_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"pointer_bits\":%u,\"bank_count\":%d,\"name_fingerprint\":%llu,\"family_count\":%d,\"registry_hash\":%u,\"metadata_fingerprint\":%u,\"backend_avx2\":%s,\"max_entities\":%u,\"role\":\"actual-existing-predicates\",\"production_changed\":false}\n",WR_BUILD_ID,WR_CONFIGURATION,(unsigned)(8*sizeof(void*)),CW_Count(),(unsigned long long)WRNames(),families,fingerprint,wrReceipt.metadataFingerprint,avx2?"true":"false",(unsigned)MAX_GENTITIES);
 printf("WEAPON_REGISTRY_LAYOUT {\"schema\":1,\"cw_def\":%u,\"cw_align\":%u,\"mask_def\":%u,\"mask_align\":%u,\"cache\":%u,\"cache_align\":%u,\"receipt\":%u,\"receipt_align\":%u,\"cw_offsets\":[%u,%u,%u,%u,%u,%u,%u,%u],\"mask_offsets\":[%u,%u,%u,%u],\"cache_offsets\":[%u,%u,%u,%u,%u,%u,%u],\"receipt_offsets\":[%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u]}\n",
 (unsigned)sizeof(cwDef_t),(unsigned)__alignof(cwDef_t),(unsigned)sizeof(C1WeaponDefinition),(unsigned)__alignof(C1WeaponDefinition),(unsigned)sizeof(cod1AmmoRegistryCache_t),(unsigned)__alignof(cod1AmmoRegistryCache_t),(unsigned)sizeof(cod1AmmoRegistryReceipt_t),(unsigned)__alignof(cod1AmmoRegistryReceipt_t),
 (unsigned)offsetof(cwDef_t,name),(unsigned)offsetof(cwDef_t,text),(unsigned)offsetof(cwDef_t,value),(unsigned)offsetof(cwDef_t,number),(unsigned)offsetof(cwDef_t,count),(unsigned)offsetof(cwDef_t,unknown),(unsigned)offsetof(cwDef_t,altIndex),(unsigned)offsetof(cwDef_t,hash),
 (unsigned)offsetof(C1WeaponDefinition,revision),(unsigned)offsetof(C1WeaponDefinition,count),(unsigned)offsetof(C1WeaponDefinition,owner),(unsigned)offsetof(C1WeaponDefinition,bytes),
 (unsigned)offsetof(cod1AmmoRegistryCache_t,valid),(unsigned)offsetof(cod1AmmoRegistryCache_t,count),(unsigned)offsetof(cod1AmmoRegistryCache_t,revision),(unsigned)offsetof(cod1AmmoRegistryCache_t,owners),(unsigned)offsetof(cod1AmmoRegistryCache_t,roots),(unsigned)offsetof(cod1AmmoRegistryCache_t,definitions),(unsigned)offsetof(cod1AmmoRegistryCache_t,receipt),
 (unsigned)offsetof(cod1AmmoRegistryReceipt_t,version),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,bytes),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,registryRevision),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,descriptorFingerprint),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,metadataFingerprint),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,weaponCount),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,ammoCount),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,clipCount),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,sharedCapCount),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,weapons),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,ammo),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,clip),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,sharedCap),(unsigned)offsetof(cod1AmmoRegistryReceipt_t,bindings));
}
#define STATE(change,undo,car,mask) do{change;CHECK(CAR_CacheMatches()==(car)&&WRMask()==(mask));undo;WRRecover();++states;}while(0)
static void WRCheck(unsigned first,unsigned count){unsigned i,j,states=0;unsigned char*bytes;int save;unsigned revision=CW_RegistryRevision();const cwDef_t*owner;size_t offsets[3]={offsetof(cwDef_t,text)+CW_TEXT_SIZE-1,offsetof(cwDef_t,value)+sizeof(void*)*(CW_FIELD_COUNT-1),offsetof(cwDef_t,number)+sizeof(double)*(CW_FIELD_COUNT-1)};
 CHECK(first<=sizeof(cwDef_t)&&count&&count<=sizeof(cwDef_t)-first);memcpy(wrBefore,cwDefs,sizeof(wrBefore));memcpy(wrRoots,cwFamilyRoot,sizeof(wrRoots));
 bytes=(unsigned char*)&cwDefs[CW_Count()-1];for(i=first;i<first+count;i++){bytes[i]^=1;CHECK(CAR_CacheMatches()==0&&WRMask()==0);bytes[i]^=1;WRRecover();}
 for(i=0;i<48;i++)for(j=0;j<3;j++){bytes=(unsigned char*)(cwDefs+i);bytes[offsets[j]]^=1;CHECK(CAR_CacheMatches()==0&&WRMask()==0);bytes[offsets[j]]^=1;WRRecover();}
 owner=carCurrentCache.owners[47];STATE(carCurrentCache.owners[47]=CW_Get(0),carCurrentCache.owners[47]=owner,0,1);
 owner=cod1WeaponMaskDefinitions[47].owner;STATE(cod1WeaponMaskDefinitions[47].owner=NULL,cod1WeaponMaskDefinitions[47].owner=owner,1,0);
 STATE(carCurrentCache.revision^=1,carCurrentCache.revision^=1,0,1);
 STATE(cod1WeaponMaskBindings[wrSlot].revision^=1,cod1WeaponMaskBindings[wrSlot].revision^=1,1,0);
 STATE(cwRegistryRevision^=1,cwRegistryRevision^=1,0,0);
 STATE(--cwCount,++cwCount,0,0);
 STATE(--carCurrentCache.count,++carCurrentCache.count,0,1);
 STATE(--cod1WeaponMaskDefinitions[47].count,++cod1WeaponMaskDefinitions[47].count,1,0);
 STATE(cod1WeaponMaskDefinitions[47].revision^=1,cod1WeaponMaskDefinitions[47].revision^=1,1,0);
 save=cod1WeaponMaskBindings[wrSlot].cwIndex;STATE(cod1WeaponMaskBindings[wrSlot].cwIndex=-1,cod1WeaponMaskBindings[wrSlot].cwIndex=save,1,0);
 STATE(--cod1WeaponMaskBindings[wrSlot].nativeItemIndex,++cod1WeaponMaskBindings[wrSlot].nativeItemIndex,1,0);
 save=cwFamilyRoot[47];STATE(cwFamilyRoot[47]=(save+1)%48,cwFamilyRoot[47]=save,0,1);
 STATE(carCurrentCache.valid=0,carCurrentCache.valid=1,1,1);
 STATE(cwRegistryMutationDepth=1,cwRegistryMutationDepth=0,0,0);
 STATE(carCurrentCache.revision=0,carCurrentCache.revision=revision,0,1);
 STATE(cod1WeaponMaskBindings[wrSlot].revision=0,cod1WeaponMaskBindings[wrSlot].revision=revision,1,0);
 save=cod1WeaponMaskBindings[wrSlot].cwIndex;STATE(cod1WeaponMaskBindings[wrSlot].cwIndex=48,cod1WeaponMaskBindings[wrSlot].cwIndex=save,1,0);
 CHECK(!memcmp(wrBefore,cwDefs,sizeof(wrBefore))&&!memcmp(wrRoots,cwFamilyRoot,sizeof(wrRoots)));
 CW_ResetRegistry();CHECK(!CAR_CacheMatches()&&!WRMask());WRLoad();WRPrime();WRRecover();++states;CHECK(states==18&&wrRecoveries==count+144+18&&CW_RegistryRevision()==revision+2);
 printf("WEAPON_REGISTRY_CHECK {\"schema\":1,\"byte_start\":%u,\"byte_count\":%u,\"last_definition_bytes\":%u,\"row_selected_byte_cases\":144,\"state_cases\":18,\"recovery_pairs\":%u,\"car_root_refused\":true,\"mask_root_accepted\":true,\"cache_valid_flag_ignored_by_leaf\":true,\"raw_fault_bank_restored\":true,\"actual_reset_refused\":true,\"reloaded\":true}\n",first,count,(unsigned)sizeof(cwDef_t),wrRecoveries);
}
static uint64_t WRFT(FILETIME v){return ((uint64_t)v.dwHighDateTime<<32)|v.dwLowDateTime;}
static void WRTimes(HANDLE h,int thread,uint64_t*t){FILETIME born,dead,kernel,user;CHECK((thread?GetThreadTimes(h,&born,&dead,&kernel,&user):GetProcessTimes(h,&born,&dead,&kernel,&user))!=0);t[0]=WRFT(user);t[1]=WRFT(kernel);}
static void WRBenchmark(const char*route,unsigned n){int(*volatile call)(void)=!strcmp(route,"car")?CAR_CacheMatches:WRMask;uint64_t t0[2],t1[2],p0[2],p1[2],checksum=0;unsigned i;int all=1;LARGE_INTEGER a,b,f;CHECK(n&&call()==1&&call()==1);CHECK(QueryPerformanceFrequency(&f));WRTimes(GetCurrentThread(),1,t0);WRTimes(GetCurrentProcess(),0,p0);CHECK(QueryPerformanceCounter(&a));for(i=0;i<n;i++){int result=call();checksum+=(uint64_t)(i+1)*(unsigned)result;all&=result;}CHECK(QueryPerformanceCounter(&b));WRTimes(GetCurrentProcess(),0,p1);WRTimes(GetCurrentThread(),1,t1);CHECK(all==1&&checksum==(uint64_t)n*(n+1)/2&&CAR_CacheMatches()&&WRMask());
 printf("WEAPON_REGISTRY_BENCHMARK {\"schema\":1,\"route\":\"%s\",\"iterations\":%u,\"checksum\":%llu,\"all_current\":true,\"bank_count\":48,\"logical_definition_bytes_per_check\":%llu,\"scoped_thread_user_100ns\":%llu,\"scoped_thread_kernel_100ns\":%llu,\"scoped_process_user_100ns\":%llu,\"scoped_process_kernel_100ns\":%llu,\"wall_qpc_ticks\":%llu,\"qpc_frequency\":%llu}\n",route,n,(unsigned long long)checksum,(unsigned long long)(48*sizeof(cwDef_t)),(unsigned long long)(t1[0]-t0[0]),(unsigned long long)(t1[1]-t0[1]),(unsigned long long)(p1[0]-p0[0]),(unsigned long long)(p1[1]-p0[1]),(unsigned long long)(b.QuadPart-a.QuadPart),(unsigned long long)f.QuadPart);
}
static int WRUnsigned(const char*s,unsigned*out){char*end;unsigned long v;if(!s||!*s||*s<'0'||*s>'9')return 0;v=strtoul(s,&end,10);if(*end||v>10000000ul)return 0;*out=(unsigned)v;return 1;}
int main(int argc,char**argv){unsigned start=0,count=(unsigned)sizeof(cwDef_t),n=0;int check=argc>=2&&!strcmp(argv[1],"check");if(check){if(argc!=2&&(argc!=4||!WRUnsigned(argv[2],&start)||!WRUnsigned(argv[3],&count)||!count||start>sizeof(cwDef_t)||count>sizeof(cwDef_t)-start))return 2;}else if(argc!=3||(strcmp(argv[1],"car")&&strcmp(argv[1],"mask"))||!WRUnsigned(argv[2],&n)||!n)return 2;WRLoad();WRPrime();WRLayout();if(check)WRCheck(start,count);else WRBenchmark(argv[1],n);return 0;}
