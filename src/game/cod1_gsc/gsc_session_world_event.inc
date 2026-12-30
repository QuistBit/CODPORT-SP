#include "gsc_world_event.h"
typedef struct {
    GscSession *session;
    GscRuntime *runtime;
    uint64_t id;
    GscMapExecutionCertificate map;
    GscWorldEvent request;
    GscWorldCurrent current;
    const void *borrow;
} SessionWorldBorrow;
static int session_world_scope(const SessionWorldBorrow *b){
    GscSession *s=b->session;
    return s->busy&&!s->abort_requested&&!s->view.error[0]&&s->view.state==GSC_SESSION_RUNNING&&
        s->view.session_id==b->id&&b->id&&s->runtime==b->runtime&&s->root_map_enabled&&
        s->root_map.receipt==b->map.receipt&&s->root_map.current==b->map.current;
}
static int session_world_current(const void *p,GscWorldEvent e){
    const SessionWorldBorrow *b=p;
    return e.damage==b->request.damage&&e.take==b->request.take&&e.epoch==b->map.receipt&&
        !memcmp(&e.owner,&b->request.owner,sizeof(e.owner))&&session_world_scope(b)&&
        session_animation_namespace_certificate(b->session,&b->map)&&session_world_scope(b)&&
        b->current(b->borrow,e)==1&&session_world_scope(b);
}
static int session_world_payload(GscSession *s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,
                                 const void *p,int trigger){
    SessionWorldBorrow b;
    int result;
    if(!s||!p||!current||!session_enter(s,NULL,0))return -1;
    b.session=s;b.runtime=s->runtime;b.id=id;b.map=s->root_map;
    b.request=e;b.current=current;b.borrow=p;
    if(!s->event_payloads_enabled||!s->structs_enabled||!b.runtime||!session_world_scope(&b)||
       !e.epoch||e.epoch!=b.map.receipt||!b.map.current){
        s->busy=0;return -1;
    }
    result=trigger?gsc_runtime_world_trigger(b.runtime,e,session_world_current,&b):
                   gsc_runtime_world_event(b.runtime,e,session_world_current,&b);
    if(!session_world_scope(&b)||gsc_runtime_error(b.runtime)[0]){
        session_failed(s,"world payload notification cancelled",NULL,0);return -1;
    }
    s->busy=0;
    return result;
}
int gsc_session_world_event(GscSession *s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,const void *p){
    return session_world_payload(s,id,e,current,p,0);
}
int gsc_session_world_trigger(GscSession *s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,const void *p){
    return session_world_payload(s,id,e,current,p,1);
}
