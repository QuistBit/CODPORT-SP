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
    (l.original.operation!=GSC_ENTITY_UNLINK&&l.original.parent.epoch!=l.map.receipt)||
    (l.original.operation!=GSC_ENTITY_LINK_CHECK&&l.original.operation!=GSC_ENTITY_LINK_ATTACH&&
     l.original.operation!=GSC_ENTITY_UNLINK))return 0;
 l.physical=l.original;l.physical.now_ms=(int)(l.origin+l.original.now_ms);l.expected=l.physical;
 token=(void*)++session_link_serial;session_link_call=&l;
 ok=session_link_current(token)&&l.host.invoke(l.host.user,&l.physical,error,cap,session_link_current,token)==1&&
    session_link_current(token);
 session_link_call=NULL;
 return ok;
}
