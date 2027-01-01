/* R96 bounded payload delivery. Waiter slots are reserved together before
 * registration; notification performs no allocation and no partial binding. */
static int payload_value_valid(const GscRuntime *r,const Value *v) {
    int k;
    switch(v->kind) {
      case V_UNDEFINED:return 1;
      case V_NUMBER:return isfinite(v->number);
      case V_STRING:return memchr(v->str,0,sizeof(v->str))!=NULL;
      case V_VECTOR:
        for(k=0;k<3;k++)if(!isfinite(v->vector[k]))return 0;
        return 1;
      case V_ENTITY:return v->entity.epoch&&v->entity.generation;
      case V_STRUCT:return world_handle(r,v->object)&&struct_value_valid(r,v);
      case V_ARRAY:return array_value_valid(r,v->array)&&animation_value_exportable(r,v);
      case V_FUNCTION:return function_value_valid(r,v);
      default:return 0;
    }
}
#include "gsc_vm_waittillmatch.inc"
static int payload_register(GscRuntime *r,Task *task,Frame *frame,
    const VmEventSource *source,const char *event,const int *args,int argc,int line) {
    int slots[GSC_EVENT_PAYLOAD_CAPACITY],n,k,unique=0,base=frame->local_count;
    char names[GSC_EVENT_PAYLOAD_CAPACITY][64];
    if(argc<1||argc>MAX_PARAMS)return rfail(r,line,"invalid payload wait arity");
    for(n=1;n<argc;n++) {
        const char *name=r->program->expr[args[n]].name;
        if(r->anim_data_enabled&&!strcmp(name,"anim"))return rfail(r,line,"selected anim cannot be a waittill output");
        if(game_array_selected(r,name))return rfail(r,line,"selected game cannot be a waittill output");
        k=frame_local_find55(frame,name,0);
        if(k<0) {
            for(k=0;k<unique;k++)if(!strcmp(names[k],name))break;
            if(k==unique) {
                if(base+unique>=MAX_LOCALS)return rfail(r,line,"waittill output local limit");
                if(frame->compact && stack_local_key(frame->compact->layout,name)<0)
                    return rfail(r,line,"unlinked waittill output");
                str_copy(names[unique++],64,name);
            }
            k+=base;
        }
        slots[n-1]=k;
    }
    if((r->blast_enabled||r->r237_frame_buckets_enabled)&&r->next_blast_wait_serial==UINT64_MAX)
        return rfail(r,line,"event registration serial exhausted");
    /* Capacity for ALL unique bindings has passed; commit cannot fail. A
     * preexisting local retains its value until the notification is delivered. */
    for(k=0;k<unique;k++) {
        if(frame_local_reserve(r,frame,names[k],line)!=base+k) return 0;
    }
    task->event_frame=(int)(frame-task->frames);task->event_count=argc-1;
    task->event_match_active=task->event_filter_count=0;
    memset(task->event_filters,0,sizeof(task->event_filters));
    for(k=0;k<argc-1;k++)task->event_slots[k]=slots[k];
    event_store_waiter(task,source);
    if(r->blast_enabled||r->r237_frame_buckets_enabled)task->blast_wait_serial=r->next_blast_wait_serial++;
    str_copy(task->event,sizeof(task->event),event);event_wait_commit(r,task);if(r->precache_string_enabled)precache_string_wait_boundary(r,task);
    return 1;
}
static int payload_matches_source(const Task *task,const VmEventSource *source,const char *event) {
    return task->status==TASK_EVENT && task->event_scope==source->scope &&
        (source->scope!=EVENT_STRUCT || task->event_struct_id==source->object) &&
        (source->scope!=EVENT_ENTITY || entity_ref_equal(&task->event_owner,&source->entity)) &&
        (source->scope!=EVENT_PATH_NODE || node_ref_equal(&task->event_node,&source->node)) &&
        (source->scope!=EVENT_VEHICLE_NODE || vehicle_node_ref_equal(&task->event_vehicle,&source->vehicle)) &&
        !strcmp(task->event,event);
}
static int payload_matches(const Task *task,const GscEntityRef *owner,const char *event) {
    VmEventSource source=event_source(owner,0);
    return payload_matches_source(task,&source,event);
}
static int blast_waiter_selected(const Task *task,const GscBlastWaiterSet *selected) {
    size_t n;if(!selected)return 1;
    for(n=0;n<selected->count;n++)if(selected->registrations[n].task_serial==task->serial&&
        selected->registrations[n].registration_serial==task->blast_wait_serial)return 1;
    return 0;
}
#include "gsc_vm_event_order.inc"
static int payload_deliver_source(GscRuntime *r,const VmEventSource *source,const char *event,
    const Value *values,int count,int line,const GscBlastWaiterSet *selected,
    GscDamageFence final,void *context) {
    int n,k,awakened=0,queued=0,compact_count=0;
    const int ordered=r->r237_frame_buckets_enabled;
    const uint64_t registration_limit=r->next_blast_wait_serial;
    int first=0,limit=0,cancel=0;
    Task *batch=NULL;int unordered=0;
    Value undefined = {0};
    StackValue cells[GSC_EVENT_PAYLOAD_CAPACITY] = {{0}};
    if(count<0||count>GSC_EVENT_PAYLOAD_CAPACITY||(!values&&count)) {
        rfail(r,line,"invalid event payload count");return -1;
    }
    for(k=0;k<count;k++)if(!payload_value_valid(r,&values[k])) {
        rfail(r,line,"unsupported event payload value");return -1;
    }
    /* Validate every matched binding before writing any waiter. Registration
     * already reserved storage, so this is an allocation-free atomic commit. */
    for(n=notify_next(r,source,0);n<r->task_count;n=notify_next(r,source,n+1)) {
        Task *task=task_at(r,n);
        /* Only the executing interpreter can register endon. Callbacks
         * here can retire subscriptions, never create new ones. Include
         * timed and already queued tasks, even for an empty delivery. */
        if(ordered&&task->endon_count&&endon_position(r,task,source,event)>=0){
            cancel=1;continue;
        }
        if(!payload_matches_source(task,source,event)||!blast_waiter_selected(task,selected))continue;
        if(!ordered&&endon_position(r,task,source,event)>=0)continue;
        if(!waittillmatch_matches(task,values,count))continue;
        if(r->owned_wait_delivery_enabled&&(!task->map_certificate.receipt||!task->map_certificate.current)) {
            rfail(r,line,"native delivered waiter lacks its own map certificate");return -1;
        }
        if(!entity_certificate_current(r,task)) {
            if(r->error[0])return -1;
            continue;
        }
        if(!stack_event_delivery_validate(r,task)){rfail(r,line,"event archive delivery owner expired");return -1;}
        if(task->event_frame<0||task->event_frame>=task->depth||
           task->event_count<0||task->event_count>GSC_EVENT_PAYLOAD_CAPACITY) {
            rfail(r,line,"invalid event waiter frame");return -1;
        }
        for(k=0;k<task->event_count;k++)if(task->event_slots[k]<0||
            task->event_slots[k]>=task->frames[task->event_frame].local_count) {
            rfail(r,line,"invalid event waiter binding");return -1;
        }
        if(task->frames[task->event_frame].compact && task->event_count>compact_count)
            compact_count=task->event_count;
        if(ordered){
            if(!task->blast_wait_serial||task->blast_wait_serial>=registration_limit||task->delivery_next){
                rfail(r,line,"missing wait identity or active payload link");return -1;
            }
            if(task->r237_enqueued){rfail(r,line,"R237 waiter already queued");return -1;}
            if(!queued)first=n;
            limit=n+1;queued++;
        }
    }
    /* A waiter certificate may retire the source command. Check before
     * changing any subscription, continuation or queue entry. */
    if(final&&(final(context)!=1||r->error[0]))return -1;
    if(r->r237_frame_buckets_enabled&&!r237_queue_available(r,queued,line))return -1;
    /* Reserve at most one reference per actual payload before changing any
     * waiter or endon. Every destination has already reserved its slot. */
    if(compact_count>count)compact_count=count;
    for(k=0;k<compact_count;k++) {
        if(!stack_value_pack(&r->stack_strings,&values[k],&cells[k])) {
            rfail(r,line,"cannot retain event payload");
            awakened=-1;
            goto release_payload;
        }
    }
    if(!ordered||cancel)endon_cancel_source(r,source,event);
    /* Keep only a slot interval and a registration ceiling across the
     * fence. No borrowed Task pointer survives a callback. Recheck the
     * remaining registrations before forming the callback-free batch.
     * With no waiter this is empty, with one it visits just that slot. */
    if(ordered){
        for(n=first;n<limit;n++){
            Task *t=task_at(r,n);
            if(t->blast_wait_serial>=registration_limit||
               !payload_matches_source(t,source,event)||!blast_waiter_selected(t,selected)||
               !waittillmatch_matches(t,values,count))continue;
            if(batch&&batch->blast_wait_serial>t->blast_wait_serial)unordered=1;
            t->delivery_next=batch;batch=t;
        }
        if(unordered)batch=payload_descending(batch);
    }
    n=0;
    while(ordered?batch!=NULL:n<r->task_count){
        Task *task;Frame *frame;
        if(ordered)task=payload_pop(&batch);
        else {
            task=task_at(r,n++);
            if(!payload_matches_source(task,source,event)||!blast_waiter_selected(task,selected))continue;
            if(!waittillmatch_matches(task,values,count))continue;
        }
        if(r->r237_frame_buckets_enabled&&!r237_queue_offer(r,task,r237_bucket(r),line)) {
            awakened=-1;
            goto release_payload;
        }
        array_task_dirty(r,task);
        frame=&task->frames[task->event_frame];
        for(k=0;k<task->event_count;k++) {
            int slot=task->event_slots[k];
            if(frame->compact) {
                /* A missing actual is a zero (undefined) cell. */
                stack_value_copy(&r->stack_strings,&frame->compact->values[slot],&cells[k]);
            } else {
                frame_classic_value_store(frame,slot,k<count?values+k:&undefined);
            }
        }
        if(r->frame_cadence_enabled){task->wake_ms=r->cadence_drain_ms;task->cadence_event_resume=1;}
        task->event_match_active=task->event_filter_count=0;
        memset(task->event_filters,0,sizeof(task->event_filters));
        /* Payload locals and queue membership are committed. Only this wait
         * is consumed; the task retains its original independent owners. */
        if(r->owned_wait_delivery_enabled)clear_wait_owner(task);
        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;
    }
release_payload:
    while(batch)payload_pop(&batch);
    for(k=0;k<compact_count;k++)stack_value_clear(&r->stack_strings,&cells[k]);
    return awakened;
}
static int payload_deliver_guarded(GscRuntime *r,const GscEntityRef *owner,const char *event,
    const Value *values,int count,int line,const GscBlastWaiterSet *selected,uint32_t object,
    GscDamageFence final,void *context) {
    VmEventSource source=event_source(owner,object);
    return payload_deliver_source(r,&source,event,values,count,line,selected,final,context);
}
static int payload_deliver_selected(GscRuntime *r,const GscEntityRef *owner,const char *event,
    const Value *values,int count,int line,const GscBlastWaiterSet *selected) {
    return payload_deliver_guarded(r,owner,event,values,count,line,selected,0,NULL,NULL);
}
static int payload_deliver(GscRuntime *r,const GscEntityRef *owner,const char *event,
    const Value *values,int count,int line) {
    return payload_deliver_selected(r,owner,event,values,count,line,NULL);
}
/* Validation of waiter certificates may call back into the map. A node
 * notify still needs the same live receiver at the commit boundary. */
