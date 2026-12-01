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
