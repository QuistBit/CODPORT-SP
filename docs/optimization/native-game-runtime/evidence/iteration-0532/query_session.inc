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
int gsc_session_vehicle_read_check(const GscVehicleRead*q,uint64_t nonce,int now){
 SessionVehicleRead*l=sessionVehicleRead;
 if(!session_vehicle_read_scope(l,q,nonce,now)||l->phase!=1)return 0;
 l->phase=-1;
 if(l->map.current(l->map.receipt)!=1||!session_vehicle_read_scope(l,q,nonce,now)||
    !gsc_vehicle_vm_validate(l->r,l->input,nonce)||!session_vehicle_read_scope(l,q,nonce,now))return 0;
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
