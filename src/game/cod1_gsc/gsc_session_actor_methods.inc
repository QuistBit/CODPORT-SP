static int session_actor_method_separate(const GscSession *s, const void *value, size_t size) {
    return !session_animation_namespace_private(s, value, size) &&
        (!s->runtime || gsc_runtime_storage_separate(s->runtime, value, size));
}

static int session_actor_method_map_current(GscSession *s, const GscMapExecutionCertificate *map) {
    return s->actor_program_enabled && s->actor_program.epoch == map->receipt &&
        map->current(map->receipt) == 1 && session_actor_program_current(s) && !s->abort_requested;
}

int gsc_session_select_actor_method(GscSession *s, const GscActorMethodHost *input,
                                    const GscMapExecutionCertificate *certificate,
                                    char *error, size_t cap) {
    GscActorMethodHost host;
    GscMapExecutionCertificate map;

    if (!s || !input || !certificate || (cap && !error) ||
        !session_actor_method_separate(s, input, sizeof(*input)) ||
        !session_actor_method_separate(s, certificate, sizeof(*certificate)) ||
        !session_actor_method_separate(s, error, cap) ||
        session_animation_namespace_overlap(input, sizeof(*input), error, cap) ||
        session_animation_namespace_overlap(certificate, sizeof(*certificate), error, cap))
        return 0;
    host = *input;
    map = *certificate;
    if (s->busy || s->view.state != GSC_SESSION_EMPTY || s->program || s->runtime ||
        s->abort_requested || s->actor_method_enabled || !host.invoke || !map.receipt ||
        !map.current || !s->actor_program_enabled || s->actor_program.epoch != map.receipt)
        return session_reject(error, cap, "Actor methods require the same map Actor program");
    if (!session_enter(s, error, cap))
        return 0;
    if (!session_actor_method_map_current(s, &map) ||
        input->invoke != host.invoke || input->user != host.user ||
        certificate->current != map.current || certificate->receipt != map.receipt)
        return session_failed(s, "Actor method declaration retired", error, cap);
    s->actor_method = host;
    s->actor_method_map = map;
    s->actor_method_enabled = 1;
    s->busy = 0;
    return 1;
}

typedef struct {
    GscSession *session;
    GscRuntime *runtime;
    uint64_t session_id;
    int64_t origin;
    int host_now;
    const GscActorMethodRequest *input;
    GscActorMethodRequest original, forwarded;
    GscActorMethodHost host;
    GscMapExecutionCertificate map;
    int (*vm_current)(void *);
    void *vm_context;
    int checking, retired;
} SessionActorMethodLease;

static int session_actor_method_packet_current(const SessionActorMethodLease *lease) {
    const GscActorMethodRequest *sent = &lease->forwarded, *saved = &lease->original;
    return !memcmp(lease->input, saved, sizeof(*saved)) &&
        !memcmp(&sent->entity, &saved->entity, sizeof(sent->entity)) &&
        sent->runtime_identity == saved->runtime_identity && sent->now_ms == lease->host_now &&
        sent->method == saved->method && sent->invalid_operands == saved->invalid_operands &&
        !saved->initializing && sent->initializing ==
            (sent->method == GSC_ACTOR_TELEPORT && gsc_runtime_model_starting(lease->runtime)) &&
        !memcmp(&sent->operand, &saved->operand, sizeof(sent->operand));
}

static int session_actor_method_scope(const SessionActorMethodLease *lease) {
    const GscSession *s = lease->session;
    return !lease->retired && s->busy && !s->abort_requested && !s->view.error[0] &&
        s->view.state == GSC_SESSION_RUNNING && s->view.session_id == lease->session_id &&
        s->runtime == lease->runtime && s->view.origin_host_ms == lease->origin &&
        s->view.last_host_ms == lease->host_now && s->view.logical_ms == lease->original.now_ms &&
        gsc_runtime_instance_identity(s->runtime) == lease->original.runtime_identity &&
        s->actor_method_enabled && s->actor_program_enabled &&
        s->actor_program.epoch == lease->map.receipt && s->actor_bootstrap_enabled &&
        s->actor_bootstrap.map_certificate.receipt == s->actor_program.receipt &&
        s->actor_method_map.receipt == lease->map.receipt &&
        s->actor_method_map.current == lease->map.current &&
        s->actor_method.user == lease->host.user && s->actor_method.invoke == lease->host.invoke &&
        session_actor_method_packet_current(lease);
}

