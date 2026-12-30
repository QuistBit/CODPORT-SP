#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.c"
static int EntityValidate(void*,const GscEntityRef*);
static int EntitySpawn(void*,const char*,const float*,GscEntityRef*,char*,size_t);
static int EntitySpawnWithFlags(void*,const char*,const float*,int32_t,GscEntityRef*,char*,size_t);
static int scenario,backend,live,map_live,calls,reads,releases;
static char source[3072],error[512];
static unsigned char atr[2][100000];
static size_t sizes[2];
static GscEntityRef ref={77,144,3};
#define CHECK(b) do{if(!(b)){fprintf(stderr,"backend=%d case=%d calls=%d line=%d %s %s\n",backend,scenario,calls,__LINE__,#b,error);exit(2);}}while(0)
void G_Printf(const char*fmt,...){(void)fmt;}
static int map(uint64_t epoch){return map_live&&epoch==ref.epoch;}
static char seen[4];static int when,at[3];
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 CHECK(calls<3&&strlen(n)==1);seen[calls]=*n;at[calls++]=when;*found=1;*r=ref;return 1;
}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t cap){return 0;}
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){
 if(strcmp(path,"diagnostic/tree.gsc"))return 0;
 out->data=source;out->size=strlen(source);out->token=(void*)source;++reads;return 1;
}
static void release_source(void*u,const GscSessionSource*s){CHECK(s->token==source);++releases;}
static int fog(void*u,uint64_t i,int now,const GscFogEvent*v){return 0;}
static int query(void*u,uint64_t i,int now,GscNativeQuery*q,char*e,size_t cap){return 0;}
static int gate(void*u,uint64_t i,int now,int k,int ph,int*enabled,char*e,size_t cap){return 0;}
static int emit(void*u,uint64_t i,int now,const GscConsoleEvent*v,char*e,size_t cap){return 0;}
static int draw(void*u,uint64_t i,int now,GscRandomFloatRequest*q,char*e,size_t cap){return 0;}
static int noPose(void*u,const GscEntityRef*r,float*out,char*e,size_t cap){abort();return 0;}
static int noTurn(void*u,const GscEntityRef*r,const float*in,char*e,size_t cap){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*r,const char*n,char*e,size_t c){abort();}
static GscSession *make(void){
 GscEntityHost entities={NULL,lookup,record,EntityValidate,EntitySpawn,EntitySpawnWithFlags};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 controls.setorigin=record;access.setmodel=EntitySetModel;access.getorigin=access.getangles=noPose;access.setangles=noTurn;
 return gsc_session_create_with_dynamic_randomfloat(&host,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    &native,NULL,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}

static int EntityValidate(void*u,const GscEntityRef*r){
 return r->epoch==77&&r->generation==3&&(r->slot==144||r->slot==145);
}
static int EntitySpawn(void*u,const char*n,const float*p,GscEntityRef*out,char*e,size_t c){abort();}
static int EntitySpawnWithFlags(void*u,const char*n,const float*p,int32_t f,GscEntityRef*out,char*e,size_t c){abort();}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int developerOff(uint64_t stamp){return map_live&&stamp==780;}

static void run(void){
 GscSessionMapAnimationSelection selection={0};
 GscPlayerNativeHost p={NULL,player};
 uint64_t id=0,gen=0;int j,ok=1;
 GscSession*s;
 calls=reads=releases=0;map_live=1;*error=0;memset(seen,0,sizeof(seen));memset(at,0,sizeof(at));
 /* Authored control-flow witness with one suspension per branch.
  * A = conditional call, D = developer marker, B = later ordinary call. */
 sprintf(source,"main(){wait 0.05; if(%d) transition(\"A\"); else %s /# t=getent(\"D\",\"targetname\"); #/ transition(\"B\");%s}"
  "\ntransition(label){t=getent(label,\"targetname\"); wait 0.05;}",scenario&1,scenario&2?"{":"",scenario&2?"}":"");
 CHECK((s=make())!=NULL);
 CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 selection.map_certificate.receipt=77;selection.map_certificate.current=map;
 CHECK(gsc_session_select_root_map(s,&selection.map_certificate,error,sizeof(error)));
 CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
 selection.names.count=2;
 strcpy(selection.names.names[0],"generic_human");strcpy(selection.names.names[1],"animation_rig_parachute");
 for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
 CHECK(gsc_session_select_map_animation_namespace(s,&selection,error,sizeof(error)));
 GscDeveloperScriptSelection off={0,{780,developerOff}};
 CHECK(gsc_session_select_map_developer_script(s,&off,error,sizeof(error)));
 CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
 CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
 if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 CHECK(gsc_session_start(s,id,17000,error,sizeof(error)));
 for(when=17050;when<=17350&&ok&&s->view.state==GSC_SESSION_RUNNING;when+=50){
  ok=gsc_session_r237_frame_begin(s,id,when,&gen,error,sizeof(error))&&
     gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
     gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
 }
 CHECK(ok&&reads==1&&releases==1&&s->view.state==GSC_SESSION_COMPLETED);
 CHECK(!strcmp(seen,scenario==3?"A":scenario==1?"AB":"B"));
 if(scenario==1)CHECK(at[1]==at[0]+50);
 printf("vm=%d condition=%d braces=%d calls=%s times=%d/%d\n",backend,scenario&1,!!(scenario&2),seen,at[0],at[1]);
 CHECK(gsc_session_destroy(s,error,sizeof(error)));
}
static size_t input(const char*name,void*b,size_t n){
 FILE*f=fopen(name,"rb");size_t got;CHECK(f);got=fread(b,1,n,f);CHECK(got&&feof(f));fclose(f);return got;
}
int main(void){
 sizes[0]=input("../iteration-0418/human.atr",atr[0],sizeof(atr[0]));sizes[1]=input("../iteration-0418/other.atr",atr[1],sizeof(atr[1]));
 for(backend=0;backend<2;backend++)for(scenario=0;scenario<4;scenario++)run();
 return 0;
}