typedef struct {
    GscRuntime *r;Task *task;uint64_t serial;
    const VmEventSource *source;int now,line;
} NodeEventGuard;
/* A configured root born before any resource job has serial zero.
 * Match the issued serial and live task, including after host validation. */
static int node_event_task(const GscRuntime *r,const Task *t) {
    return t&&r->executing_task==t&&task_member(r,t)&&t->serial<r->next_serial;
}
static int node_event_current(void *opaque) {
    NodeEventGuard *guard=opaque;
    GscRuntime *r=guard->r;
    Task *t=guard->task;
    const VmEventSource *source=guard->source;
    int live=0;
    if(!node_event_task(r,t)||t->status!=TASK_READY||t->context_retired||
       t->serial!=guard->serial||r->now_ms!=guard->now)
        return rfail(r,guard->line,"node event task changed");
    if(source->scope==EVENT_PATH_NODE){
        if(!node_ref_live(r,&source->node,guard->line,&live))return 0;
    }else if(source->scope==EVENT_VEHICLE_NODE){
        if(!vehicle_node_ref_live(r,&source->vehicle,guard->line,&live))return 0;
    }else return rfail(r,guard->line,"invalid node event source");
    if(!live||!node_event_task(r,t)||t->serial!=guard->serial||t->status!=TASK_READY||
       t->context_retired||r->now_ms!=guard->now)
        return rfail(r,guard->line,"node event receiver is stale");
    return 1;
}
static int run_payload_event(GscRuntime *r,Task *task,Frame *frame,int descriptor,
    const Value *receiver,const Value *values,const int *args,int argc,int line) {
    char event[128];VmEventSource source={0};int alive;
    NodeEventGuard guard={0};
    if(!r->event_payloads_enabled||argc<1||argc>MAX_PARAMS||
       !event_string(r,values[0],event,sizeof(event),line))return 0;
    if(receiver) {
        if(receiver->kind==V_ENTITY) {
            int checked=0;
            source=event_source(&receiver->entity,0);
            /* This is only the event source, never a waiter or a body
             * certificate. Reuse the opening check only after a successful
             * native allocation read on the exact executing Actor. Failed
             * validation keeps both post-read fences in the original order. */
            if(r->events_enabled&&source.entity.epoch&&source.entity.generation&&
               task&&task==r->executing_task&&task->status==TASK_READY&&!task->context_retired&&
               !r->state_arena_busy&&!r->entity_prepare_busy&&!r->entity_certificate_busy&&
               r->readonly_context.developer_after_program&&r->readonly_context.actor_current&&
               readonly_certificate_matches(&r->readonly_context.developer_program,&r->anim_data)&&
               actor_same_native_reader(r,task,&source.entity)){
                alive=entity_validate_read(r,&source.entity,&checked,0)==1;
                if(r->error[0])alive=-1;
            }else alive=event_owner_live(r,&source.entity);
            if(!checked&&!entity_task_current(r))return 0;
            if(alive<0)return 0;
            if(!alive)return rfail(r,line,"entity event owner is stale or missing");
        } else if(receiver->kind==V_STRUCT) {
            if(world_handle(r,receiver->object))return rfail(r,line,"world event owner requires class authority");
            if(!struct_value_valid(r,receiver))return rfail(r,line,"invalid structure event owner");
            source=event_source(NULL,receiver->object);
        } else if(receiver->kind==V_VEHICLE_NODE||receiver->kind==V_NODE) {
            if(!node_event_task(r,task))
                return rfail(r,line,"node event task unavailable");
            if(receiver->kind==V_NODE){
                source.scope=EVENT_PATH_NODE;source.node=receiver->node;
            }else{
                source.scope=EVENT_VEHICLE_NODE;source.vehicle=receiver->vehicle_node;
            }
            guard.r=r;guard.task=task;guard.serial=task->serial;guard.now=r->now_ms;
            guard.source=&source;guard.line=line;
            if(!node_event_current(&guard))return 0;
        } else if(receiver->kind!=V_LEVEL)return rfail(r,line,"unsupported script event receiver");
    }
    if(descriptor==ENTITY_EVENT_ENDON) {
        if(argc!=1)return rfail(r,line,"endon requires exactly one event name");
        return endon_register_source(r,task,&source,event,line);
    }
    if(descriptor==ENTITY_EVENT_WAITTILLMATCH)
        return waittillmatch_register(r,task,frame,&source,event,values+1,argc-1,line);
    if(descriptor==ENTITY_EVENT_WAITTILL)
        return payload_register(r,task,frame,&source,event,args,argc,line);
    if(descriptor!=ENTITY_EVENT_NOTIFY)return rfail(r,line,"invalid payload event descriptor");
    return payload_deliver_source(r,&source,event,values+1,argc-1,line,NULL,
        guard.source?node_event_current:NULL,&guard)>=0;
}
/* Copy every public byte range before entering a validation callback. No
 * external handles or runtime pointers are accepted, and stale entity values
 * remain opaque until dereference. Malformed requests leave the VM unchanged. */