static int session_actor_method_current(void *opaque) {
    SessionActorMethodLease *lease = opaque;
    int current;

    if (!session_actor_method_scope(lease))
        return 0;
    if (lease->checking) {
        lease->retired = 1;
        return 0;
    }
    lease->checking = 1;
    current = session_actor_method_map_current(lease->session, &lease->map) &&
        session_actor_method_scope(lease) && lease->vm_current(lease->vm_context) == 1 &&
        session_actor_method_scope(lease);
    lease->checking = 0;
    return current;
}

/* This pointer exists only while Session is forwarding the VM request.
 * Do not turn a copied packet or an unrelated current callback into a grant. */
int gsc_session_actor_method_bound(const GscSession *s,const GscActorMethodRequest *request,
                                    int (*current)(void *),const void *context) {
    const SessionActorMethodLease *l=s?s->actor_method_active:NULL;
    return l && context==l && current==session_actor_method_current &&
        request==&l->forwarded && !l->checking && session_actor_method_scope(l);
}

/* A read within the active method. Do not enter Session again or reuse a
 * bootstrap or idle graph pin. The VM owns this stack until the host returns. */
static int session_method_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t),int method) {
    const SessionActorMethodLease *l=s?s->actor_method_active:NULL;
    return l && id && receipt && retire && l->session==s && l->session_id==id &&
        q==&l->forwarded && q->method==method &&
        !q->invalid_operands && !q->initializing && !l->checking &&
        s->node_graph_id==id && s->node_graph_receipt==receipt && s->node_graph_retire==retire &&
        !s->node_graph_pin && !s->node_graph_pin_id && !s->actor_graph_query &&
        s->node_scripts_enabled && s->node_script_phase==3 && !s->node_script_map_busy &&
        !s->node_program_busy && (!s->node_program_enabled || s->node_program_admitted) &&
        s->program && session_actor_method_scope(l);
}
int gsc_session_prediction_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    return session_method_graph_bound(s,id,receipt,q,retire,GSC_ACTOR_PREDICT_ORIGIN_ANGLES);
}
/* The current invocation may borrow exactly the authored node it passed.
 * No VM call, mutation or scheduling authority follows from this query. */
int gsc_session_enemy_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    return session_method_graph_bound(s,id,receipt,q,retire,GSC_ACTOR_CAN_ATTACK_ENEMY_NODE);
}
int gsc_session_chain_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    return session_method_graph_bound(s,id,receipt,q,retire,GSC_SENTIENT_SET_FRIENDLY_CHAIN) &&
        q->operand.node.epoch && q->operand.node.generation==1 &&
        q->operand.node.index<GSC_NODE_QUERY_CAPACITY;
}
int gsc_session_chain_graph_ref(GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t),GscMapExecutionCertificate map,
    GscNodeScriptRef ref) {
    if(!map.receipt || !map.current ||
       !gsc_session_chain_graph_bound(s,id,receipt,q,retire) ||
       q->operand.node.epoch!=map.receipt ||
       s->node_script_selection.map_certificate.receipt!=map.receipt ||
       s->node_script_selection.map_certificate.current!=map.current ||
       !session_node_scripts_current(s) ||
       !gsc_session_chain_graph_bound(s,id,receipt,q,retire))return 0;
    return (!ref.cache && !ref.entry) || gsc_runtime_node_script_current(s->runtime,ref);
}
int gsc_session_prediction_graph_refs(GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t),GscMapExecutionCertificate map,
    const GscNodeScriptRef *refs,unsigned count) {
    unsigned i;
    if(!refs || !count || count>2048 || !map.receipt || !map.current ||
       !gsc_session_prediction_graph_bound(s,id,receipt,q,retire) ||
       s->node_script_selection.map_certificate.receipt!=map.receipt ||
       s->node_script_selection.map_certificate.current!=map.current ||
       !session_node_scripts_current(s) ||
       !gsc_session_prediction_graph_bound(s,id,receipt,q,retire))return 0;
    /* Cache checks are pure. Do not replay all map callbacks per node. */
    for(i=0;i<count;++i)if((refs[i].cache || refs[i].entry) &&
        !gsc_runtime_node_script_current(s->runtime,refs[i]))return 0;
    return 1;
}

