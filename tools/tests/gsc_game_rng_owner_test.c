/* Genuine public GAME RNG owner, with explicitly diagnostic ENGINE/Session services. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "cod1_gsc/gsc_float32_randomfloat.h"
#include "gsc_game_rng_owner_build.h"
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
_Static_assert(sizeof(void*)==4,"x86 public cut");
_Static_assert(sizeof(vmCvar_t)==272&&offsetof(vmCvar_t,handle)==0&&offsetof(vmCvar_t,modificationCount)==4&&offsetof(vmCvar_t,value)==8&&offsetof(vmCvar_t,integer)==12&&offsetof(vmCvar_t,string)==16,"actual reflected cvar layout");
_Static_assert(GT_SINGLE_PLAYER==2&&(CVAR_SERVERINFO|CVAR_LATCH)==36,"actual g_main row semantics");
_Static_assert(G_PRINT==0&&G_ERROR==1&&G_ENDGAME==2&&G_MILLISECONDS==3&&G_CVAR_REGISTER==4&&G_CVAR_VARIABLE_INTEGER_VALUE==7,"shared legacy syscall prefix");
extern void dllEntry(int(QDECL*)(int,...));
typedef struct {const char*name,*backend;unsigned index,seed,model_before,draws[12],out[4];int nd,no,refusals,callbacks,commits,reads,releases,start,advance,reentry,seed_published;char imports[32];int ni;uint64_t operations[4];unsigned bounds[4];char kinds[5];int times[4];} Case;
typedef struct {Case*c;GscSession*session;uint64_t id;int fault;char source[768],error[512];} Trial;
static Case c;static unsigned ordinal,model,clockSeed;static int saveFirst,saveSecond,saveReads,retireInClock;
static const GscEntityRef diagnosticRef={1,3,7};
static void check(int ok,const char*what){if(!ok){fprintf(stderr,"RNG_CHECK %s case=%s\n",what,c.name?c.name:"setup");exit(1);}}
static void imported(char ch){check(c.ni<31,"import log capacity");c.imports[c.ni++]=ch;c.imports[c.ni]=0;}
static int QDECL engine(int op,...){va_list a;int result=0;va_start(a,op);
 if(op==G_CVAR_REGISTER){vmCvar_t*value=va_arg(a,vmCvar_t*);const char*name=va_arg(a,const char*);const char*text=va_arg(a,const char*);int flags=va_arg(a,int);vmCvar_t response;
  check(value==&g_gametype&&!strcmp(name,"g_gametype")&&!strcmp(text,"0")&&flags==(CVAR_SERVERINFO|CVAR_LATCH),"exact public g_main cvar registration");
  memset(&response,0,sizeof(response));response.handle=1;response.modificationCount=1;response.value=2.0f;response.integer=GT_SINGLE_PLAYER;strcpy(response.string,"2");*value=response;check(!memcmp(value,&response,sizeof(response)),"complete reflected cvar reply");imported('R');
 }else if(op==G_CVAR_VARIABLE_INTEGER_VALUE){const char*name=va_arg(a,const char*);check(!strcmp(name,"savegame_loading")&&saveReads<2,"exact bounded save query");imported('C');result=saveReads++?saveSecond:saveFirst;
 }else if(op==G_MILLISECONDS){int32_t bits;imported('M');memcpy(&bits,&clockSeed,4);result=bits;if(retireInClock)G_Cod1EntityMapEnd();
 }else{fprintf(stderr,"RNG_UNEXPECTED_ENGINE_IMPORT %d\n",op);exit(91);}va_end(a);return result;
}
static void row(const char*name,const char*backend){memset(&c,0,sizeof(c));c.name=name;c.backend=backend;c.index=ordinal++;c.seed=clockSeed;c.model_before=model;c.start=c.advance=c.reentry=-1;}
static void emit(void){int i;check(level.time==0&&!level.restarted&&!G_Cod1MapEntities(),"cold actual GAME context stays uninitialized");
 printf("RNG_CASE {\"schema\":1,\"case\":%u,\"name\":\"%s\",\"backend\":\"%s\",\"epoch\":%llu,\"policy\":%d,\"ready\":%s,\"seed\":%u,\"seed_published\":%s,\"model_before\":%u,\"model_after\":%u,\"imports\":\"%s\",\"draws\":[",c.index,c.name,c.backend,(unsigned long long)G_Cod1EntityMapEpoch(),G_Cod1RngOwnerPolicy(),G_Cod1RngOwnerReady()?"true":"false",c.seed,c.seed_published?"true":"false",c.model_before,model,c.imports);
 for(i=0;i<c.nd;i++)printf("%s%u",i?",":"",c.draws[i]);printf("],\"outputs\":[");for(i=0;i<c.no;i++)printf("%s%u",i?",":"",c.out[i]);printf("],\"requests\":[");
 for(i=0;i<c.callbacks;i++)printf("%s{\"kind\":\"%c\",\"bound\":%u,\"operation\":%llu,\"now\":%d}",i?",":"",c.kinds[i],c.bounds[i],(unsigned long long)c.operations[i],c.times[i]);
 printf("],\"callbacks\":%d,\"commits\":%d,\"refusals\":%d,\"reads\":%d,\"releases\":%d,\"start\":%d,\"advance\":%d,\"reentry\":%d,\"GAME_time\":%d,\"GAME_restarted\":%d,\"GAME_MapEntities\":false}\n",c.callbacks,c.commits,c.refusals,c.reads,c.releases,c.start,c.advance,c.reentry,level.time,level.restarted);
}
static void resetMap(unsigned seed,int restart,int first,int second,int retire){G_Cod1RngOwnerEnd();G_Cod1EntityMapEnd();G_Cod1EntityMapBegin();check(G_Cod1EntityMapEpoch()!=0,"actual new public map epoch");clockSeed=seed;c.seed=seed;saveFirst=first;saveSecond=second;saveReads=0;retireInClock=retire;G_Cod1RngOwnerBegin(restart);
 if(G_Cod1RngOwnerReady()){c.seed_published=1;c.model_before=model=seed;}
}
static void observed(unsigned value){model=model*UINT32_C(214013)+UINT32_C(2531011);check(value==(model>>17),"independent LCG expected actual owner draw");check(c.nd<12,"actual draw log capacity");c.draws[c.nd++]=value;}
static unsigned one(void){uint32_t value=UINT32_C(0xdeadbeef);check(G_Cod1RngDraw15(&value),"actual public Draw15");observed(value);return value;}
static void pair(void){uint32_t a=UINT32_C(0xdeadbeef),b=UINT32_C(0xfeedface);check(G_Cod1RngDrawPair(&a,&b),"actual public DrawPair");observed(a);observed(b);}
static void refused(void){uint32_t a=UINT32_C(0xdeadbeef),b=UINT32_C(0xfeedface);check(!G_Cod1RngDraw15(&a)&&a==UINT32_C(0xdeadbeef),"Draw15 refusal preserves output");c.refusals++;check(!G_Cod1RngDrawPair(&a,&b)&&a==UINT32_C(0xdeadbeef)&&b==UINT32_C(0xfeedface),"DrawPair refusal preserves outputs");c.refusals++;}
static void primitives(void){uint32_t a;
 row("cold_refusal","owner");check(!G_Cod1EntityMapEpoch()&&!G_Cod1RngOwnerReady(),"actual static cold owner");refused();emit();
 row("first_epoch_begin","owner");G_Cod1EntityMapBegin();trap_Cvar_Register(&g_gametype,"g_gametype","0",CVAR_SERVERINFO|CVAR_LATCH);clockSeed=c.seed=UINT32_C(0x01234567);saveFirst=saveSecond=saveReads=retireInClock=0;G_Cod1RngOwnerBegin(0);check(G_Cod1RngOwnerReady(),"first actual owner admission");c.seed_published=1;c.model_before=model=clockSeed;check(!strcmp(c.imports,"RCMC"),"registration/save-clock-save order");emit();
 row("shared15_pair15","owner");one();pair();one();emit();
 row("aliased_pair_no_consume","owner");a=UINT32_C(0xdeadbeef);check(!G_Cod1RngDrawPair(&a,&a)&&a==UINT32_C(0xdeadbeef),"aliased pair refusal preserves output");c.refusals++;one();emit();
 row("same_epoch_begin_no_import","owner");G_Cod1RngOwnerBegin(0);check(!c.ni,"same epoch Begin no imports");one();emit();
 row("end_no_revive","owner");G_Cod1RngOwnerEnd();refused();G_Cod1RngOwnerBegin(0);check(!c.ni&&!G_Cod1RngOwnerReady(),"same epoch cannot revive retired owner");refused();emit();
 row("new_epoch_seed_highbit","owner");resetMap(UINT32_C(0xf1234567),0,0,0,0);check(G_Cod1RngOwnerReady(),"new epoch full DWORD seed");one();emit();
 row("restart1_seed","owner");resetMap(UINT32_C(0x81234567),1,0,0,0);check(G_Cod1RngOwnerReady(),"public restart1 new epoch seed");one();emit();
 row("save_loading_legacy","owner");resetMap(31,0,1,1,0);check(!G_Cod1RngOwnerReady()&&G_Cod1RngOwnerPolicy()==COD1_RNG_POLICY_LEGACY&&!strcmp(c.imports,"C"),"initial save loading remains legacy without clock");refused();emit();
 row("save_loading_retry_latched","owner");saveFirst=saveSecond=saveReads=0;G_Cod1RngOwnerBegin(0);check(!c.ni,"save refusal attempt remains latched");refused();emit();
 row("save_second_refused","owner");resetMap(43,0,0,1,0);check(!G_Cod1RngOwnerReady()&&!strcmp(c.imports,"CMC"),"second save refuses seed publication");refused();emit();
 row("save_second_retry_latched","owner");saveFirst=saveSecond=saveReads=0;G_Cod1RngOwnerBegin(0);check(!c.ni,"second-save attempt remains latched");refused();emit();
 row("invalid_restart_legacy","owner");resetMap(47,2,0,0,0);check(G_Cod1RngOwnerPolicy()==COD1_RNG_POLICY_LEGACY&&!c.ni,"unknown restart remains legacy");refused();emit();
 row("clock_map_end_retirement","owner");resetMap(UINT32_C(0xfedcba98),0,0,0,1);check(!G_Cod1EntityMapEpoch()&&!G_Cod1RngOwnerReady()&&!strcmp(c.imports,"CM"),"actual public MapEnd during clock retires admission");refused();emit();
 row("new_epoch_after_reentry","owner");resetMap(UINT32_C(0x8abcdef1),0,0,0,0);check(G_Cod1RngOwnerReady(),"fresh recovery after public retirement");one();emit();
}
static int validate(void*u,const GscEntityRef*r){(void)u;return r&&r->epoch==diagnosticRef.epoch&&r->slot==diagnosticRef.slot&&r->generation==diagnosticRef.generation;}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t size){(void)u;(void)e;(void)size;*found=!strcmp(n,"probe")&&!strcmp(k,"targetname");if(*found)*r=diagnosticRef;return 1;}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t size){Trial*t=u;(void)e;(void)size;check(validate(u,r)&&t->c==&c&&c.no<4,"diagnostic sink identity");memcpy(&c.out[c.no++],xyz,4);return 1;}
static int sessionFog(void*u,uint64_t id,int now,const GscFogEvent*v){(void)u;(void)id;(void)now;(void)v;check(0,"unexpected diagnostic fog");return 0;}
static int sessionQuery(void*u,uint64_t id,int now,GscNativeQuery*q,char*e,size_t size){(void)u;(void)id;(void)now;(void)q;(void)e;(void)size;check(0,"unexpected diagnostic query");return 0;}
static int intent(Trial*t,uint64_t id,int now,char kind,unsigned bound,uint64_t operation,unsigned*value){GscSessionSnapshot snap;int n=c.callbacks++;char error[256];check(n<4&&t->id==id&&operation==1,"actual Session id/native fresh operation");check(gsc_session_snapshot(t->session,&snap)&&snap.state==GSC_SESSION_RUNNING&&snap.session_id==id&&snap.busy&&snap.logical_ms==now,"actual running Session witness");c.kinds[n]=kind;c.bounds[n]=bound;c.operations[n]=operation;c.times[n]=now;
 if(t->fault==3)return 0;*value=one();c.commits++;if(t->fault==2)c.reentry=gsc_session_unload(t->session,t->id,error,sizeof(error));return 1;
}
static int sessionFloat(void*u,uint64_t id,int now,GscRandomFloatRequest*q,char*e,size_t size){Trial*t=u;unsigned v;(void)e;(void)size;check(q->bound_bits==UINT32_C(0x3f800000)&&q->draw15==UINT32_MAX,"typed float uses neutral genuine-owner transport");if(!intent(t,id,now,'f',q->bound_bits,q->operation_id,&v))return 0;q->draw15=v;if(t->fault==1)q->bound_bits^=1;return 1;}
static int sessionInt(void*u,uint64_t id,int now,GscRandomIntRequest*q,char*e,size_t size){Trial*t=u;unsigned v;(void)e;(void)size;check(q->bound==17&&q->draw15==UINT32_MAX,"integer unchanged transport");if(!intent(t,id,now,'i',(unsigned)q->bound,q->operation_id,&v))return 0;q->draw15=v;if(t->fault==4)q->operation_id++;return 1;}
static int readSource(void*u,const char*p,GscSessionSource*out,char*e,size_t size){Trial*t=u;(void)e;(void)size;check(!strcmp(p,"diagnostic/rng.gsc"),"authored source path");c.reads++;out->data=t->source;out->size=strlen(t->source);out->token=t;return 1;}
static void releaseSource(void*u,const GscSessionSource*s){Trial*t=u;check(s->token==t&&s->data==t->source&&s->size==strlen(t->source),"exact source lease");c.releases++;}
#include "gsc_game_rng_owner_factory.inc"
static void prepare(Trial*t,int stack,const char*body,int fault){GscModuleFloatArithmeticProfile profile={53,GSC_FLOAT_ROUND_NEAREST};memset(t,0,sizeof(*t));t->c=&c;t->fault=fault;check(snprintf(t->source,sizeof(t->source),"%sreport(v){e=getent(\"probe\",\"targetname\");e setorigin((v,0,0));}",body)>0,"authored source construction");t->session=makeSession(t);check(t->session!=NULL,"actual public dynamic float Session factory");check(gsc_session_select_float32_randomfloat(t->session,&profile,t->error,sizeof(t->error)),"explicit copied Session float32 profile");check(gsc_session_load(t->session,"diagnostic/rng.gsc",1,&t->id,t->error,sizeof(t->error)),"actual authored Session load/link");if(stack)check(gsc_session_select_stack_vm(t->session,t->id,t->error,sizeof(t->error)),"actual stack selection");}
static int start(Trial*t){return gsc_session_start(t->session,t->id,0,t->error,sizeof(t->error));}
static void destroy(Trial*t){check(gsc_session_destroy(t->session,t->error,sizeof(t->error)),"public Session destruction");t->session=NULL;}
static void sessions(int stack){static const char*names[]={"success_float","mixed_interleave_wait","late_bad_bound","late_unload","pre_draw_refusal","session_replacement","int_bad_operation"};int k;
 for(k=0;k<7;k++){Trial t,b;int fault=k==2?1:k==3?2:k==4?3:k==6?4:0;const char*body=k==1?"main(){report(randomint(17));wait 0.05;report(randomfloat(0.2));}":k==6?"main(){report(randomint(17));}":"main(){report(randomfloat(0.2));}";
  row(names[k],stack?"stack":"legacy");resetMap(UINT32_C(0x9abc0000)+c.index*UINT32_C(0x1021),0,0,0,0);check(G_Cod1RngOwnerReady(),"new actual owner for finite Session case");prepare(&t,stack,body,fault);c.start=start(&t);
  if(k==1){check(c.start&&c.no==1,"integer before actual wait");pair();c.advance=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));check(c.advance&&c.no==2,"float after actual wait resume");}
  else check(c.start==(k==0||k==5),"actual Session completion/refusal result");
  destroy(&t);if(k==5){prepare(&b,stack,body,0);check(start(&b),"replacement Session start");destroy(&b);}
  one();check(G_Cod1RngOwnerReady()&&!strcmp(c.imports,"CMC"),"Session lifecycle neither reseeds nor retires real owner");check(c.reads==c.releases,"source leases released once");if(k==3)check(c.reentry==0,"reentrant unload refuses and poisons outer operation");emit();
 }
}
int main(int argc,char**argv){(void)argv;if(argc!=1)return 2;dllEntry(engine);printf("RNG_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"harness_sanitized\":%s,\"GAME_objects\":60,\"GAME_source_ASan_recompile\":false,\"whole_GAME_ASan_coverage\":false,\"GAME_recompiled\":false,\"public_cvar_bytes\":%u,\"pointer_bytes\":%u,\"private_owner_access\":false,\"MapReady_or_Actor_authority\":false,\"live_GscTestRandomFloatSame\":false,\"GameInit_calls\":0,\"original_asset_access\":false}\n",RNG_BUILD_ID,RNG_CONFIGURATION,RNG_HARNESS_SANITIZED?"true":"false",(unsigned)sizeof(vmCvar_t),(unsigned)sizeof(void*));primitives();sessions(0);sessions(1);check(ordinal==29,"exact finite case count");G_Cod1RngOwnerEnd();G_Cod1EntityMapEnd();printf("RNG_RESULT {\"schema\":1,\"status\":\"passed\",\"cases\":29,\"owner_rows\":15,\"Session_rows\":14,\"full_GAME_tick_claim\":false,\"production_speed_claim\":false}\n");return 0;}
