static int session_precache_select(GscSession*s,const GscTurretPrecacheHost*input,char*error,size_t cap,int vehicle){
 GscTurretPrecacheHost h;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 h=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
    (vehicle?s->vehicle_precache_enabled:s->turret_precache_enabled)||
    !s->execution_extensions||!s->precache_item_enabled||!h.invoke)
   return session_leave_rejected(s,"resource precache requires idle Session with shared item registration",error,cap);
 if(vehicle){s->vehicle_precache=h;s->vehicle_precache_enabled=1;}
 else{s->turret_precache=h;s->turret_precache_enabled=1;}
 s->busy=0;return 1;
}
int gsc_session_select_turret_precache(GscSession*s,const GscTurretPrecacheHost*h,char*error,size_t cap){
 return session_precache_select(s,h,error,cap,0);
}
int gsc_session_select_vehicle_precache(GscSession*s,const GscVehiclePrecacheHost*h,char*error,size_t cap){
 return session_precache_select(s,h,error,cap,1);
}
static int session_resource_precache(GscSession*s,const GscTurretPrecacheRequest*input,char*error,size_t cap,
                                    int(*current)(void*),void*ctx,int vehicle){
 SessionPlayerLease lease;
 GscTurretPrecacheHost host;
 GscTurretPrecacheRequest q,expected;
 int ok;
 if(!s||!input||!current||(cap&&!error)||!(vehicle?s->vehicle_precache_enabled:s->turret_precache_enabled)||
    session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||
    session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 q=*input;expected=q;
 lease.session=s;lease.id=s->view.session_id;lease.current=current;lease.context=ctx;
 host=vehicle?s->vehicle_precache:s->turret_precache;
 if(!session_player_current(&lease)||q.now_ms!=s->view.logical_ms||
    q.program!=gsc_runtime_program_identity(s->runtime))return 0;
 ok=host.invoke(host.user,&q,error,cap,session_player_current,&lease);
 return ok==1&&session_player_current(&lease)&&q.now_ms==s->view.logical_ms&&
   q.program==gsc_runtime_program_identity(s->runtime)&&
   !memcmp(&host,vehicle?&s->vehicle_precache:&s->turret_precache,sizeof(host))&&
   !memcmp(&q,&expected,sizeof(q))&&!memcmp(input,&expected,sizeof(q));
}
static int session_turret_precache(void*u,const GscTurretPrecacheRequest*q,char*e,size_t n,int(*f)(void*),void*c){
 return session_resource_precache(u,q,e,n,f,c,0);
}
static int session_vehicle_precache(void*u,const GscVehiclePrecacheRequest*q,char*e,size_t n,int(*f)(void*),void*c){
 return session_resource_precache(u,q,e,n,f,c,1);
}
