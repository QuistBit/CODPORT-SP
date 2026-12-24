/* Linked GSC execution with the installed animation tables, queue init,
 * scripted main and note handlers. Controlled inputs are two script models
 * or one initialized Actor and one model, a parent transform, a script
 * consumer tick, random draw and event times. No physical clip or AI tick. */
#include "gsc_fixture.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <io.h>

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int aiEnabled;
static int now,stack,mode,commands,finished,rolls,checkpoints;
static GscRuntime *rt;
static char error[1024];
#define MUST(x) do{if(!(x)){fprintf(stderr,"%d stack=%d mode=%d ai=%d t=%d cmds=%d %s %s %s\n",\
 __LINE__,stack,mode,aiEnabled,now,commands,#x,error,rt?gsc_runtime_error(rt):"");abort();}}while(0)
static const GscEntityRef anchor={51,9,1},body={51,10,3},rig={51,11,5};
static int cert(uint64_t e){return e==51;}
static GscMapExecutionCertificate map={51,cert};
static int same(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int valid(void*u,const GscEntityRef*e){return same(e,&anchor)||same(e,&body)||same(e,&rig);}
static int allocated(const GscEntityRef*e,uint64_t serial){return valid(NULL,e)&&serial==e->generation;}
static int resolve(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*out,char*err,size_t n){
 out->owner=*e;out->serial=e->generation;out->current=allocated;
 return allocated(e,out->serial);
}
static int entity(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 MUST(!strcmp(b,"targetname"));*f=1;*e=anchor;
 if(!strcmp(a,"body"))*e=body;
 else if(!strcmp(a,"rig"))*e=rig;
 else if(!strcmp(a,"finished"))finished++;
 else if(!strcmp(a,"loopended"))checkpoints++;
 else MUST(!strcmp(a,"anchor"));
 return 1;
}
static int origin(void*u,const GscEntityRef*e,float p[3],char*m,size_t n){
 MUST(same(e,&anchor));p[0]=16;p[1]=-9;p[2]=512;return 1;
}
static int angles(void*u,const GscEntityRef*e,float p[3],char*m,size_t n){
 MUST(same(e,&anchor));p[0]=2;p[1]=100;p[2]=0;return 1;
}
static int writepos(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){abort();return 0;}
static int classify(void*u,const GscEntityRef*e,const char*k,char*m,size_t n){
 MUST(valid(u,e));return GSC_ENTITY_FIELD_DYNAMIC;
}
static int readfield(void*u,const GscEntityRef*e,const char*k,GscStringCastValue*v,char*m,size_t n){abort();return 0;}
static int writefield(void*u,const GscEntityRef*e,const char*k,const GscStringCastValue*v,char*m,size_t n){abort();return 0;}
static int presenceRead(void*u,const GscEntityRef*e,uint64_t*s,char*m,size_t n){
 *s=(aiEnabled&&same(e,&body))?body.generation:0;return valid(u,e);
}
static int presenceCurrent(void*u,const GscEntityRef*e,uint64_t s){uint64_t t;return presenceRead(u,e,&t,NULL,0)&&t==s;}
static int running(void*u){return 1;}
static int onfog(void*u,const GscFogEvent*g){abort();return 0;}
static int rng(void*u,int t,GscRandomIntRequest*q,char*e,size_t n){
 MUST(t==now&&q->bound==1&&q->operation_id);
 rolls++;q->draw15=16384;return 1;
}
static int floating(void*u,int t,GscRandomFloatRequest*q,char*e,size_t n){abort();return 0;}
static uint64_t binding[2];
static void checkClip(const char*animation,const char*event,const void*o,const void*a){
 static const float pos[]={16,-9,512},ang[]={2,100,0};
 static const char *names[]={"airborne_jumpA","parachute_jumpA","airborne_idleA","parachute_idleA",
                            "airborne_idleA","parachute_idleA","airborne_hitA","parachute_hitA"};
 static const int times[]={0,150,250,300};
 MUST(commands<8&&now==times[commands/2]&&!strcmp(animation,names[commands]));
 MUST(!strcmp(event,commands>=2&&commands<6?"looping anim":"single anim"));
 MUST(!memcmp(o,pos,sizeof(pos))&&!memcmp(a,ang,sizeof(ang)));
}
static int association(void*u,const GscEntityTreeRequest*q,char*e,size_t n,GscEntityTreeCurrent f,void*c){
 int which=same(&q->entity,&rig);
 MUST(f(c,q)&&q->method==GSC_ANIMATION_USE_TREE&&q->tree_index==2&&q->definition_identity);
 MUST(which||(!aiEnabled&&same(&q->entity,&body)));
 MUST(!strcmp(q->tree,"animation_rig_parachute")&&!binding[which]);
 binding[which]=q->definition_identity;
 return f(c,q);
}
static int tree(void*u,const GscEntityTreeRequest*q,char*e,size_t n,GscEntityTreeCurrent f,void*c){
 MUST(f(c,q)&&q->method==GSC_ENTITY_NORMAL_START&&q->argc==4&&q->clip&&q->root==(2u<<16));
 MUST(same(&q->entity,(commands&1)?&rig:&body));
 MUST(q->now_ms==now&&q->definition_identity&&binding[commands&1]==q->definition_identity);
 MUST(q->tree_index==2&&(q->clip>>16)==2&&!strcmp(q->tree,"animation_rig_parachute"));
 checkClip(q->animation,q->notify,q->origin_bits,q->angles_bits);
 commands++;
 return f(c,q);
}
static char *readText(void){
 unsigned n;char *s;
 MUST(fread(&n,4,1,stdin)==1&&n&&n<=131072);
 s=calloc(n+1,1);MUST(s&&fread(s,1,n,stdin)==n&&strlen(s)==n);
 return s;
}
static char *src[10];
static int emit(const GscEntityRef*e,const char*event,const char*note){
 GscEventValue ev={GSC_EVENT_STRING};int w=-1;
 if(note)strcpy(ev.string,note);
 MUST(gsc_notify_entity_with_payload(rt,e,event,note?&ev:NULL,!!note,&w));
 return w;
}
static int unused_check(void*u,const GscEntityRef*q,uint64_t i,int t,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int unused_command(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int unused_model(void*u,const GscEntityRef*q,uint32_t op,const GscStringCastValue*v,int cnt,char*e,size_t n){
 abort();return 0;
}
static int unused_sound(void*u,const GscEntityRef*q,const char*s,int cnt,char*e,size_t n){
 abort();return 0;
}
static int unused_look(void*u,const GscActorLookRequest*q,GscActorLookReply*r,char*e,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static GscActorScriptedPrefixRequest captured;
static int starts,tracked;
static int prefix(void*u,const GscActorScriptedPrefixRequest*q,GscEntityExecutionCertificate*target,
                  int*admitted,char*e,size_t n,int(*f)(void*),void*c){
 MUST(f(c)&&aiEnabled&&same(&q->entity,&body)&&q->argc==4&&!q->root_present);
 MUST(!(commands&1)&&starts==commands/2&&!strcmp(q->animation.tree,"generic_human"));
 MUST(resolve(NULL,&body,target,e,n));*admitted=1;
 MUST(q->now_ms==now);
 checkClip(q->animation.name,q->notify,q->origin_bits,q->angles_bits);
 captured=*q;commands++;
 return f(c);
}
static int track(void*u,const GscEntityRef*e,const GscActorScriptStateCall*q,char*err,size_t n){
 char a[64],b[64];
 MUST(aiEnabled&&same(e,&body)&&q->argc==2&&q->current(q->context));
 MUST(q->read(q->context,0,a,sizeof(a),err,n)&&q->read(q->context,1,b,sizeof(b),err,n));
 MUST(!strcmp(a,"Scripted Main")&&!strcmp(b,"code"));tracked++;
 return q->current(q->context);
}
static int start(void*u,const GscActorScriptedPrefixRequest*q,char*e,size_t n,int(*f)(void*),void*c){
 MUST(f(c)&&aiEnabled&&same(&q->entity,&body)&&q->argc==6&&q->root_present);
 MUST(!strcmp(q->root.tree,"generic_human")&&!strcmp(q->root.name,"body")&&!strcmp(q->notify,captured.notify));
 MUST(!strcmp(q->animation.tree,captured.animation.tree)&&q->animation.ordinal==captured.animation.ordinal);
 MUST(!memcmp(q->angles_bits,captured.angles_bits,12)&&!memcmp(q->origin_bits,captured.origin_bits,12));
 MUST(++starts==tracked&&starts==commands/2);
 return f(c);
}
static void run(void){
 GscActorScriptedPrefixHost queue={NULL,prefix};
 GscActorScriptStateHost tracking={NULL,track};
 GscActorScriptedStartHost consumer={NULL,start};
 starts=tracked=0;memset(binding,0,sizeof(binding));
 GscActorLookHost look={NULL,unused_check,unused_look};
 GscActorAnimationHost ai={NULL,unused_check,unused_command};
 GscEntityMethodHost models={NULL,unused_model};
 GscScriptSoundHost sounds={NULL,unused_sound};
 GscEntityHost entities={NULL,entity,writepos,valid};
 GscEntityAccessHost access={NULL,NULL,origin,angles,NULL};
 GscEntityControlHost controls={0};
 GscEntityFieldHost fields={NULL,classify,readfield,writefield};
 GscActorPresenceHost presence={NULL,presenceRead,presenceCurrent};
 GscEntityTreeHost host={NULL,association,tree};
 GscThreadEntityAuthorityHost authority={NULL,resolve};
 GscRandomIntHost random={NULL,rng};
 GscRandomFloatHost draw={NULL,floating};
 GscMapAnimationNames names={0};
 GscMapAnimationNamespaceSelection resources={0};
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscAnimationCatalog*catalogs[5];
 now=commands=finished=rolls=checkpoints=0;error[0]=0;
 strcpy(names.names[0],"generic_human");strcpy(names.names[1],"animation_rig_parachute");
 strcpy(names.names[2],"animation_rig_chessgame");strcpy(names.names[3],"pathfinder_treeguy");strcpy(names.names[4],"c47");names.count=5;
 resources.map_certificate=map;
 for(int i=0;i<5;i++){
  catalogs[i]=gsc_animation_catalog_parse(names.names[i],src[i],strlen(src[i]),error,sizeof(error));
  MUST(catalogs[i]);resources.catalogs[i]=catalogs[i];
 }
 GscDeveloperScriptSelection dev={0,map};
 MUST(g);
 MUST(gsc_program_select_local_identifier_case(g));
 MUST(gsc_program_select_shared_entity_formals(g));
 MUST(gsc_program_select_endon(g));
 MUST(gsc_program_select_waittillmatch(g));
 MUST(gsc_program_select_owned_wait_delivery(g));
 MUST(gsc_program_select_r237_frame_buckets(g));
 MUST(gsc_program_select_r243_thread_start(g));
 MUST(gsc_program_select_r243_same_bucket_wait(g));
 MUST(gsc_program_select_r238_array_value_cow(g));
 MUST(gsc_program_select_r239_mixed_scalar_equality(g));
 MUST(gsc_program_select_string_int_concat(g));
 MUST(gsc_program_select_anim_data(g));
 MUST(gsc_program_select_map_animation_namespace(g,&names));
 MUST(gsc_program_select_entity_tree(g));
 MUST(gsc_program_select_entity_scripted(g));
 MUST(gsc_program_select_map_actor_animations(g));
 MUST(gsc_program_select_map_actor_look(g));
 MUST(gsc_program_select_entity_model_methods(g));
 MUST(gsc_program_select_script_sound(g));
 MUST(gsc_program_select_actor_presence(g));
 MUST(gsc_program_select_r243_script_state(g));
 MUST(gsc_program_select_r243_scripted_prefix(g));
 MUST(gsc_program_select_r243_scripted_start(g));
 MUST(gsc_program_select_map_source_float(g));
 MUST(gsc_program_select_map_developer_script(g,&dev));
 /* The consumer is a controlled scheduler. Prefix/init, payload lookup
  * and normal start run through the same VM calls as the map. The model
  * and Actor share a parent, but have distinct animation catalogs. */
 const char caller[]=
   "printed(a,b,c,d,e,f,g,h,i,j){} consume(){self endon(\"death\");for(;;){"
   "self waittill(\"consume\");self notify(\"killanimscript\");self thread animscripts\\scripted::main();}}"
   "main(){anim.println=::printed;maps\\pathfinder_anim::main();"
   "org=getent(\"anchor\",\"targetname\"); a=getent(\"body\",\"targetname\");b=getent(\"rig\",\"targetname\");"
   "b.animname=\"parachute\";b maps\\pathfinder::assignanimtree();"
   "if(isAI(a)){a.anim_pose=\"stand\";a.animname=\"paraguy\";a thread consume();}"
   "else {a.animname=\"paraguy fake\";a maps\\pathfinder::assignanimtree();}g[0]=a;g[1]=b;"
   "org thread maps\\pathfinder::realplane_guy_animations(g);"
   "org waittill(\"fall\");org notify(\"stop idle\");"
   "org maps\\pathfinder::anim_single(g,\"hit\",undefined);"
   "if(a.loops==0&&level.completedAnims[a.animname].size==3&&level.completedAnims[b.animname].size==3)"
   "ok=getent(\"loopended\",\"targetname\");"
   "ok=getent(\"finished\",\"targetname\");}";
 #define MODULE(k,s) MUST(gsc_module_compile(g,k,s,error,sizeof(error)))
 MODULE("caller",caller);
 MODULE("animscripts/scripted",src[9]);
 MODULE("maps/pathfinder",src[5]);MODULE("maps/pathfinder_anim",src[6]);
 MODULE("maps/_anim",src[7]);MODULE("animscripts/shared",src[8]);
 MODULE("animscripts/weaponList","RefillClip(){x=getent(\"unexpected\",\"targetname\");}");
 MODULE("animscripts/face","SaySpecificDialogue(a,b,c,d){x=getent(\"unexpected\",\"targetname\");}");
 MODULE("maps/_utility","error(a){x=getent(\"unexpected\",\"targetname\");}");
 MUST(gsc_program_link_with_dynamic_randomfloat(g,"caller",error,sizeof(error)));
 rt=gsc_runtime_new_with_dynamic_randomfloat(g,onfog,NULL,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,&random,&draw,NULL,NULL,error,sizeof(error));
 MUST(rt);
 MUST(gsc_runtime_select_endon(rt));
 MUST(gsc_runtime_select_waittillmatch(rt));
 MUST(gsc_runtime_select_owned_wait_delivery(rt));
 MUST(gsc_runtime_select_r237_frame_buckets(rt));
 MUST(gsc_runtime_select_r243_thread_start(rt));
 MUST(gsc_runtime_select_r243_same_bucket_wait(rt));
 MUST(gsc_runtime_select_r243_thread_entities(rt,&authority));
 MUST(gsc_runtime_select_sparse_numeric_arrays(rt));
 MUST(gsc_runtime_select_r238_array_value_cow(rt));
 MUST(gsc_runtime_select_r239_mixed_scalar_equality(rt));
 MUST(gsc_runtime_select_string_int_concat(rt));
 MUST(gsc_runtime_select_anim_data(rt,&map));
 MUST(gsc_runtime_select_map_animation_namespace(rt,&resources));
 MUST(gsc_runtime_select_entity_tree(rt,&host));
 MUST(gsc_runtime_select_map_actor_animations(rt,&ai));
 MUST(gsc_runtime_select_map_actor_look(rt,&look));
 MUST(gsc_runtime_select_entity_methods(rt,&models));
 MUST(gsc_runtime_select_script_sound(rt,&sounds));
 MUST(gsc_runtime_select_entity_fields(rt,&fields));
 MUST(gsc_runtime_select_actor_presence(rt,&presence));
 MUST(gsc_runtime_select_r243_script_state(rt,&tracking));
 MUST(gsc_runtime_select_r243_scripted_prefix(rt,&queue));
 MUST(gsc_runtime_select_r243_scripted_start(rt,&consumer));
 MUST(gsc_runtime_select_map_source_float(rt));
 if(stack)MUST(gsc_runtime_select_stack_vm(rt,error,sizeof(error)));
 MUST(gsc_start_with_map(rt,&map,running,NULL));
 MUST(commands==2);
 for(now=50;now<=550;now+=50){
  uint64_t gen;int w=0;
  MUST(gsc_r237_frame_begin(rt,now,&gen));
  if(aiEnabled&&starts<commands/2){MUST(emit(&body,"consume",NULL)==1&&gsc_r237_run_current_bucket(rt,gen));}
  switch(now){
  case 50:w=emit(&body,"single anim","end");break;
  case 100:w=emit(&rig,"single anim","start");break;
  case 150:w=emit(&rig,"single anim","end");break;
  case 200:w=emit(&body,"looping anim","end");break;
  case 250:w=emit(&rig,"looping anim","end");break;
  case 300:w=emit(&anchor,"fall",NULL);break;
  case 350:w=emit(&rig,"looping anim","end");break;
  case 400:w=emit(&body,"single anim","end");break;
  case 450:
   if(mode==1||mode==2)w+=emit(&rig,"death",NULL);
   if(mode!=1)w+=emit(&rig,"single anim","end");
   if(mode==3)w+=emit(&rig,"death",NULL);
   break;
  case 500:w=mode?emit(&rig,"single anim","end"):emit(&rig,"death",NULL);break;
  case 550:if(aiEnabled)MUST(emit(&body,"killanimscript",NULL)==1);w=emit(&body,"death",NULL);break;
  }
  MUST(gsc_r237_run_current_bucket(rt,gen)&&gsc_r237_advance_exclusive(rt,gen));
  /* Neither an earlier event on the other receiver nor an unmatched
   * payload can release the pair. Endon cancels the retired waiter even
   * if its wake is already enqueued in this same bucket. */
  static const int wakes[]={0,1,1,2,1,2,1,0,1,0,0,0};
  static const int landing[]={2,1,2,3};
  MUST(w==(now==450?landing[mode]:wakes[now/50]));
  MUST(commands==(now<150?2:now<250?4:now<300?6:8));
  MUST(finished==(now>=450)&&checkpoints==finished);
  if(now>=450)MUST(gsc_active_threads(rt)==(now<550?2*aiEnabled:0));
 }
 MUST(starts==4*aiEnabled);
 MUST(commands==8&&finished==1&&checkpoints==1&&rolls==2&&gsc_active_threads(rt)==0);
 gsc_runtime_free(rt);rt=NULL;gsc_program_free(g);
 for(int i=0;i<5;i++)gsc_animation_catalog_free(catalogs[i]);
}
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 for(int i=0;i<10;i++)src[i]=readText();
 for(stack=0;stack<2;stack++)for(aiEnabled=1;aiEnabled>=0;--aiEnabled)for(mode=0;mode<4;mode++)run();
 for(int i=0;i<10;i++)free(src[i]);
 puts("PASS 16 linked sequences, both VMs, Actor/model and model/model, repeat, end, death and both same-frame orders");
 return 0;
}
