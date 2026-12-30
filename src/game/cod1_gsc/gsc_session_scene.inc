int gsc_session_select_scene_commands(GscSession *s,const GscSceneHost *input,char *error,size_t cap){
 GscSceneHost h;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 h=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->scene.invoke||
    !s->root_map_enabled||!h.invoke||!h.commands||(h.commands&~GSC_SCENE_SUPPORTED))
    return session_leave_rejected(s,"scene commands require an idle map Session",error,cap);
 s->scene=h;s->busy=0;
 return 1;
}
typedef struct {
 SessionPlayerLease lease;
 GscMapExecutionCertificate map;
 GscSceneHost host;
 const GscSceneRequest *input;
 GscSceneRequest logical,physical,seal;
 int checking,cancelled;
} SessionScene;
static int session_scene_scope(SessionScene *b){
 GscSession *s=b->lease.session;
 return !b->cancelled&&s->root_map_enabled&&!s->view.error[0]&&
   s->root_map.receipt==b->map.receipt&&s->root_map.current==b->map.current&&
   s->scene.user==b->host.user&&s->scene.invoke==b->host.invoke&&s->scene.commands==b->host.commands&&
   gsc_runtime_instance_identity(s->runtime)==b->logical.runtime&&s->view.logical_ms==b->logical.now_ms&&
   s->view.last_host_ms==b->seal.now_ms&&s->view.origin_host_ms==(int64_t)b->seal.now_ms-b->logical.now_ms&&
   !memcmp(&b->logical,b->input,sizeof(b->logical))&&!memcmp(&b->physical,&b->seal,sizeof(b->seal));
}
static int session_scene_current(void *ctx){
 SessionScene *b=ctx;
 if(b->checking){b->cancelled=1;return 0;}
 b->checking=1;
 if(!session_scene_scope(b)||!session_player_current(&b->lease)||
    !session_animation_namespace_certificate(b->lease.session,&b->map)||
    !session_player_current(&b->lease)||!session_scene_scope(b))b->cancelled=1;
 b->checking=0;
 return !b->cancelled;
}
static int session_scene(void *user,const GscSceneRequest *q,char *e,size_t cap,
                         int(*current)(void*),void *ctx){
 GscSession *s=user;
 SessionScene b={0};
 if(!s||!q||!current||!s->scene.invoke||!s->root_map_enabled||(cap&&!e)||
    session_animation_namespace_private(s,q,sizeof(*q))||session_animation_namespace_private(s,e,cap)||
    session_animation_namespace_overlap(q,sizeof(*q),e,cap)||q->session||q->epoch!=s->root_map.receipt||
    q->now_ms<0||s->view.origin_host_ms<0||s->view.origin_host_ms>INT32_MAX-q->now_ms)return 0;
 b.lease=(SessionPlayerLease){s,s->view.session_id,current,ctx};
 b.host=s->scene;b.map=s->root_map;b.input=q;b.logical=b.physical=*q;
 b.physical.now_ms=(int)(s->view.origin_host_ms+q->now_ms);b.physical.session=b.lease.id;b.seal=b.physical;
 return session_scene_current(&b)&&b.host.invoke(b.host.user,&b.physical,e,cap,session_scene_current,&b)==1&&
        session_scene_current(&b);
}
