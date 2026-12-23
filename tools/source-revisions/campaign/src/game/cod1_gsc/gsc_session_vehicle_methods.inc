int gsc_session_select_vehicle_methods(GscSession*s,const GscVehicleMethodHost*input,char*error,size_t cap){GscVehicleMethodHost h;
 if((cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 if(!s||!input)return session_reject(error,cap,"vehicle methods require Session/provider");h=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->vehicle_methods_enabled||!s->execution_extensions||!h.invoke)return session_leave_rejected(s,"vehicle methods require idle extended Session",error,cap);
 s->vehicle_methods=h;s->vehicle_methods_enabled=1;s->busy=0;return 1;
}
/* Borrow exists only across the physical vehicle callback. A replayed value,
 * even from the same VM tick, is not the Session's outgoing request. */
typedef struct {
    SessionPlayerLease base;
    GscVehicleMethodHost host;
    const GscVehicleMethodRequest *input,*sent;
    GscVehicleMethodRequest expected;
    int granted,checking;
} SessionVehicleControl;
static int session_control_bound(const SessionVehicleControl *l,const GscSession *s){
    return l&&s&&l->base.session==s&&s->vehicle_control==l&&s->vehicle_methods_enabled&&
        s->busy&&!s->abort_requested&&s->view.state==GSC_SESSION_RUNNING&&
        s->view.session_id==l->base.id&&s->view.logical_ms==l->expected.now_ms&&
        !memcmp(&l->host,&s->vehicle_methods,sizeof(l->host))&&
        !memcmp(l->input,&l->expected,sizeof(l->expected))&&!memcmp(l->sent,&l->expected,sizeof(l->expected));
}
static int session_control_current(void *p){
    GscSession *s=p;SessionVehicleControl *l=s?s->vehicle_control:NULL;int good;
    if(!session_control_bound(l,s)||l->checking)return 0;
    l->checking=1;good=session_player_current(&l->base);l->checking=0;
    return good==1&&session_control_bound(l,s);
}
int gsc_session_vehicle_claim(const GscVehicleMethodRequest *q,int(*current)(void*),void *p){
    GscSession *s=p;SessionVehicleControl *l;
    if(!q||current!=session_control_current||!s||!(l=s->vehicle_control)||
        l->sent!=q||l->granted||l->checking||!session_control_bound(l,s))return 0;
    l->granted=1;
    return 1;
}
static int session_vehicle_control(GscSession*s,const GscVehicleMethodRequest*input,char*error,size_t cap,
                                   int(*current)(void*),void*ctx){
    SessionVehicleControl l;GscVehicleMethodRequest q;int ok;
    if(s->vehicle_control)return 0;
    l.base.session=s;l.base.id=s->view.session_id;l.base.current=current;l.base.context=ctx;
    l.host=s->vehicle_methods;l.input=input;l.sent=&q;l.expected=q=*input;l.granted=l.checking=0;
    s->vehicle_control=&l;
    ok=session_control_current(s)&&l.host.invoke(l.host.user,&q,error,cap,session_control_current,s)==1&&
        l.granted&&session_control_current(s);
    s->vehicle_control=NULL;
    return ok;
}
static int session_vehicle_method(void*u,const GscVehicleMethodRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscSession*s=u;GscVehicleMethodRequest q,expected;GscVehicleMethodHost h;SessionPlayerLease l;int ok;
 if(!s||!input||!current||(cap&&!error)||!s->vehicle_methods_enabled||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 if(input->kind>=GSC_VEHICLE_ENGINE_ON)return session_vehicle_control(s,input,error,cap,current,ctx);
 q=expected=*input;h=s->vehicle_methods;l.session=s;l.id=s->view.session_id;l.current=current;l.context=ctx;
 if(!session_player_current(&l)||q.now_ms!=s->view.logical_ms)return 0;
 ok=h.invoke(h.user,&q,error,cap,session_player_current,&l);
 return ok==1&&session_player_current(&l)&&q.now_ms==s->view.logical_ms&&!memcmp(&h,&s->vehicle_methods,sizeof(h))&&!memcmp(&q,&expected,sizeof(q))&&!memcmp(input,&expected,sizeof(q));
}
/* Phase order is borrow -> check under GAME ownership -> pure publication.
 * Only the exact forwarded request and call number can move that order. */
typedef struct {
 GscSession*s;GscRuntime*r;
 const GscVehicleRead*input;
 GscVehicleRead sent,expected;
 GscVehicleMethodHost host;
 GscMapExecutionCertificate map;
 uint64_t id,nonce;
 int now,phase;
} SessionVehicleRead;
static SessionVehicleRead*sessionVehicleRead;
static int session_vehicle_read_scope(const SessionVehicleRead*l,const GscVehicleRead*q,uint64_t nonce,int now){
 const GscSession*s;
 if(!l||q!=&l->sent||nonce!=l->nonce||now!=l->now)return 0;
 s=l->s;
 return s->busy&&!s->abort_requested&&s->runtime==l->r&&s->vehicle_methods_enabled&&!s->vehicle_control&&
  gsc_session_running_at(s,l->id,l->expected.now_ms,now)&&s->view.last_host_ms==now&&
  s->root_map_enabled&&s->root_map.current==l->map.current&&s->root_map.receipt==l->map.receipt&&
  l->map.receipt==l->expected.owner.epoch&&l->map.receipt&&l->map.current&&
  !memcmp(&l->host,&s->vehicle_methods,sizeof(l->host))&&
  !memcmp(&l->expected,l->input,sizeof(l->expected))&&!memcmp(&l->expected,q,sizeof(l->expected));
}
int gsc_session_vehicle_read_begin(const GscVehicleRead*q,uint64_t nonce,int now){
 SessionVehicleRead*l=sessionVehicleRead;
 if(!session_vehicle_read_scope(l,q,nonce,now)||l->phase||
    !gsc_vehicle_vm_origin(l->r,l->input,nonce))return 0;
 l->phase=1;return 1;
}
int gsc_session_vehicle_read_check(const GscVehicleRead*q,uint64_t nonce,int now,const GscEntityRef*driver){
 SessionVehicleRead*l=sessionVehicleRead;
 if(!session_vehicle_read_scope(l,q,nonce,now)||l->phase!=1)return 0;
 l->phase=-1;
 if(l->map.current(l->map.receipt)!=1||!session_vehicle_read_scope(l,q,nonce,now)||
    !gsc_vehicle_vm_validate(l->r,l->input,nonce,driver)||!session_vehicle_read_scope(l,q,nonce,now))return 0;
 l->phase=2;return 1;
}
int gsc_session_vehicle_read_publish(const GscVehicleRead*q,uint64_t nonce,int now,const GscVehicleReading*value){
 SessionVehicleRead*l=sessionVehicleRead;
 if(!session_vehicle_read_scope(l,q,nonce,now)||l->phase!=2||
    !gsc_vehicle_vm_finish(l->r,l->input,nonce,value))return 0;
 l->phase=3;return 1;
}
static int session_vehicle_read(void*u,const GscVehicleRead*input,uint64_t nonce){
 SessionVehicleRead l={0};
 GscSession*s=u;
 int ok;
 if(!s||!input||sessionVehicleRead||!s->vehicle_methods.read||
    s->view.last_host_ms<0||s->view.last_host_ms>INT_MAX||
    !gsc_vehicle_vm_origin(s->runtime,input,nonce))return 0;
 l.s=s;l.r=s->runtime;l.id=s->view.session_id;l.input=input;l.sent=l.expected=*input;
 l.host=s->vehicle_methods;l.map=s->root_map;l.nonce=nonce;l.now=(int)s->view.last_host_ms;
 sessionVehicleRead=&l;
 ok=session_vehicle_read_scope(&l,&l.sent,nonce,l.now)&&l.host.read(l.host.user,&l.sent,nonce)==1&&
    sessionVehicleRead==&l&&l.phase==3&&session_vehicle_read_scope(&l,&l.sent,nonce,l.now);
 sessionVehicleRead=NULL;
 return ok;
}
