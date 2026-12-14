#include "cod1_gsc/gsc_session.c"
#include <assert.h>
void selected_profile(const GscProgram*,int);
void read_profile(GscSession*s,int print){
    assert(s&&s->view.state==GSC_SESSION_PREPARED&&s->map_actor_drop_enabled&&
           s->actor_drop_enabled&&!s->turret_animations_enabled&&!s->map_actor_drop_call);
    selected_profile(s->program,print);
}
void current_probe(GscSession*s){
    SessionMapActorDrop*l=s->map_actor_drop_call;
    GscActorDropRequest copy;
    if(!l||!l->taken)return;
    copy=l->physical;
    assert(!gsc_session_map_drop_take(s,l->id,&copy,session_map_drop_current,l));
    assert(!gsc_session_map_drop_take(s,l->id,&l->physical,session_map_drop_current,l));
    assert(l->expected.now_ms==17050&&l->copy.now_ms==0);
}
