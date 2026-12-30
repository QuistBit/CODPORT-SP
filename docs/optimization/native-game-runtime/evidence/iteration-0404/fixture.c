/* Normal public Session API. Only the VFS, entity and receiving service are controlled. */
#include "gsc_session.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int scenario,backend,live,map_live,calls,reads,releases;
static char source[1024],error[512];
static unsigned char atr[2][4096];
static size_t sizes[2];
static GscEntityRef ref={77,144,3};
static GscEntityTreeRequest first;
static GscSession *session;
static uint64_t id;
#define CHECK(b) do{if(!(b)){fprintf(stderr,"backend=%d case=%d calls=%d line=%d %s %s\n",backend,scenario,calls,__LINE__,#b,error);exit(2);}}while(0)
void G_Printf(const char*fmt,...){(void)fmt;}
static int map(uint64_t epoch){return map_live&&epoch==77;}
static int valid(void*u,const GscEntityRef*r){return live&&!memcmp(r,&ref,sizeof(ref));}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 *found=!strcmp(n,"probe")&&!strcmp(k,"targetname");if(*found)*r=ref;return 1;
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
static GscSession *make(void){
 GscEntityHost entities={NULL,lookup,record,valid};GscEntityAccessHost access={0};GscEntityControlHost controls={0};
 GscSessionHost host={1,NULL,read_source,release_source,fog};
 GscSessionConsoleHost console={NULL,gate,emit,emit};GscSessionNativeQueryHost native={NULL,query};
 GscSessionRandomFloatHost randomfloat={NULL,draw};
 controls.setorigin=record;
 return gsc_session_create_with_dynamic_randomfloat(&host,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    &native,NULL,NULL,NULL,&randomfloat,NULL,NULL,error,sizeof(error));
}
static int receive(void*u,const GscEntityTreeRequest*q,char*e,size_t cap,GscEntityTreeCurrent current,void*ctx){
 GscEntityTreeRequest copy=*q;
 CHECK(u==session&&current(ctx,q)&&!current(ctx,&copy)&&valid(u,&q->entity));
 CHECK(q->runtime_identity&&q->catalog_identity);
 ++calls;
 if(calls<=2){
  CHECK(q->method==GSC_ANIMATION_USE_TREE&&q->tree_index==1&&!strcmp(q->tree,"animation_rig_parachute")&&
        q->declared_count==15&&q->definition_identity&&q->now_ms==(calls-1)*50);
  if(calls==1)first=*q;
  else CHECK(q->definition_identity==first.definition_identity);
 }else if(calls==3){
  CHECK(q->method==GSC_ANIMATION_USE_TREE&&q->tree_index==2&&q->declared_count==5&&
        !strcmp(q->tree,"c47")&&q->definition_identity&&q->definition_identity!=first.definition_identity);
 }else CHECK(q->method==GSC_ANIMATION_STOP_USE_TREE&&!q->tree_index&&!q->declared_count&&!q->tree[0]&&!q->definition_identity);
 if(calls>1)CHECK(q->catalog_identity==first.catalog_identity&&q->runtime_identity==first.runtime_identity&&q->now_ms==50);
 if(scenario==1)return 0;
 if(scenario==2){live=0;return 1;}
 if(scenario==3){map_live=0;return 1;}
 if(scenario==4){((GscEntityTreeRequest*)q)->tree_index=2;CHECK(!current(ctx,q));return 1;}
 if(scenario==5)return 2;
 return current(ctx,q);
}
static void run(void){
 GscSessionMapAnimationSelection selection={0};
 GscMapExecutionCertificate cert={77,map};
 GscEntityTreeHost host={NULL,receive};
 GscSessionSnapshot view;
 const char*script="x=#animtree;t useAnimTree(x);wait 0.05;t useanimtree(x);t useAnimTree(second());t stopuseanimtree();t stopUseAnimTree();";
 int prepared,started=0,advanced=0,j;
 calls=reads=releases=0;live=map_live=1;error[0]=0;id=0;
 CHECK((session=make())!=NULL);
 host.user=session;
 CHECK(!gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
 CHECK(gsc_session_select_root_map(session,&cert,error,sizeof(error)));
 selection.map_certificate=cert;selection.names.count=2;
 strcpy(selection.names.names[0],"animation_rig_parachute");strcpy(selection.names.names[1],"c47");
 for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
 CHECK(gsc_session_select_map_animation_namespace(session,&selection,error,sizeof(error)));
 if(scenario!=6){
  CHECK(gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
  CHECK(!gsc_session_select_entity_tree(session,&host,error,sizeof(error)));
 }
 if(scenario==7)script="t useAnimTree(%player_landing_roll);";
 if(scenario==8)script="t setTurretAnim(%player_landing_roll);";
 if(scenario==9)script="t stopUseAnimTree(1);";
 if(scenario==10)script="x=1;t useAnimTree(x);";
 if(scenario==11)script="t useAnimTree(#animtree);";
 snprintf(source,sizeof(source),"#using_animtree(\"animation_rig_parachute\");\nmain(){t=getent(\"probe\",\"targetname\");%s}\n"
          "#using_animtree(\"c47\");\nsecond(){return #animtree;}",script);
 prepared=gsc_session_prepare_program(session,"diagnostic/tree.gsc",1,&id,error,sizeof(error));
 if(prepared)prepared=gsc_session_prepare_runtime(session,id,error,sizeof(error));
 if(prepared){
  if(backend)CHECK(gsc_session_select_stack_vm(session,id,error,sizeof(error)));
  if(scenario==11)live=0;
  started=gsc_session_start(session,id,17000,error,sizeof(error));
  if(started)advanced=gsc_session_advance(session,id,17050,error,sizeof(error));
 }
 CHECK(gsc_session_snapshot(session,&view)&&reads&&reads==releases);
 if(scenario==0)CHECK(started&&advanced&&calls==5&&view.state==GSC_SESSION_COMPLETED);
 else if(scenario<=5)CHECK(prepared&&!started&&calls==1);
 else CHECK(!started&&!calls);
 printf("backend=%d case=%d prepared=%d started=%d advanced=%d calls=%d\n",backend,scenario,prepared,started,advanced,calls);
 CHECK(gsc_session_destroy(session,error,sizeof(error)));
}
int main(void){
 int n;
 for(n=0;n<2;n++){
  FILE*f=fopen(n?"second.atr":"first.atr","rb");
  CHECK(f);sizes[n]=fread(atr[n],1,sizeof(atr[n]),f);CHECK(sizes[n]&&feof(f));fclose(f);
 }
 for(backend=0;backend<2;backend++)for(scenario=0;scenario<12;scenario++)run();
 return 0;
}
