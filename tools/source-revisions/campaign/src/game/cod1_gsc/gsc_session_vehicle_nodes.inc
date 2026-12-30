/* R199 copied node services: a backend may retire the Session while a callback
 * runs, but no staged identity/value is published after that lease expires. */
int gsc_session_select_vehicle_nodes(GscSession *s,const GscVehicleNodeHost *host,char *error,size_t cap) {
    if(!s||!host||!host->query||!host->validate||!host->read||s->busy||s->program||s->runtime||
       !s->execution_extensions||s->vehicle_nodes_enabled)
        return session_reject(error,cap,"node queries require idle selected R198 execution and typed node host");
    s->vehicle_nodes=*host;s->vehicle_nodes_enabled=1;return 1;
}
/* The VM passes Session-relative time. GAME compares its providers with
 * level.time. The old selectable provider still receives relative time.
 * This selection is local to the Session, independent of the map name. */
int gsc_session_select_game_vehicle_nodes(GscSession *s,const GscVehicleNodeHost *host,
        char *error,size_t cap) {
    if(!gsc_session_select_vehicle_nodes(s,host,error,cap))return 0;
    s->vehicle_node_host_time=1;
    return 1;
}
typedef struct {
    SessionPlayerLease base;
    GscRuntime *runtime;
    GscVehicleNodeHost host;
    int logical,physical,use_host,forward,checking,failed;
} SessionVehicleNodeLease;

