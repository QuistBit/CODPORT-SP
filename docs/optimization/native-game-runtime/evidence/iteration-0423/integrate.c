#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_session.c"
static int EntityValidate(void*,const GscEntityRef*);
static int EntitySpawn(void*,const char*,const float*,GscEntityRef*,char*,size_t);
static int EntitySpawnWithFlags(void*,const char*,const float*,int32_t,GscEntityRef*,char*,size_t);
static int scenario,backend,live,map_live,calls,reads,releases;
static char source[3072],init[4096],error[512];
static unsigned char atr[2][100000];
static size_t sizes[2];
static GscEntityRef ref={77,144,3};
#define CHECK(b) do{if(!(b)){fprintf(stderr,"backend=%d case=%d calls=%d line=%d %s %s\n",backend,scenario,calls,__LINE__,#b,error);exit(2);}}while(0)
void G_Printf(const char*fmt,...){(void)fmt;}
static int map(uint64_t epoch){return map_live&&epoch==ref.epoch;}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t cap){
 *found=(!strcmp(n,"model")||!strcmp(n,"actor"))&&!strcmp(k,"targetname");if(*found){*r=ref;if(!strcmp(n,"actor"))r->slot++;}return 1;
}
static int record(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t cap){return 0;}
static const char face[]="SaySpecificDialogue(a,b,c,d){ v=0; result=1/v; }";
static int read_source(void*u,const char*path,GscSessionSource*out,char*e,size_t cap){
 if(!strcmp(path,"animscripts/face.gsc")){out->data=face;out->size=strlen(face);out->token=(void*)face;++reads;return 1;}
 if(!strcmp(path,"animscripts/scripted.gsc")){out->data=init;out->size=strlen(init);out->token=init;++reads;return 1;}
 if(strcmp(path,"diagnostic/tree.gsc"))return 0;
 out->data=source;out->size=strlen(source);out->token=(void*)source;++reads;return 1;
}
static void release_source(void*u,const GscSessionSource*s){CHECK(s->token==source||s->token==init||s->token==face);++releases;}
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

