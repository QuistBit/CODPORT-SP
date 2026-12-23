int gsc_session_select_entity_links(GscSession*s,const GscEntityLinkHost*h,char*error,size_t cap){
 if(s&&(session_entity_query_overlap(h,sizeof(*h),s,sizeof(*s))||session_entity_query_overlap(error,cap,s,sizeof(*s))||session_entity_query_overlap(h,sizeof(*h),error,cap)))return 0;
 if(!s||!h||!h->invoke||s->busy||s->program||s->runtime||s->view.error[0]||s->abort_requested||!s->execution_extensions||s->entity_links_enabled||
    session_entity_query_overlap(h,sizeof(*h),s,sizeof(*s)))return session_reject(error,cap,"entity links require idle execution session and own typed host");
 s->entity_links=*h;s->entity_links_enabled=1;return 1;
}
/* Only a selected map translates time. The VM owns its logical request.
 * The synchronous GAME callback sees the physical instant of this Session. */
typedef struct {
 GscSession*s;GscRuntime*runtime;uint64_t id,instance;int64_t origin;
 GscEntityLinkHost host;GscMapExecutionCertificate map;
 int(*current)(void*);void*context;int checking,cancelled;
 const GscEntityLinkRequest*input;GscEntityLinkRequest original,physical,expected;
} SessionLinkCall;
static SessionLinkCall *session_link_call;
static uintptr_t session_link_serial;
static int session_link_scope(const SessionLinkCall*l){
 const GscSession*s=l->s;
 return !l->cancelled&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
  s->view.state==GSC_SESSION_RUNNING&&s->view.session_id==l->id&&l->id&&
  s->runtime==l->runtime&&l->instance&&gsc_runtime_instance_identity(s->runtime)==l->instance&&
  s->view.logical_ms==l->original.now_ms&&s->view.origin_host_ms==l->origin&&
  s->view.last_host_ms==l->expected.now_ms&&s->entity_links_enabled&&
  s->entity_links.user==l->host.user&&s->entity_links.invoke==l->host.invoke&&
  s->root_map_enabled&&s->root_map.receipt==l->map.receipt&&s->root_map.current==l->map.current&&
  !memcmp(l->input,&l->original,sizeof(l->original))&&!memcmp(&l->physical,&l->expected,sizeof(l->physical));
}
static int session_link_current(void*token){
 SessionLinkCall*l=session_link_call;int ok;
 if(!l||!token||(uintptr_t)token!=session_link_serial)return 0;
 if(l->checking){l->cancelled=1;return 0;}
 l->checking=1;
 ok=session_link_scope(l)&&l->current(l->context)==1&&session_link_scope(l)&&
    session_animation_namespace_certificate(l->s,&l->s->root_map)&&session_link_scope(l)&&
    l->current(l->context)==1&&session_link_scope(l);
 l->checking=0;
 if(!ok)l->cancelled=1;
 return ok;
}
static int session_map_entity_link(GscSession*s,const GscEntityLinkRequest*input,
 char*error,size_t cap,int(*current)(void*),void*context){
 SessionLinkCall l={0};void*token;int ok;
 if(session_link_call){session_link_call->cancelled=1;return 0;}
 if(!current||!s->busy||!s->runtime||!s->root_map.current||!s->root_map.receipt||
    session_link_serial==UINTPTR_MAX||(cap&&!error)||
    session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||
    session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 l.s=s;l.id=s->view.session_id;l.runtime=s->runtime;l.instance=gsc_runtime_instance_identity(s->runtime);
 l.origin=s->view.origin_host_ms;l.host=s->entity_links;l.map=s->root_map;
 l.current=current;l.context=context;l.input=input;l.original=*input;
 if(l.origin<0||l.origin>INT32_MAX||l.original.now_ms<0||l.original.now_ms>INT32_MAX-l.origin||
    l.original.child.epoch!=l.map.receipt||
    (l.original.operation!=GSC_ENTITY_UNLINK&&l.original.operation!=GSC_ENTITY_ENABLE_LINK&&l.original.parent.epoch!=l.map.receipt)||
    (l.original.operation!=GSC_ENTITY_LINK_CHECK&&l.original.operation!=GSC_ENTITY_LINK_ATTACH&&
     l.original.operation!=GSC_ENTITY_PLAYER_LINK_CHECK&&l.original.operation!=GSC_ENTITY_PLAYER_LINK_ATTACH&&
     l.original.operation!=GSC_ENTITY_UNLINK&&l.original.operation!=GSC_ENTITY_ENABLE_LINK))return 0;
 l.physical=l.original;l.physical.now_ms=(int)(l.origin+l.original.now_ms);l.expected=l.physical;
 token=(void*)++session_link_serial;session_link_call=&l;
 ok=session_link_current(token)&&l.host.invoke(l.host.user,&l.physical,error,cap,session_link_current,token)==1&&
    session_link_current(token);
 session_link_call=NULL;
 return ok;
}
static int session_entity_link(void*user,const GscEntityLinkRequest*input,char*error,size_t cap,int(*current)(void*),void*context){
 GscSession*s=user;GscEntityLinkRequest q,expected;SessionPlayerLease lease;int ok;
 if(!s||!input||!s->entity_links_enabled||!s->entity_links.invoke)return session_reject(error,cap,"entity link outside selected session");
 if(s->root_map_enabled)return session_map_entity_link(s,input,error,cap,current,context);
 lease.session=s;lease.id=s->view.session_id;lease.current=current;lease.context=context;
 if(!session_player_current(&lease))return session_reject(error,cap,"entity link session expired");
 q=*input;expected=q;
 if(q.now_ms!=s->view.logical_ms)return session_reject(error,cap,"entity link clock differs from session");
 ok=s->entity_links.invoke(s->entity_links.user,&q,error,cap,session_player_current,&lease);
 if(ok!=1||!session_player_current(&lease))return 0;
 return !memcmp(&q,&expected,sizeof(q))?1:session_reject(error,cap,"entity link host changed request");
}
