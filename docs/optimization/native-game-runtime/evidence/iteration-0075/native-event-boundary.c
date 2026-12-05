/* Diagnostic of the real VM's existing typed turret boundary. The host below
 * records authored effects; it is not GAME, G_Damage or an original witness. */
#include "../../../../../src/game/cod1_gsc/gsc_fixture.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
void G_Printf(const char *format,...){(void)format;} /* Diagnostic console sink. */
typedef struct {GscRuntime *vm;int mode,effects,notifications,current_before,output[4],count;} Trial;
static const GscEntityRef owner={1,3,7};
static int live(void*u,const GscEntityRef*r){(void)u;return r->epoch==1&&r->slot==3&&r->generation==7;}
static int lookup(void*u,const char*n,const char*k,GscEntityRef*r,int*found,char*e,size_t c){(void)u;(void)e;(void)c;*found=!strcmp(n,"probe")&&!strcmp(k,"targetname");if(*found)*r=owner;return 1;}
static int report(void*u,const GscEntityRef*r,const float xyz[3],char*e,size_t c){Trial*t=u;(void)e;(void)c;CHECK(live(NULL,r)&&t->count<4);t->output[t->count++]=(int)xyz[0];return 1;}
static int fog(void*u,const GscFogEvent*e){(void)u;(void)e;return 0;}
static int map_current(uint64_t id){return id==1;}
static int current(void*u){return ((Trial*)u)->vm!=NULL;}
static int invoke(void*u,const GscTurretRequest*q,GscTurretReply*out,char*e,size_t cap,int(*scope)(void*),void*ctx){
 Trial*t=u;GscEventValue values[2]={{0}};int woken=-1;(void)e;(void)cap;
 CHECK(q->kind==(t->mode==2?GSC_TURRET_STOP_USE:GSC_TURRET_SHOOT));
 t->current_before=scope(ctx);CHECK(t->current_before==1);++t->effects;
 memset(out,0,sizeof(*out));out->kind=GSC_TURRET_RESULT_VOID;
 if(t->mode==1){
  values[0].kind=GSC_EVENT_NUMBER;values[0].number=1;values[1].kind=GSC_EVENT_ENTITY;values[1].entity=owner;
  t->notifications=gsc_notify_entity_with_payload(t->vm,&owner,"damage",values,2,&woken);
  CHECK(!t->notifications&&woken==0);return 0;
 }
 if(t->mode==2){out->kind=GSC_TURRET_RESULT_OWNER_RELEASED;out->entity=owner;}
 if(t->mode==3){out->kind=GSC_TURRET_RESULT_BOOL;out->boolean=1;}
 return 1;
}
static void run(int stack,int mode){
 Trial t={0};GscProgram*p;GscEntityHost entities={&t,lookup,report,live};GscEntityAccessHost access={0};GscEntityControlHost controls={0};GscTurretHost turret={&t,invoke};GscMapExecutionCertificate map={1,map_current};char error[512]={0};int ok;
 const char*source=mode==2?
  "main(){e=getent(\"probe\",\"targetname\");level thread watcher();e endon(\"turretownerchange\");e stopuseturret();report(99);}watcher(){e=getent(\"probe\",\"targetname\");e waittill(\"turretownerchange\");report(7);}report(v){e=getent(\"probe\",\"targetname\");e setorigin((v,0,0));}":
  "main(){e=getent(\"probe\",\"targetname\");e shootturret();report(9);}report(v){e=getent(\"probe\",\"targetname\");e setorigin((v,0,0));}";
 t.mode=mode;controls.user=&t;controls.setorigin=report;
 p=gsc_program_create_with_names();CHECK(p);CHECK(gsc_program_select_endon(p));CHECK(gsc_program_select_r237_frame_buckets(p));CHECK(gsc_program_select_r243_thread_start(p));CHECK(gsc_program_select_r232_turrets(p));
 CHECK(gsc_module_compile(p,"probe",source,error,sizeof(error)));CHECK(gsc_program_link_with_names(p,"probe",error,sizeof(error)));
 t.vm=gsc_runtime_new_with_names(p,fog,NULL,&entities,&access,&controls,NULL,NULL,NULL,error,sizeof(error));CHECK(t.vm);
 CHECK(gsc_runtime_select_endon(t.vm));CHECK(gsc_runtime_select_r237_frame_buckets(t.vm));CHECK(gsc_runtime_select_r243_thread_start(t.vm));CHECK(gsc_runtime_select_r232_turrets(t.vm,&turret));
 if(stack)CHECK(gsc_runtime_select_stack_vm(t.vm,error,sizeof(error)));
 ok=gsc_start_with_map(t.vm,&map,current,&t);
 CHECK(t.effects==1&&t.current_before==1);
 if(mode==0)CHECK(ok&&t.count==1&&t.output[0]==9&&!gsc_runtime_error(t.vm)[0]);
 if(mode==1)CHECK(!ok&&!t.count&&strstr(gsc_runtime_error(t.vm),"reentrant scheduler call"));
 if(mode==2)CHECK(ok&&t.count==1&&t.output[0]==7&&!gsc_active_threads(t.vm)&&!gsc_runtime_error(t.vm)[0]);
 if(mode==3)CHECK(!ok&&!t.count&&strstr(gsc_runtime_error(t.vm),"invalid typed reply"));
 printf("NE_CASE {\"backend\":\"%s\",\"mode\":%d,\"start\":%d,\"host_effects\":%d,\"outputs\":%d,\"active\":%d,\"sticky_error\":%d}\n",stack?"stack":"control",mode,ok,t.effects,t.count,gsc_active_threads(t.vm),gsc_runtime_error(t.vm)[0]!=0);
 gsc_runtime_free(t.vm);gsc_program_free(p);
}
int main(void){int stack,mode;for(stack=0;stack<2;stack++)for(mode=0;mode<4;mode++)run(stack,mode);puts("NE_RESULT passed");return 0;}