extern uint64_t taskSequence(const GscRuntime*);
static uint64_t before;
static int serial,observations,prefixes,starts,assoc,stops,validPlan,when;
static int EntityValidate(void*u,const GscEntityRef*r){
 return r->epoch==77&&r->generation==3&&(r->slot==144||r->slot==145);
}
static int EntitySpawn(void*u,const char*n,const float*p,GscEntityRef*out,char*e,size_t c){abort();}
static int EntitySpawnWithFlags(void*u,const char*n,const float*p,int32_t f,GscEntityRef*out,char*e,size_t c){abort();}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*out,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int developerOff(uint64_t stamp){return map_live&&stamp==780;}
static int plan(void*u,uint64_t epoch,uint64_t receipt){return validPlan&&epoch==77&&receipt==37;}
extern void observe(void),setup(int,uint64_t,uint64_t),finish(int);
extern uint64_t catalogId(const GscRuntime*);
extern const GscActorScriptedStartHost*G_Cod1ActorDirectStartHost(void);
extern const GscActorScriptedStartHost*G_Cod1ActorScriptedStartHost(void);
extern const GscActorScriptedStartHost*G_Cod1ActorExplicitStopHost(void);
static int inside,guards;
static int role(void*u,const GscEntityRef*r,uint64_t id){
 if(scenario>=20&&r->slot==145)observe();
 if(inside){
  SessionMapScripted*l=session_active_start;
  CHECK(l&&l->base.checking);
  CHECK(!gsc_session_scripted_start_owner(&l->start,&l->physical,session_map_start_current,(void*)session_start_sequence));
  ++guards;
 }
 return EntityValidate(u,r)&&id==(r->slot==145?serial:live);
}
static int present(void*u,const GscEntityRef*r,uint64_t*out,char*e,size_t c){
 ++observations;*out=r->slot==145?serial:live;
 if(scenario==5&&r->slot==145)return 0;
 if(scenario==6&&r->slot==145)++serial;
 return EntityValidate(u,r);
}
static int cert(const GscEntityRef*r,uint64_t id){return role(NULL,r,id)&&r->slot==145;}
static int checkanim(void*u,const GscEntityRef*r,uint64_t a,int32_t b,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int anim(void*u,const GscActorAnimationRequest*q,char*e,size_t c,int(*cur)(void*),void*p){abort();}
static int script(void*u,const GscEntityRef*r,const GscActorScriptStateCall*q,char*e,size_t c){abort();}
static int track(void*u,const GscEntityRef*r,const char*n,GscStringCastValue*v,char*e,size_t c){abort();}
static void claim(void*u,const GscEntityTreeRequest*q,GscEntityTreeCurrent cur,void*p){
 CHECK(cur(p,q)==1&&q->entity.slot==144&&q->now_ms+17000==when);
 CHECK(gsc_session_entity_tree_physical(u,q,cur,p,when,1));
 CHECK(!gsc_session_entity_tree_physical(u,q,cur,p,when,1));
}
static int association(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){
 before=taskSequence(((GscSession*)u)->runtime);
 CHECK(++assoc==1&&q->tree_index==2);claim(u,q,cur,p);return 1;
}
static int entity(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){
 claim(u,q,cur,p);
 if(q->method==GSC_ENTITY_NORMAL_START){
  CHECK(!strcmp(q->notify,"done")&&!strcmp(q->animation,"player_landing_roll")&&++calls==1);
  if(scenario==11)live=888;
 }else CHECK(q->method==GSC_ENTITY_NORMAL_STOP&&++stops==1);
 return 1;
}
static void args(const GscActorScriptedPrefixRequest*q,int n){
 CHECK(q->entity.slot==145&&q->now_ms==when&&q->argc==n&&!strcmp(q->notify,"act"));
 CHECK(!strcmp(q->animation.tree,"generic_human")&&!strcmp(q->animation.name,"crouch2prone_gunsupport"));
 CHECK(q->origin_bits[0]==0x3f800000&&q->angles_bits[2]==0x40c00000);
 if(n==6)CHECK(q->root_present&&!strcmp(q->root.name,"body"));
}
static int prefix(void*u,const GscActorScriptedPrefixRequest*q,GscEntityExecutionCertificate*out,int*admit,char*e,size_t c,int(*cur)(void*),void*p){
 CHECK(taskSequence(((GscSession*)u)->runtime)==before);
 CHECK(++prefixes==1&&cur(p)==1);args(q,4);
 out->owner=q->entity;out->serial=serial+(scenario==3);out->current=cert;
 *admit=scenario==1;
 if(scenario==4)++serial;
 if(scenario==10)validPlan=0;
 return scenario!=2;
}
static int (*lastCurrent)(void*);
static void *lastToken;
static int fake(void*x){return 1;}
static int direct(void*u,const GscActorScriptedPrefixRequest*q,char*e,size_t c,int(*cur)(void*),void*p){
 GscActorScriptedPrefixRequest copy=*q;
 GscActorScriptedStartHost host={u,direct},wrong={NULL,direct};
 SessionMapScripted*l=session_active_start;
 CHECK(taskSequence(((GscSession*)u)->runtime)==before+(scenario<13));
 CHECK(++starts<=2&&cur(p)==1);args(q,6);
 CHECK(l&&l->base.s==u&&l->logical.now_ms==when-17000);
 CHECK(!gsc_session_scripted_start_owner(&host,q,cur,p));
 CHECK(!gsc_session_scripted_start_claim(&wrong,q,cur,p));
 CHECK(!gsc_session_scripted_start_claim(&host,&copy,cur,p));
 CHECK(!gsc_session_scripted_start_claim(&host,l->input,cur,p));
 CHECK(!gsc_session_scripted_start_claim(&host,q,fake,p));
 CHECK(!gsc_session_scripted_start_claim(&host,q,cur,NULL));
 if(lastToken){
  CHECK(lastToken!=p&&!lastCurrent(lastToken));
  CHECK(!gsc_session_scripted_start_claim(&host,q,cur,lastToken));
 }
 CHECK(!gsc_runtime_scripted_start_owner(l->base.r,&l->logical,l->base.current,l->base.context));
 CHECK(!gsc_runtime_scripted_start_owner(l->base.r,l->input,fake,l->base.context));
 CHECK(!gsc_runtime_scripted_start_owner(l->base.r,l->input,l->base.current,p));
 CHECK(gsc_session_scripted_start_claim(&host,q,cur,p)==serial);
 CHECK(!gsc_session_scripted_start_claim(&host,q,cur,p));
 CHECK(gsc_session_scripted_start_owner(&host,q,cur,p)==serial);
 CHECK(!gsc_session_scripted_start_owner(&host,&copy,cur,p));
 lastCurrent=cur;lastToken=p;
 inside=1;
 if(scenario==9)++serial;
 if(scenario==12)((GscActorScriptedPrefixRequest*)q)->now_ms++;
 if(scenario==15)validPlan=0;
 if(scenario==16)((GscSession*)u)->view.last_host_ms++;
 if(scenario==17)((GscActorScriptedPrefixRequest*)q)->entity.generation++;
 if(scenario==18)((GscActorScriptedPrefixRequest*)l->input)->notify[0]='x';
 if(scenario==19)((GscSession*)u)->r243_scripted_start.user=NULL;
 int expected=scenario!=9&&scenario!=12&&scenario<15;
 CHECK(cur(p)==expected);
 CHECK(gsc_session_scripted_start_owner(&host,q,cur,p)==(expected?serial:0));
 inside=0;
 return 1;
}
static void run(void){
 GscSessionMapAnimationSelection selection={0};
 GscPlayerNativeHost p={NULL,player};
 GscActorPresenceHost presence={NULL,present,role};
 GscActorAnimationHost an={NULL,checkanim,anim};
 GscActorScriptStateHost st={NULL,script,track};
 GscActorScriptedPrefixHost a={NULL,prefix};
 GscActorScriptedStartHost b={NULL,direct};
 GscEntityTreeHost t={NULL,association,entity};
 uint64_t id=0,gen=0;int j,ok=1;
 GscSession*s;
 calls=reads=releases=observations=prefixes=starts=assoc=stops=live=0;
 map_live=validPlan=1;serial=901;*error=0;
 strcpy(source,"#using_animtree(\"generic_human\");\nmain(){wait 0.05;"
  "a=getent(\"actor\",\"targetname\");t=getent(\"model\",\"targetname\");model(t);");
 if(scenario>=55){
  if(scenario==56)strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%training_moody_dialogue_idle1,\"normal\",%body);"
   "a startscriptedanim(\"again\",(9,2,3),(4,5,6),%training_moody_dialogue_idle1,\"normal\",%body);");
  else{
   strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);");
   if(scenario==55||scenario==62||scenario==65)strcat(source,"a stopanimscripted();");
   else strcat(source,"a startscriptedanim(\"again\",(9,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);");
  }
 }else if(scenario>=33){
  if(scenario==36)strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%training_moody_dialogue_idle1,\"normal\",%body);");
  else if(scenario!=37&&scenario!=38&&scenario!=47&&scenario!=49)
   strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);");
  if(scenario<50||scenario==54)strcat(source,"a stopanimscripted();");
  if(scenario==39)strcat(source,"a stopanimscripted();");
  if(scenario==40)strcat(source,"a startscriptedanim(\"again\",(9,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);");
 }else if(scenario>=20)strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);"
 "a startscriptedanim(\"again\",(9,2,3),(4,5,6),%training_moody_waving_Imuphere,\"normal\",%body);");
 else if(scenario>=13){strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%crouch2prone_gunsupport,\"normal\",%body);");if(scenario==14)strcat(source,"a startscriptedanim(\"act\",(1,2,3),(4,5,6),%crouch2prone_gunsupport,\"normal\",%body);");}
 else if(scenario==7)strcat(source,"t startscriptedanim(\"act\",(1,2,3),(4,5,6),%crouch2prone_gunsupport,\"normal\",%body);");
 else if(scenario==8)strcat(source,"a stopanimscripted();");
 else strcat(source,"a animscripted(\"act\",(1,2,3),(4,5,6),%crouch2prone_gunsupport);"
  "a startscriptedanim(a.codeScripted[\"notifyName\"],a.codeScripted[\"origin\"],a.codeScripted[\"angles\"],"
  "a.codeScripted[\"anim\"],a.codeScripted[\"animMode\"],a.codeScripted[\"root\"]);");
 strcat(source,"}\n#using_animtree(\"animation_rig_parachute\");\nmodel(t){t useAnimTree(#animtree);"
  "t animscripted(\"done\",(1,2,3),(4,5,6),%player_landing_roll);t stopanimscripted();}");
 CHECK((s=make())!=NULL);t.user=a.user=b.user=s;if(scenario>=20)b=*(scenario==30||scenario==31?G_Cod1ActorScriptedStartHost():G_Cod1ActorDirectStartHost());
 CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 selection.map_certificate.receipt=77;selection.map_certificate.current=map;
 CHECK(gsc_session_select_root_map(s,&selection.map_certificate,error,sizeof(error)));
 CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
 CHECK(gsc_session_select_map_actor_presence(s,&presence,error,sizeof(error)));
 selection.names.count=2;
 strcpy(selection.names.names[0],"generic_human");strcpy(selection.names.names[1],"animation_rig_parachute");
 for(j=0;j<2;j++){selection.catalogs[j].atr_bytes=atr[j];selection.catalogs[j].atr_size=sizes[j];}
 CHECK(gsc_session_select_map_animation_namespace(s,&selection,error,sizeof(error)));
 GscDeveloperScriptSelection off={0,{780,developerOff}};
 CHECK(gsc_session_select_map_developer_script(s,&off,error,sizeof(error)));
 CHECK(gsc_session_select_entity_tree(s,&t,error,sizeof(error)));
 /* Controlled Actor declarations, not BSP construction. */
 s->actor_program_enabled=s->map_actor_program_enabled=1;s->actor_program.epoch=77;
 s->actor_program.receipt=37;s->actor_program.current=plan;
 CHECK(gsc_session_select_map_actor_animations(s,&an,error,sizeof(error)));
 CHECK(!gsc_session_select_map_scripted_pair(s,&a,&b,error,sizeof(error)));
 CHECK(gsc_session_select_map_script_state(s,&st,error,sizeof(error)));
 CHECK(!gsc_session_select_map_scripted_stop(s,G_Cod1ActorExplicitStopHost(),error,sizeof(error)));
 CHECK(gsc_session_select_map_scripted_pair(s,&a,&b,error,sizeof(error)));
 if(scenario>=33){
  CHECK(!gsc_session_select_map_scripted_stop(s,&b,error,sizeof(error)));
  CHECK(gsc_session_select_map_scripted_stop(s,G_Cod1ActorExplicitStopHost(),error,sizeof(error)));
  CHECK(!gsc_session_select_map_scripted_stop(s,G_Cod1ActorExplicitStopHost(),error,sizeof(error)));
 }
 CHECK(!gsc_session_select_map_scripted_pair(s,&a,&b,error,sizeof(error)));
 s->actor_program_enabled=s->map_actor_program_enabled=0;
 CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
 CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
 if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 CHECK(gsc_session_start(s,id,17000,error,sizeof(error)));
 CHECK(!calls&&!prefixes&&!starts&&reads==3&&releases==3);
 s->actor_program_enabled=s->map_actor_program_enabled=s->actor_bootstrap_enabled=1;
 s->actor_bootstrap.map_certificate=selection.map_certificate;
 if(scenario>=20)setup(scenario,gsc_runtime_instance_identity(s->runtime),catalogId(s->runtime));
 for(when=17050;when<=17150&&ok&&s->view.state==GSC_SESSION_RUNNING;when+=50){
  ok=gsc_session_r237_frame_begin(s,id,when,&gen,error,sizeof(error))&&
     gsc_session_r237_run_current_bucket(s,id,gen,error,sizeof(error))&&
     gsc_session_r237_advance_exclusive(s,id,gen,error,sizeof(error));
 }
 printf("vm=%d case=%d ok=%d roles=%d model=%d/%d/%d prefix=%d direct=%d%s%s\n",backend,scenario,ok,observations,assoc,calls,stops,prefixes,starts,*error?" ":"",error);
 if(scenario>=20)finish(ok);
 CHECK(ok==(scenario<2||scenario==13||scenario==14||scenario==20||(scenario>=33&&scenario<=40)||(scenario>=49&&scenario<=57)||scenario==65));if(ok)CHECK(s->view.state==GSC_SESSION_COMPLETED);
 CHECK(assoc==1&&calls==1&&stops==(scenario!=11));
 CHECK(prefixes==(scenario<5||scenario==9||scenario==10||scenario==12));
 CHECK(starts==(scenario>=20?0:scenario==14?2:(scenario>=13||scenario<2||scenario==9||scenario==12)));
 CHECK(!session_active_start);
 if(lastToken)CHECK(!lastCurrent(lastToken));
 CHECK(gsc_session_destroy(s,error,sizeof(error)));
}
static size_t input(const char*name,void*b,size_t n){
 FILE*f=fopen(name,"rb");size_t got;CHECK(f);got=fread(b,1,n,f);CHECK(got&&feof(f));fclose(f);return got;
}
int main(void){
 sizes[0]=input("../iteration-0418/human.atr",atr[0],sizeof(atr[0]));sizes[1]=input("../iteration-0418/other.atr",atr[1],sizeof(atr[1]));
 input("../iteration-0418/scripted.txt",init,sizeof(init));
 for(backend=0;backend<2;backend++)for(scenario=0;scenario<66;scenario++)run();
 CHECK(guards>0);printf("checked_in_callback=%d tokens=%u\n",guards,(unsigned)session_start_sequence);
 return 0;
}
