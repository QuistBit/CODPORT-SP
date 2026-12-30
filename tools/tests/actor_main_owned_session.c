/* A real Session and bootstrap map for a retained-MAIN component. */
#include "../../src/game/cod1_gsc/gsc_session.c"

GscSession *actor_main_test_session(GscProgram *program,GscRuntime *runtime,GscMapExecutionCertificate map){
 GscSession *s=calloc(1,sizeof(*s));
 if(!s)return NULL;
 s->host.enabled=1;s->view.state=GSC_SESSION_RUNNING;s->view.session_id=31;
 s->program=program;s->runtime=runtime;s->r243_controller_enabled=1;
 s->actor_bootstrap_enabled=1;s->actor_bootstrap.map_certificate=map;s->script_roots_ready=1;
 return s;
}
void actor_main_test_change_map(GscSession *s){++s->actor_bootstrap.map_certificate.receipt;}
int actor_main_session_state(GscSession *s){return s->view.state;}
int actor_main_live(GscSession *s){return s->runtime!=NULL;}

#ifndef TEST_FROZEN
static int map_provider_validate(void*u,const GscEntityRef*e,uint64_t id,int32_t now,
 char*error,size_t n,int(*current)(void*),void*ctx){return 0;}
static int map_provider_invoke(void*u,const GscActorAnimationRequest*q,char*error,size_t n,
 int(*current)(void*),void*ctx){return 0;}
static int program_current(void*u,uint64_t epoch,uint64_t receipt){return epoch==17&&receipt==3;}
/* Exercise the exact Session forwarding boundary without dispatching a
 * fabricated Actor. Each iteration starts with a new lease. */
int actor_map_controller_scope_test(GscRuntime*r,GscMapExecutionCertificate map){
 GscSession*s=actor_main_test_session(NULL,r,map);
 GscActorControllerRequest logical={0},physical={0};
 SessionControllerLease l;
 int i,valid,ok=0;
 if(!s)return 0;
 s->busy=s->root_map_enabled=s->animation_namespace_enabled=1;
 s->actor_program_enabled=s->map_actor_program_enabled=1;
 s->actor_animations_enabled=s->map_actor_animations_enabled=1;
 s->root_map=map;s->actor_program.epoch=map.receipt;
 s->actor_program.receipt=3;s->actor_program.current=program_current;
 s->actor_animations.validate=map_provider_validate;s->actor_animations.invoke=map_provider_invoke;
 s->view.origin_host_ms=1150;s->view.logical_ms=50;s->view.last_host_ms=1200;
 logical.now_ms=50;logical.runtime_identity=gsc_runtime_instance_identity(r);
 for(i=0;i<11;i++){
  session_controller_lease(s,&l,NULL,NULL);
  physical=logical;
  if(!session_controller_host_tick(&l,logical.runtime_identity,&physical.now_ms)||
     physical.now_ms!=1200||!session_controller_forward(&l,&logical,&physical,sizeof(logical),NULL,NULL)||
     !session_controller_scope(&l))goto done;
  switch(i){
   case 0:s->root_map.receipt++;break;
   case 1:s->actor_animations.user=s;break;
   case 2:s->actor_bootstrap.map_certificate.receipt++;break;
   case 3:s->view.session_id++;break;
   case 4:s->view.last_host_ms++;break;
   case 5:s->turret_animations_enabled=1;break;
   case 6:s->map_actor_program_enabled=0;break;
   case 7:s->map_actor_animations_enabled=0;break;
   case 8:s->actor_program.epoch++;break;
   case 9:physical.actor_serial++;break;
   case 10:s->busy=0;break;
  }
  valid=session_controller_scope(&l);
  s->root_map=s->actor_bootstrap.map_certificate=map;s->actor_animations.user=NULL;
  s->view.session_id=31;s->view.last_host_ms=1200;s->turret_animations_enabled=0;
  s->map_actor_program_enabled=s->map_actor_animations_enabled=s->busy=1;
  s->actor_program.epoch=map.receipt;physical.actor_serial=logical.actor_serial;
  if(valid||session_controller_scope(&l))goto done;
 }
 ok=1;
done:
 if(!ok)fprintf(stderr,"map scope case %d, tick %d, instance %llu, cancelled %d\n",
                i,physical.now_ms,(unsigned long long)l.base.instance,l.base.cancelled);
 free(s);return ok;
}
#endif
