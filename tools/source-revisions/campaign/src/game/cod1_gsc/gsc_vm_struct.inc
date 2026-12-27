/* R148 bounded runtime-owned structure identities. Shared Value copies retain
 * field ownership; no engine entity, original heap/refcount/GC or save format.
 * The runtime token prevents a handle from another runtime being accepted.
 * Objects and their fixed field records live until the owning runtime ends. */
/* V_STRUCT is the port's runtime-owned object transport. The class
 * directory and spawnstruct share identity semantics, not permissions.
 * Class-0 WORLD is the sole supported class key here. */
static int world_handle(const GscRuntime *r,uint32_t id){
    return r&&r->world_epoch&&id>UINT32_MAX-r->world_issued;
}
static int struct_identity_valid(const GscRuntime *r,uint32_t object,uint64_t token) {
    return r&&r->structs_enabled&&r->array_token&&token==r->array_token&&
        object&&(object<=r->struct_count||world_handle(r,object));
}
static int struct_value_valid(const GscRuntime *r,const Value *value) {
    return r&&r->structs_enabled&&value&&value->kind==V_STRUCT&&
        struct_identity_valid(r,value->object,value->object_token);
}
/* Original tag 7 compares VM object references, including dead references,
 * rather than their fields or current host liveness. The port has separate
 * identity namespaces: never compare a Struct ID, array handle or entity slot
 * across kinds. Owned COW array handles are rewritten in every live root at
 * safe-point collection; the comparison itself cannot collect or reenter. */
static int object_reference_compare(GscRuntime *r,int op,const Value *a,
                                    const Value *b,int line,Value *out) {
    const Value *values[2];int n,equal;
    if(op!=T_EQ&&op!=T_NE)
        return rfail(r,line,"unsupported object reference operator");
    values[0]=a;values[1]=b;
    for(n=0;n<2;n++) {
        const Value *v=values[n];
        if(v->kind==V_STRUCT) {
            if(!struct_value_valid(r,v))
                return rfail(r,line,"invalid structure comparison identity");
        } else if(v->kind==V_ARRAY&&r->r238_array_value_cow_enabled&&r->game_array_enabled) {
            /* Older tokenless/shared-mutation profiles have no qualified
             * ownership/COW contract at this boundary. Keep them strict. */
            if(!r238_array_value_valid(r,v))
                return rfail(r,line,"invalid array comparison identity");
        } else if(v->kind==V_ENTITY&&r->event_payloads_enabled) {
            if(!v->entity.epoch||!v->entity.generation)
                return rfail(r,line,"malformed entity comparison identity");
        } else return rfail(r,line,"unsupported object comparison type");
    }
    equal=a->kind==b->kind&&(a->kind==V_STRUCT?
        a->object==b->object:a->kind==V_ARRAY?
        a->array==b->array:entity_ref_equal(&a->entity,&b->entity));
    memset(out,0,sizeof(*out));out->kind=V_NUMBER;out->integer=1;
    out->number=(float)(op==T_EQ?equal:!equal);return 1;
}
static int struct_call(GscRuntime *r,const Value *args,int argc,int line,Value *out) {
    Value result;
    if(!r)return 0;
    if(!r->structs_enabled||!r->state_enabled||!r->arrays_enabled||
       !r->array_token||r->error[0]||!out||(!args&&argc)||
       struct_static_issues(GSC_STRUCT_SPAWN,argc))
        return rfail(r,line,"invalid spawnstruct invocation");
    /* Every supplied argument expression was evaluated by the ordinary VM
     * call path. The CreateStruct service consumes none of those values. */
    /* A structure handle is an identity, not an index into field storage.
     * The original map continually allocates empty synchronization objects.
     * Keep each issued handle unique for this runtime, including after every
     * waiter has returned. The existing field arena still bounds storage. */
    /* Full map sessions can run spawnstruct on each animation cycle,
     * regardless of the weapon declarations chosen by the loader. Never
     * recycle a wait source. WORLD grows downward from the other end. */
    if(r->struct_count>=UINT32_MAX-r->world_issued ||
       (r->struct_count>=GSC_STRUCT_CAPACITY && !map_continuation_storage(r) &&
        !(r->r237_frame_buckets_enabled&&r->program->carbine_items_selected)))
        return rfail(r,line,"structure object limit");
    memset(&result,0,sizeof(result));result.kind=V_STRUCT;
    result.object=(uint32_t)++r->struct_count;result.object_token=r->array_token;
    *out=result;return 1;
}
