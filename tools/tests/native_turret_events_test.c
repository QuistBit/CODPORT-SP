/* Real interpreter + actual Session transport. Authored entities/map and a
 * directly installed caller certificate, not a genuine GAME execution. */
#include "../../src/game/cod1_gsc/gsc_fixture.c"
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"native shot line %d mode %d bridge %d: %s (%s)\n",__LINE__,trial?trial->mode:-1,trial?trial->bridge:-1,#x,trial&&trial->vm?gsc_runtime_error(trial->vm):"");exit(1);}}while(0)
void G_Printf(const char*fmt,...){(void)fmt;}
GscTurretHost native_test_session_host(GscRuntime*,GscTurretHost);
int native_test_session_services(int(*)(void*),void*,GscNativeTurretEvents*);
void native_test_session_close(void);
typedef struct {GscRuntime*vm;int mode,bridge,map,victim,attacker,effects,damage,death,outputs,certs,retire_on_cert;GscNativeTurretEvents saved;} Trial;
static Trial*trial;
static GscNativeTurretEvents retained;
static const GscEntityRef victim={1,3,7},attacker={1,4,8},gun={1,5,9};
static int live(void*u,const GscEntityRef*r){Trial*t=u;return r->epoch==1&&((r->slot==3&&r->generation==7&&t->victim)||(r->slot==4&&r->generation==8&&t->attacker)||(r->slot==5&&r->generation==9));}
static int cert(const GscEntityRef*r,uint64_t serial){++trial->certs;if(trial->retire_on_cert&&serial==18){trial->retire_on_cert=0;entity_task_retire(trial->vm->executing_task);}return (serial==17||serial==18)&&live(trial,r);}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t c){
 Trial*t=u;(void)k;(void)e;(void)c;*found=1;
 if(!strcmp(n,"gun")){*r=gun;t->vm->executing_task->certificate.owner=victim;t->vm->executing_task->certificate.serial=17;t->vm->executing_task->certificate.current=cert;}
 else *r=victim;return 1;
}
static int report(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t c){Trial*t=u;(void)e;(void)c;CHECK(live(u,r));t->outputs|=1<<(int)xyz[0];return 1;}
static int fog(void*u,const GscFogEvent*e){(void)u;(void)e;return 0;}
static int map_current(uint64_t id){return id==1&&trial->map;}
static int current(void*u){return ((Trial*)u)->map;}
static int host(void*u,const GscTurretRequest*q,GscTurretReply*out,char*e,size_t c,int(*scope)(void*),void*ctx){
 Trial*t=u;GscNativeTurretEvents s;GscEventValue values[2]={{0}};int woken=-1,ok;(void)e;(void)c;
 CHECK(q->kind==GSC_TURRET_SHOOT&&scope(ctx)==1);
 ok=t->bridge?native_test_session_services(scope,ctx,&s):gsc_runtime_native_turret_events(t->vm,scope,ctx,&s);CHECK(ok==1);
 if(retained.token){CHECK(!retained.current(retained.context,retained.token));CHECK(!retained.emit(retained.context,retained.token,GSC_NATIVE_TURRET_DAMAGE,12));}
 ok=t->bridge?native_test_session_services(scope,ctx,(GscNativeTurretEvents*)q):gsc_runtime_native_turret_events(t->vm,scope,ctx,(GscNativeTurretEvents*)q);CHECK(ok==-1);
 CHECK(!s.begin(s.context,s.token+1,&victim,&attacker));
 t->saved=s;memset(out,0,sizeof(*out));out->kind=GSC_TURRET_RESULT_VOID;
 if(t->mode==7)return 1; /* No hit/zero take has no notification. */
 CHECK(s.begin(s.context,s.token,&victim,&attacker));++t->effects;
 if(t->mode==9){((GscTurretRequest*)q)->now_ms++;CHECK(!s.emit(s.context,s.token,GSC_NATIVE_TURRET_DAMAGE,12));return 0;}
 if(t->mode==2)t->victim=0;if(t->mode==3)t->attacker=0;if(t->mode==4)t->map=0;
 if(t->mode==5){values[0].kind=GSC_EVENT_NUMBER;values[0].number=1;values[1].kind=GSC_EVENT_ENTITY;values[1].entity=attacker;CHECK(!gsc_notify_entity_with_payload(t->vm,&victim,"damage",values,2,&woken)&&!woken);return 0;}
 if(t->mode==12)return 1; /* Missing End is refused after committed prefix. */
 if(t->mode==13){int n;for(n=0;n<t->vm->task_count;n++)if(task_at(t->vm,n)->status==TASK_EVENT){task_at(t->vm,n)->certificate=t->vm->executing_task->certificate;task_at(t->vm,n)->certificate.serial=18;}t->retire_on_cert=1;}
 ok=s.emit(s.context,s.token,GSC_NATIVE_TURRET_DAMAGE,12);
 if((t->mode>=2&&t->mode<=4)||t->mode==13){CHECK(!ok);return 0;}CHECK(ok);++t->damage;
 if(t->mode==8){CHECK(!s.emit(s.context,s.token,GSC_NATIVE_TURRET_DAMAGE,12));return 0;}
 if(t->mode==10){CHECK(!s.emit(s.context,s.token,77,0));return 0;}
 if(t->mode==11)t->victim=0;
 ok=s.emit(s.context,s.token,GSC_NATIVE_TURRET_DEATH,0);
 if(t->mode==11){CHECK(!ok);return 0;}CHECK(ok);++t->death;
 CHECK(scope(ctx)==1);CHECK(s.end(s.context,s.token));
 if(t->mode==6){out->kind=GSC_TURRET_RESULT_BOOL;out->boolean=1;}
 return 1;
}
static void run(int stack,int bridge,int mode){
 Trial t={0};GscProgram*p;GscEntityHost entities={&t,lookup,report,live};GscEntityAccessHost access={0};GscEntityControlHost controls={0};GscTurretHost turret={&t,host};GscMapExecutionCertificate map={1,map_current};char error[512]={0};int ok,success;
 const char*plain="main(){g=getent(\"gun\",\"targetname\");level thread dw();level thread kw();g shootturret();report(9);}dw(){e=getent(\"victim\",\"targetname\");e waittill(\"damage\",take,a);if(take==12)report(7);}kw(){e=getent(\"victim\",\"targetname\");e waittill(\"death\",a);report(8);}report(v){e=getent(\"victim\",\"targetname\");e setorigin((v,0,0));}";
 const char*ended="main(){g=getent(\"gun\",\"targetname\");e=getent(\"victim\",\"targetname\");level thread dw();level thread kw();e endon(\"damage\");g shootturret();report(9);}dw(){e=getent(\"victim\",\"targetname\");e waittill(\"damage\",take,a);if(take==12)report(7);}kw(){e=getent(\"victim\",\"targetname\");e waittill(\"death\",a);report(8);}report(v){e=getent(\"victim\",\"targetname\");e setorigin((v,0,0));}";
 trial=&t;t.mode=mode;t.bridge=bridge;t.map=t.victim=t.attacker=1;controls.user=&t;controls.setorigin=report;
 p=gsc_program_create_with_names();CHECK(p);CHECK(gsc_program_select_endon(p));CHECK(gsc_program_select_r237_frame_buckets(p));CHECK(gsc_program_select_r243_thread_start(p));CHECK(gsc_program_select_r232_turrets(p));
 CHECK(gsc_module_compile(p,"probe",(mode==1||mode==13)?ended:plain,error,sizeof(error)));CHECK(gsc_program_link_with_names(p,"probe",error,sizeof(error)));
 t.vm=gsc_runtime_new_with_names(p,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,error,sizeof(error));CHECK(t.vm);
 CHECK(gsc_runtime_select_endon(t.vm));CHECK(gsc_runtime_select_r237_frame_buckets(t.vm));CHECK(gsc_runtime_select_r243_thread_start(t.vm));
 if(bridge)turret=native_test_session_host(t.vm,turret);
 CHECK(gsc_runtime_select_r232_turrets(t.vm,&turret));CHECK(gsc_runtime_select_native_turret_events(t.vm));
 if(stack)CHECK(gsc_runtime_select_stack_vm(t.vm,error,sizeof(error)));
 ok=gsc_start_with_map(t.vm,&map,current,&t);success=mode==0||mode==1||mode==7;
 CHECK(ok==success);CHECK(t.certs>0);CHECK((gsc_runtime_error(t.vm)[0]==0)==success);
 if(success){CHECK(t.outputs==(mode==7?(1<<9):((1<<7)|(1<<8)|(mode==1?0:(1<<9)))));CHECK(t.effects==(mode==7?0:1));}
 else CHECK(t.effects==1);
 if(t.saved.token){CHECK(!t.saved.current(t.saved.context,t.saved.token));CHECK(!t.saved.begin(t.saved.context,t.saved.token,&victim,&attacker));CHECK(!t.saved.emit(t.saved.context,t.saved.token,GSC_NATIVE_TURRET_DAMAGE,1));CHECK(!t.saved.end(t.saved.context,t.saved.token));}
 printf("NS_CASE backend=%s bridge=%d mode=%d ok=%d effects=%d damage=%d death=%d outputs=%d\n",stack?"stack":"control",bridge,mode,ok,t.effects,t.damage,t.death,t.outputs);
 retained=t.saved;if(bridge)native_test_session_close();gsc_runtime_free(t.vm);gsc_program_free(p);trial=NULL;
}
int main(void){int stack,bridge,mode;for(stack=0;stack<2;stack++)for(bridge=0;bridge<2;bridge++)for(mode=0;mode<14;mode++)run(stack,bridge,mode);puts("PASS native shot VM/Session bounded services");return 0;}