int gsc_session_actor_ground(GscSession *s,const GscActorMethodRequest *q,
    int (*current)(void *),void *context,int commit) {
    const SessionActorMethodLease *l;
    if(!gsc_session_actor_method_bound(s,q,current,context))return 0;
    l=s->actor_method_active;
    return gsc_runtime_actor_ground(s->runtime,l->input,l->vm_current,l->vm_context,commit) &&
        gsc_session_actor_method_bound(s,q,current,context);
}

int gsc_session_actor_method_note(GscSession *s,const GscActorMethodRequest *q,
    int (*current)(void *),void *context,unsigned count,const char *event,const char *payload) {
    const SessionActorMethodLease *l;
    if(!gsc_session_actor_method_bound(s,q,current,context))return 0;
    l=s->actor_method_active;
    return gsc_runtime_actor_method_note(s->runtime,l->input,l->vm_current,l->vm_context,count,event,payload);
}

/* No Session snapshot, aggregate counters or map callbacks on this path. */
int64_t gsc_session_actor_frame_origin(const GscSession *s,uint64_t id,uint64_t runtime,
                                    uint64_t generation,int now) {
    if(!s || !id || !s->busy || s->abort_requested || s->view.error[0] ||
       s->view.session_id!=id || s->view.state!=GSC_SESSION_RUNNING ||
       !s->program || !s->runtime || !s->r237_frame_buckets_enabled ||
       s->view.origin_host_ms<0 || s->view.origin_host_ms>now || s->view.last_host_ms!=now ||
       s->view.logical_ms!=(int64_t)now-s->view.origin_host_ms ||
       !gsc_runtime_actor_frame_current(s->runtime,s->program,runtime,generation,s->view.logical_ms))return -1;
    return s->view.origin_host_ms;
}

static int session_actor_method_invoke(void *opaque, const GscActorMethodRequest *input,
                                       GscActorMethodReply *out, char *error, size_t cap,
                                       int (*current)(void *), void *context) {
    GscSession *s = opaque;
    SessionActorMethodLease lease = {0};
    GscActorMethodReply reply = {0};
    int ok;

    if (!s || !input || !out || !current || (cap && !error) ||
        !session_actor_method_separate(s, input, sizeof(*input)) ||
        !session_actor_method_separate(s, out, sizeof(*out)) ||
        !session_actor_method_separate(s, error, cap) ||
        session_animation_namespace_overlap(input, sizeof(*input), out, sizeof(*out)) ||
        session_animation_namespace_overlap(input, sizeof(*input), error, cap) ||
        session_animation_namespace_overlap(out, sizeof(*out), error, cap))
        return 0;
    lease.session = s;
    lease.runtime = s->runtime;
    lease.session_id = s->view.session_id;
    lease.origin = s->view.origin_host_ms;
    lease.host = s->actor_method;
    lease.map = s->actor_method_map;
    lease.input = input;
    lease.vm_current = current;
    lease.vm_context = context;
    memcpy(&lease.original, input, sizeof(lease.original));
    if (!lease.session_id || !lease.runtime || !lease.original.runtime_identity ||
        !lease.map.current || !lease.map.receipt || input->entity.epoch != lease.map.receipt ||
        lease.origin < 0 || lease.origin > INT32_MAX || input->now_ms < 0 ||
        input->now_ms > INT32_MAX - lease.origin)
        return 0;
    lease.host_now = (int)(lease.origin + input->now_ms);
    memcpy(&lease.forwarded, &lease.original, sizeof(lease.forwarded));
    lease.forwarded.now_ms = lease.host_now;
    lease.forwarded.initializing =
        input->method == GSC_ACTOR_TELEPORT && gsc_runtime_model_starting(lease.runtime);
    if (s->actor_method_active || !session_actor_method_current(&lease))
        return 0;
    s->actor_method_active=&lease;
    ok = lease.host.invoke(lease.host.user, &lease.forwarded, &reply, error, cap,
                           session_actor_method_current, &lease);
    s->actor_method_active=NULL;
    if (ok != 1 || !session_actor_method_current(&lease))
        return 0;
    *out = reply;
    return 1;
}
