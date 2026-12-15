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
