/* Test-only export alias around the actual eight-int GAME vmMain. Normal
 * calls preserve arguments/return; console recognition adds a pure Argv read.
 * No production function body, Engine import or actor authority is replaced. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor.h"
#include "g_cod1_turret.h"
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "actor_engine_observer_build.h"
_Static_assert(sizeof(void*)==4&&sizeof(int)==4,"original x86 GAME ABI");
int vmMain(int,int,int,int,int,int,int,int);
typedef struct{cod1ActorReservationView_t views[32],afterViews[32];GscEntityRef refs[MAX_GENTITIES],afterRefs[MAX_GENTITIES];int valid[MAX_GENTITIES],afterValid[MAX_GENTITIES];cod1ActorPoolSnapshot_t pool,afterPool;char json[16384];size_t used;int overflow;}ObserverWork;
static ObserverWork work;
static int observing;
static void append(const char*fmt,...){int n;va_list v;if(work.overflow)return;va_start(v,fmt);n=vsnprintf(work.json+work.used,sizeof(work.json)-work.used,fmt,v);va_end(v);if(n<0||(size_t)n>=sizeof(work.json)-work.used){work.overflow=1;return;}work.used+=(size_t)n;}
static void quoted(const char*s){const unsigned char*p=(const unsigned char*)s;append("\"");for(;*p;++p){if(*p=='"'||*p=='\\')append("\\%c",*p);else if(*p<32||*p>126)append("\\u%04x",*p);else append("%c",*p);}append("\"");}
static void print_chunks(const char*s,size_t n){char chunk[3001];size_t at=0;while(at<n){size_t take=n-at;if(take>3000)take=3000;memcpy(chunk,s+at,take);chunk[take]=0;trap_Printf(chunk);at+=take;}}
static int refused(const char*reason){char line[256];snprintf(line,sizeof(line),"NGR_OBSERVER_REFUSED {\"schema\":1,\"build_id\":\"%s\",\"reason\":\"%s\"}\n",OBSERVER_BUILD_ID,reason);trap_Printf(line);return 1;}
static int label_ok(const char*s){unsigned n=0;if(!*s)return 0;for(;*s;++s,++n)if(n>=32||!((*s>='a'&&*s<='z')||(*s>='A'&&*s<='Z')||(*s>='0'&&*s<='9')||*s=='_'||*s=='-'))return 0;return 1;}
static void capture_entities(int count,GscEntityRef*refs,int*valid,int*captured,int*validated){int k;const GscEntityHost*h=G_Cod1EntityHost();*captured=*validated=0;for(k=0;k<count;++k){if(G_Cod1EntityCapture(g_entities+k,refs+k)){++*captured;valid[k]=h&&h->validate?h->validate(h->user,refs+k):0;if(valid[k])++*validated;}}}
static int observe(void){char label[64],map[64],error[256];uint64_t epoch;int count,mapAvailable,ready,collected,poolRead,poolAfter,collectedAfter,captured,validated,afterCaptured,afterValidated,unchanged=1,currentCount=0,readCount=0;size_t used=0,afterUsed=0,k;
 if(trap_Argc()!=2)return refused("argc");memset(label,0,sizeof(label));trap_Argv(1,label,sizeof(label));label[sizeof(label)-1]=0;if(!label_ok(label))return refused("label");if(observing)return refused("reentry");observing=1;
 memset(map,0,sizeof(map));trap_Cvar_VariableStringBuffer("mapname",map,sizeof(map));map[sizeof(map)-1]=0;
 memset(&work,0,sizeof(work));epoch=G_Cod1EntityMapEpoch();count=level.num_entities;mapAvailable=!!G_Cod1MapEntities();if(count<0||count>MAX_GENTITIES){observing=0;return refused("state_bounds");}ready=!!G_Cod1EntityCollectionReady(epoch,count);
 capture_entities(count,work.refs,work.valid,&captured,&validated);poolRead=G_Cod1ActorReadPool(&work.pool,error,sizeof(error));collected=G_Cod1ActorCollectReservations(work.views,32,&used,error,sizeof(error));if(used>32){observing=0;return refused("state_bounds");}
 append("NGR_OBSERVER_STATE {\"schema\":1,\"label\":");quoted(label);append(",\"build_id\":\"%s\",\"mapname\":",OBSERVER_BUILD_ID);quoted(map);
 append(",\"map_epoch\":%llu,\"map_available\":%s,\"collection_ready\":%s,\"entity_count\":%d,\"captured_entities\":%d,\"validated_entities\":%d,\"collect_status\":%s,\"lease_count\":%d,\"pool_read_status\":%s,\"pool_actors\":%d,\"pool_sentients\":%d,\"actors\":[",(unsigned long long)epoch,mapAvailable?"true":"false",ready?"true":"false",count,captured,validated,collected?"true":"false",collected?(int)used:-1,poolRead?"true":"false",poolRead?(int)work.pool.actorReserved:-1,poolRead?(int)work.pool.sentientReserved:-1);
 for(k=0;collected&&k<used;++k){cod1ActorLeaseSnapshot_t before,after;int current,read,readAfter,generic;const cod1ActorReservationView_t*r=work.views+k;memset(&before,0,sizeof(before));memset(&after,0,sizeof(after));current=!!G_Cod1ActorLeaseCurrent(&r->lease);read=G_Cod1ActorReadLease(&r->lease,&before,error,sizeof(error));generic=G_Cod1ActorGenericPresent(&r->lease.entity);readAfter=G_Cod1ActorReadLease(&r->lease,&after,error,sizeof(error));if(read!=readAfter||memcmp(&before,&after,sizeof(before)))unchanged=0;currentCount+=current;readCount+=read!=0;
  append("%s{\"slot\":%u,\"generation\":%u,\"actor_index\":%u,\"lease_serial\":%llu,\"lease_current\":%s,\"lease_read\":%s,\"alive\":%d,\"initialized\":%d,\"native_data_initialized\":%d,\"dobj_present\":%d,\"dobj_busy\":",k?",":"",r->lease.entity.slot,r->lease.entity.generation,r->lease.actorIndex,(unsigned long long)r->lease.serial,current?"true":"false",read?"true":"false",r->alive,r->initialized,r->nativeDataInitialized,read?before.dobj.present:-1);
  if(read)append("%llu",(unsigned long long)before.dobj.busy);else append("-1");append(",\"dobj_models\":%d,\"dobj_topology\":",read?(int)before.dobj.summary.modelCount:-1);if(read)append("%llu",(unsigned long long)before.dobj.summary.topologySerial);else append("-1");append(",\"generic_present\":%d}",generic);
 }
 capture_entities(count,work.afterRefs,work.afterValid,&afterCaptured,&afterValidated);poolAfter=G_Cod1ActorReadPool(&work.afterPool,error,sizeof(error));collectedAfter=G_Cod1ActorCollectReservations(work.afterViews,32,&afterUsed,error,sizeof(error));
 if(epoch!=G_Cod1EntityMapEpoch()||count!=level.num_entities||mapAvailable!=!!G_Cod1MapEntities()||ready!=!!G_Cod1EntityCollectionReady(epoch,count)||captured!=afterCaptured||validated!=afterValidated||memcmp(work.refs,work.afterRefs,sizeof(work.refs))||memcmp(work.valid,work.afterValid,sizeof(work.valid))||poolRead!=poolAfter||memcmp(&work.pool,&work.afterPool,sizeof(work.pool))||collected!=collectedAfter||used!=afterUsed||(collected&&memcmp(work.views,work.afterViews,used*sizeof(*work.views))))unchanged=0;
 append("],\"lease_current_count\":%d,\"lease_read_count\":%d,\"snapshots_unchanged\":%s,\"read_only_scope\":\"public-lease-pool-snapshots\"}\n",currentCount,readCount,unchanged?"true":"false");
 if(work.overflow){observing=0;return refused("output_capacity");}
 /* All GAME queries and equality checks end before the first print callback.
  * Com_Printf caps one message at4096; chunks preserve one complete JSON line. */
 print_chunks(work.json,work.used);observing=0;return 1;
}
int QDECL ObserverVmMain(int command,int arg0,int arg1,int arg2,int arg3,int arg4,int arg5,int arg6){
 if(command==GAME_CONSOLE_COMMAND){char name[64];memset(name,0,sizeof(name));trap_Argv(0,name,sizeof(name));name[sizeof(name)-1]=0;if(!strcmp(name,"ngr_observer_state"))return observe();}
 return vmMain(command,arg0,arg1,arg2,arg3,arg4,arg5,arg6);
}