static int session_vehicle_node_scope(const SessionVehicleNodeLease *l) {
    const GscSession *s=l->base.session;
    return !l->failed && s && s->busy && !s->abort_requested &&
        s->runtime==l->runtime && s->vehicle_nodes_enabled &&
        s->view.session_id==l->base.id && s->view.state==GSC_SESSION_RUNNING &&
        s->vehicle_node_host_time==l->use_host &&
        s->vehicle_nodes.user==l->host.user && s->vehicle_nodes.query==l->host.query &&
        s->vehicle_nodes.validate==l->host.validate && s->vehicle_nodes.read==l->host.read &&
        (!l->use_host || (s->view.last_host_ms==l->physical &&
            gsc_session_running_at(s,l->base.id,l->logical,l->physical)));
}
static int session_vehicle_node_current(void *p) {
    SessionVehicleNodeLease *l=p;
    int ok;
    if(!l)return 0;
    if(l->checking || !session_vehicle_node_scope(l)){l->failed=1;return 0;}
    l->checking=1;
    ok=session_player_current(&l->base) && session_vehicle_node_scope(l);
    l->checking=0;
    if(!ok)l->failed=1;
    return ok;
}
static int session_vehicle_node_enter(SessionVehicleNodeLease *l,GscSession *s,
        int logical,int (*current)(void *),void *context) {
    if(!s || !s->runtime || !s->view.session_id || logical<0)return 0;
    memset(l,0,sizeof(*l));
    l->base.session=s;l->base.id=s->view.session_id;
    l->base.current=current;l->base.context=context;
    l->runtime=s->runtime;l->host=s->vehicle_nodes;
    l->logical=logical;l->use_host=s->vehicle_node_host_time;
    if(l->use_host){
        if(s->view.last_host_ms<0 || s->view.last_host_ms>INT_MAX)return 0;
        l->physical=(int)s->view.last_host_ms;
    }
    l->forward=l->use_host?l->physical:l->logical;
    return session_vehicle_node_current(l);
}
static int session_vehicle_node_query(void *user,const GscVehicleNodeQuery *request,
    GscVehicleNodeRef *out,size_t capacity,size_t *count,int *defined,char *error,size_t cap,
    int (*current)(void *),void *context) {
    GscSession *s=user;GscVehicleNodeQuery copy,expected;GscVehicleNodeRef *staged;
    SessionVehicleNodeLease lease;size_t used=SIZE_MAX;int ok,isDefined=-1;
    if(!s||!request||!out||!count||!defined||!capacity||capacity>GSC_VEHICLE_NODE_CAPACITY||
       !s->vehicle_nodes_enabled||!s->vehicle_nodes.query)
        return session_reject(error,cap,"node query outside selected session or capacity");
    if(!session_vehicle_node_enter(&lease,s,request->now_ms,current,context))
        return session_reject(error,cap,"node query session lease expired");
    staged=GSC_SESSION_CALLOC(capacity,sizeof(*staged));
    if(!staged)return session_reject(error,cap,"node query staging allocation failed");
    if(!session_vehicle_node_scope(&lease) || request->now_ms!=lease.logical){
        GSC_SESSION_FREE(staged);return 0;
    }
    copy=*request;copy.now_ms=lease.forward;memcpy(&expected,&copy,sizeof(copy));
    ok=lease.host.query(lease.host.user,&copy,staged,capacity,&used,&isDefined,error,cap,session_vehicle_node_current,&lease);
    if(ok!=1||!session_vehicle_node_current(&lease)){GSC_SESSION_FREE(staged);return 0;}
    if(memcmp(&copy,&expected,sizeof(copy))||used>capacity||(isDefined!=0&&isDefined!=1)||(!isDefined&&used)){
        GSC_SESSION_FREE(staged);return session_reject(error,cap,"node query host mutated its borrowed request or exceeded capacity");
    }
    memcpy(out,staged,used*sizeof(*out));*count=used;*defined=isDefined;GSC_SESSION_FREE(staged);return 1;
}
static int session_vehicle_node_validate(void *user,const GscVehicleNodeRef *node,int now,int *alive,
    char *error,size_t cap,int (*current)(void *),void *context) {
    GscSession *s=user;GscVehicleNodeRef copy,expected;SessionVehicleNodeLease lease;int result=-1,ok;
    if(!s||!node||!alive||!s->vehicle_nodes_enabled||!s->vehicle_nodes.validate)
        return session_reject(error,cap,"node validation outside selected session");
    if(!session_vehicle_node_enter(&lease,s,now,current,context))
        return session_reject(error,cap,"node validation session lease expired");
    copy=*node;expected=copy;
    ok=lease.host.validate(lease.host.user,&copy,lease.forward,&result,error,cap,session_vehicle_node_current,&lease);
    if(ok!=1||!session_vehicle_node_current(&lease))return 0;
    if(copy.epoch!=expected.epoch||copy.index!=expected.index||copy.generation!=expected.generation||
       (result!=0&&result!=1))return session_reject(error,cap,"node validator mutated identity or returned invalid boolean");
    *alive=result;return 1;
}
static int session_vehicle_node_read(void *user,const GscVehicleNodeRef *node,const char *field,int now,
    GscVehicleNodeField *out,char *error,size_t cap,int (*current)(void *),void *context) {
    GscSession *s=user;GscVehicleNodeRef copy,expected;GscVehicleNodeField result;
    SessionVehicleNodeLease lease;char name[128],expected_name[128];size_t n;int ok;
    if(!s||!node||!field||!out||!s->vehicle_nodes_enabled||!s->vehicle_nodes.read)
        return session_reject(error,cap,"node field read outside selected session");
    memset(name,0,sizeof(name));
    for(n=0;n<sizeof(name)&&field[n];++n)name[n]=field[n];
    if(!n||n==sizeof(name))return session_reject(error,cap,"node field name is empty or too long");
    memcpy(expected_name,name,sizeof(name));
    if(!session_vehicle_node_enter(&lease,s,now,current,context))
        return session_reject(error,cap,"node field session lease expired");
    copy=*node;expected=copy;memset(&result,0,sizeof(result));result.kind=-1;
    ok=lease.host.read(lease.host.user,&copy,name,lease.forward,&result,error,cap,session_vehicle_node_current,&lease);
    if(ok!=1||!session_vehicle_node_current(&lease))return 0;
    if(copy.epoch!=expected.epoch||copy.index!=expected.index||copy.generation!=expected.generation||
       memcmp(name,expected_name,sizeof(name)))
        return session_reject(error,cap,"node field host mutated its borrowed identity or name");
    *out=result;return 1;
}
