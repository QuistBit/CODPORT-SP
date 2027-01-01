/* A script blast can hit several recipients. Each notification belongs to
 * the currently executing command, including the time root, frame and map.
 * A resumed waiter runs in its ordinary bucket, never inside GAME damage. */
typedef struct BlastVmScope {
    DamageActivation activation;
    GscBlastHost host;
    GscBlastEvent event,seal;
    GscMapExecutionCertificate map;
    GscWorldCurrent current;
    const void *borrow;
    GscWorldEvent message;
    uint64_t runtime;
    int now,checking,failed;
} BlastVmScope;
int gsc_runtime_select_blast_world_events(GscRuntime *r){
    if(!r||r->started||r->advancing||r->error[0]||r->blast_world_enabled||
       !r->r237_frame_buckets_enabled||
       !r->blast_enabled||!r->blast.radius||!r->entities_enabled||
       !r->structs_enabled||!r->event_payloads_enabled)return 0;
    r->blast_world_enabled=1;return 1;
}
int gsc_runtime_blast_player_filter(const GscRuntime *r,const GscProgram *program,uint64_t epoch){
    if(!r||!program||!epoch||!r->started||r->advancing||r->error[0]||
       r->program!=program||!r->array_token||!r->blast_enabled||!r->blast.radius||
       r->blast_operation||r->entity_method_busy||(r->world_epoch&&r->world_epoch!=epoch))return -1;
    if(program->training_opening_selected)
        return r->native_turret_events_enabled&&!program->blast_filter_selected&&
            !r->blast_world_enabled&&!r->blast_ignore_player?0:-1;
    if(!program->blast_filter_selected||!r->blast_world_enabled)return -1;
    return r->blast_ignore_player==0||r->blast_ignore_player==1?r->blast_ignore_player:-1;
}
static int blast_vm_current(const BlastVmScope *b){
    GscRuntime *r=b->activation.r;
    const Task *t=b->activation.task;
    return r->blast_operation==b&&!b->failed&&r->blast_world_enabled&&
        damage_activation_live(&b->activation,b->runtime,b->now)&&
        t->map_certificate.current==b->map.current&&t->map_certificate.receipt==b->map.receipt&&
        b->host.radius==r->blast.radius&&b->host.user==r->blast.user&&
        !memcmp(&b->event,&b->seal,sizeof(b->seal));
}
uint64_t gsc_runtime_blast_world_identity(const GscRuntime *r,uint64_t epoch,int logical){
    const BlastVmScope *b=r?r->blast_operation:NULL;
    return b&&!b->checking&&b->activation.r==r&&b->now==logical&&epoch&&
        b->map.receipt==epoch&&blast_vm_current(b)?b->runtime:0;
}
static int blast_vm_event_final(void *opaque){
    BlastVmScope *b=opaque;
    GscRuntime *r=b->activation.r;
    return b->checking&&blast_vm_current(b)&&entity_certificate_current(r,b->activation.task)&&
        blast_vm_current(b)&&event_owner_live(r,&b->message.owner)==1&&blast_vm_current(b)&&
        b->current(b->borrow,b->message)==1&&blast_vm_current(b);
}
static int blast_vm_deliver(GscRuntime *r,GscWorldEvent e,GscWorldCurrent current,const void *borrow,int trigger){
    BlastVmScope *b=r?r->blast_operation:NULL;
    Value values[2];
    int matched=-1;
    if(!b)return -1;
    if(!current||!borrow||(trigger&&e.damage)||b->checking||!blast_vm_current(b)||!e.owner.generation||
       e.owner.epoch!=b->map.receipt||e.epoch!=b->map.receipt||
       (e.damage!=0&&e.damage!=1)||(e.damage?e.take<=0:e.take!=0)){
        b->failed=1;return -1;
    }
    b->checking=1;b->current=current;b->borrow=borrow;b->message=e;
    if(blast_vm_event_final(b)&&world_object(r,e.epoch,values+e.damage)){
        if(e.damage)scalar_integer(values,e.take);
        matched=payload_deliver_guarded(r,&e.owner,trigger?"trigger":e.damage?"damage":"death",values,1+e.damage,
            b->activation.line,NULL,0,blast_vm_event_final,b);
    }
    b->checking=0;b->current=NULL;b->borrow=NULL;
    if(matched<0||!blast_vm_current(b)){b->failed=1;return -1;}
    return matched;
}
int gsc_runtime_blast_world_event(GscRuntime *r,GscWorldEvent e,GscWorldCurrent current,const void *borrow){
    return blast_vm_deliver(r,e,current,borrow,0);
}
int gsc_runtime_blast_world_trigger(GscRuntime *r,GscWorldEvent e,GscWorldCurrent current,const void *borrow){
    return blast_vm_deliver(r,e,current,borrow,1);
}
static int blast_emit_world_scope(GscRuntime *r,const GscBlastEvent *event,int line,char *error,size_t cap){
    BlastVmScope b={0};
    int accepted;
    if(r->blast_operation||!damage_activation_begin(&b.activation,r,line))return 0;
    b.map=b.activation.task->map_certificate;
    if(!b.map.current||!b.map.receipt)return 0;
    b.runtime=r->array_token;b.now=r->now_ms;b.host=r->blast;b.event=b.seal=*event;
    r->entity_method_busy=1;r->blast_operation=&b;
    accepted=blast_vm_current(&b)&&entity_certificate_current(r,b.activation.task)&&blast_vm_current(&b)&&
        b.host.radius(b.host.user,b.now,&b.event,error,cap)==1&&blast_vm_current(&b);
    r->blast_operation=NULL;r->entity_method_busy=0;
    return accepted;
}