static int payload_external_copy(const GscEventValue *values,size_t count,Value *out) {
    size_t n;int k;GscEventValue copy[GSC_EVENT_PAYLOAD_CAPACITY];
    if(count>GSC_EVENT_PAYLOAD_CAPACITY||(!values&&count))return 0;
    if(count)memcpy(copy,values,count*sizeof(copy[0]));
    for(n=0;n<count;n++) {
        Value *v=&out[n];memset(v,0,sizeof(*v));
        switch(copy[n].kind) {
          case GSC_EVENT_UNDEFINED:break;
          case GSC_EVENT_NUMBER:
            if(!isfinite(copy[n].number))return 0;
            v->kind=V_NUMBER;v->number=copy[n].number;break;
          case GSC_EVENT_STRING:
            if(!memchr(copy[n].string,0,sizeof(copy[n].string)))return 0;
            v->kind=V_STRING;memcpy(v->str,copy[n].string,sizeof(v->str));break;
          case GSC_EVENT_VECTOR:
            for(k=0;k<3;k++)if(!isfinite(copy[n].vector[k]))return 0;
            v->kind=V_VECTOR;memcpy(v->vector,copy[n].vector,sizeof(v->vector));break;
          case GSC_EVENT_ENTITY:
            if(!copy[n].entity.epoch||!copy[n].entity.generation)return 0;
            v->kind=V_ENTITY;v->entity=copy[n].entity;break;
          default:return 0;
        }
    }
    return 1;
}
