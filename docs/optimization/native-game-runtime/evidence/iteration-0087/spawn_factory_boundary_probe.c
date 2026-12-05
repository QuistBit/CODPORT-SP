/* E0089: real VM/Session protocol and extracted production setmodel gate.
 * Authored allocator/model leaves; no genuine turret/model/world claim. */
#include "gsc_fixture.h"
static int SpawnValidate(void*,const GscEntityRef*);
#define main namespace_unused_main
#include "../../../../../tools/tests/gsc_declaration_namespace_test.c"
#undef main
static int fault,live,held,commits,cancels,freed,prepares,nested;
static uint32_t generation=7;
static GscTurretSpawnTicket reservation;
static int SpawnValidate(void*u,const GscEntityRef*r){(void)u;return live&&r&&r->epoch==1&&r->slot==3&&r->generation==generation;}
static int Prepare(void*u,const GscTurretSpawnRequest*q,GscTurretSpawnTicket*out,char*e,size_t cap,int(*current)(void*),void*ctx){
 Trial*t=u;char why[256];(void)e;(void)cap;prepares++;
 check(current(ctx)==1&&q->program&&q->precache_operation&&q->origin[0]==1&&!strcmp(q->classname,"misc_turret")&&!strcmp(q->weapon,"authored_weapon"),"typed request/current owner");
 if(fault==1)return 0;
 live=held=1;memset(&reservation,0,sizeof(reservation));reservation.operation=101;reservation.program=q->program;reservation.entity=diagnostic_ref;*out=reservation;
 if(fault==2)return 0;
 if(fault==3)((GscTurretSpawnRequest*)q)->origin[0]=99;
 if(fault==4)nested=gsc_session_unload(t->session,t->id,why,sizeof(why));
 if(fault==5)generation++;
 return fault==10?2:1;
}
static int Finish(void*u,const GscTurretSpawnTicket*t,int commit,char*e,size_t cap,int(*current)(void*),void*ctx){
 (void)u;(void)e;(void)cap;
 check(t->operation==reservation.operation&&t->program==reservation.program&&!memcmp(&t->entity,&reservation.entity,sizeof(t->entity)),"exact ticket identity survives wrappers");
 if(!commit){cancels++;held=0;if(SpawnValidate(NULL,&reservation.entity)){live=0;freed++;}return 1;}
 commits++;check(current(ctx)==1,"commit requires current scope");
 if(fault==6)return 0;
 if(fault==7)live=0;
 if(fault==8)generation++;
 if(fault==9)((GscTurretSpawnTicket*)t)->program++;
 held=0;return 1;
}
static void TrialCase(int stack,int k){
 Trial t;GscTurretSpawnHost h;int ok=0,good=k==0||k==11;char body[512];
 fault=k;live=held=commits=cancels=freed=prepares=0;generation=7;nested=-1;memset(&reservation,0,sizeof(reservation));
 init(&t,"spawn_protocol",stack?"stack":"control","factory");check(execution(&t),"explicit execution support");h.user=&t;h.prepare=Prepare;h.finish=Finish;
 check(gsc_session_select_turret_spawn(t.session,&h,t.error,sizeof(t.error)),"existing turret Session selector");
 snprintf(body,sizeof(body),"main(){%se=spawnTurret(\"misc_turret\",(1,2,3),\"authored_weapon\");e setorigin((1,0,0));}",k==11?"wait 0.05;":"");
 if(k==12)strcpy(body,"main(){e=spawnTurret(\"misc_turret\",(1,2,3));}");
 if(k==13)strcpy(body,"main(){e=spawnTurret(7,(1,2,3),\"authored_weapon\");}");
 source(&t,body);
 if(prepare(&t,stack)){t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));if(k==11&&ok){t.phase=4;ok=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}}
 check(ok==good&&t.outputs==(good?1:0),"only committed current result published");
 check(prepares==(k>=12?0:1)&&commits==((k==0||k==11||(k>=6&&k<=9))?1:0),"prepare/commit ordering");
 check(cancels==((k>=2&&k<=10)?1:0),"every partial ticket finalized on refusal");
 if(k==4)check(nested==0&&freed==1,"retired Session still forwards cancellation");
 if(k==5||k==8)check(live&&generation==8&&!freed,"cancel preserves reused slot");
 if(k==2||k==3||k==6||k==9||k==10)check(!live&&freed==1,"exact reservation released");
 check(t.reads==t.releases,"authored source leases balanced");
 printf("FACTORY_CASE backend=%s case=%d success=%d prepare=%d commit=%d cancel=%d free=%d\n",stack?"stack":"control",k,ok,prepares,commits,cancels,freed);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"protocol Session destroyed");active=NULL;
}
typedef struct {char*classname,*model;struct{int contents,bmodel;}r;struct{int eType,density,modelindex;}s;}gentity_t;
static gentity_t g_entities[8];static int resolves,invalidations,retireModel;
enum{ET_GENERAL=0};
static int EntityValidate(void*u,const GscEntityRef*r){return SpawnValidate(u,r);}
static void EntityError(char*e,size_t n,const char*s){if(e&&n)snprintf(e,n,"%s",s);}
static int G_Cod1ScriptModelResolve(const char*model,const char**stable){resolves++;check(model&&model[0],"authored model request");*stable="xmodel/authored_control";if(retireModel)generation++;return 1;}
static void ActorNativeStaticInvalidateSource(const GscEntityRef*r){check(EntityValidate(NULL,r),"current control model source");invalidations++;}
static int EntityDiagnosticsEnabled(void){return 0;}
#include "entity_setmodel_production.inc"
static void ModelBoundary(void){gentity_t*e=g_entities+3;char error[256];int k,ok;
 for(k=0;k<4;k++){memset(e,0,sizeof(*e));live=1;generation=7;resolves=invalidations=0;retireModel=k==3;
  e->classname=k==1||k==2?"misc_turret":"script_model";e->r.contents=k==2?1:0;e->s.eType=ET_GENERAL;e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
  ok=EntitySetModel(NULL,&diagnostic_ref,"xmodel/authored_control",error,sizeof(error));
  check(ok==(k==0)&&resolves==((k==0||k==3)?1:0)&&invalidations==(k==0),"actual setmodel predicate accepts control, rejects turret/stale registration");
  if(k)check(!e->model&&!e->s.modelindex,"no rejected model publication");
 }
}
int main(void){int stack,k;for(stack=0;stack<2;stack++)for(k=0;k<14;k++)TrialCase(stack,k);ModelBoundary();puts("FACTORY_RESULT cases=28 model_cases=4 passed genuine_GAME=0");return 0;}
