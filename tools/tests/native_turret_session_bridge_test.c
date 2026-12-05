/* Real Session transport, authored running fixture state. */
#include "../../src/game/cod1_gsc/gsc_session.c"
static GscSession nativeTestSession;
GscTurretHost native_test_session_host(GscRuntime*r,GscTurretHost host){
 GscSession*s=&nativeTestSession;GscTurretHost wrapper={s,session_turret_invoke};
 memset(s,0,sizeof(*s));s->native_turret_events_enabled=s->turrets_enabled=s->busy=1;
 s->view.state=GSC_SESSION_RUNNING;s->view.session_id=11;s->runtime=r;s->turrets=host;return wrapper;
}
int native_test_session_services(int(*current)(void*),void*ctx,GscNativeTurretEvents*out){return gsc_session_native_turret_events(&nativeTestSession,11,current,ctx,out);}
void native_test_session_close(void){memset(&nativeTestSession,0,sizeof(nativeTestSession));}
