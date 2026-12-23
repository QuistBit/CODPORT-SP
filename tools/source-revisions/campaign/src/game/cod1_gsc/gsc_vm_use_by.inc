/* GAME 32580. GetEntity(0), notify the receiver with the activator, then
 * dispatch the receiver's use function. Queued waiters observe the result
 * after this native statement. The notification survives a handler error. */
typedef struct {
    DamageActivation activation;
    GscEntityUseRequest q,seal;
    GscEntityUseAction call;
    void *user;
    uint64_t runtime;
    int checking,failed;
} GscUseByVm;
static int use_by_scope(const GscUseByVm *b){
    GscRuntime *r=b->activation.r;
    return !b->failed&&b->seal.program&&b->seal.program==gsc_runtime_program_identity(r)&&
        damage_activation_live(&b->activation,b->runtime,b->seal.now_ms)&&
        r->entity_collision_enabled&&r->entity_collision.use_by==b->call&&
        r->entity_collision.user==b->user&&!memcmp(&b->q,&b->seal,sizeof(b->q));
}
static int use_by_current(void *opaque){
    GscUseByVm *b=opaque;
    GscRuntime *r=b->activation.r;
    int ok;
    if(b->checking||!use_by_scope(b)){b->failed=1;return 0;}
    b->checking=1;
    ok=entity_method_finish(r,&b->seal.owner,b->activation.line)==1&&use_by_scope(b)&&
       entity_method_finish(r,&b->seal.activator,b->activation.line)==1&&use_by_scope(b);
    b->checking=0;
    if(!ok)b->failed=1;
    return ok;
}
static int entity_use_by_invoke(GscRuntime *r,const Value *self,const Value *args,int argc,int line){
    GscUseByVm b={0};
    Value actor={0};
    char error[256]={0};
    int ok=0;
    if(!self||self->kind!=V_ENTITY||argc<1||argc>MAX_PARAMS||!args||args->kind!=V_ENTITY||
       !self->entity.epoch||self->entity.epoch!=args->entity.epoch||
       !self->entity.generation||!args->entity.generation||
       !r->event_payloads_enabled||!r->entity_collision_enabled||!r->entity_collision.use_by||
       !damage_activation_begin(&b.activation,r,line))
        return rfail(r,line,"useBy requires an entity, activator and current GAME service");
    b.call=r->entity_collision.use_by;b.user=r->entity_collision.user;
    b.q.owner=self->entity;b.q.activator=args->entity;b.q.now_ms=r->now_ms;
    b.q.program=gsc_runtime_program_identity(r);
    b.seal=b.q;b.runtime=r->array_token;
    actor.kind=V_ENTITY;actor.entity=b.seal.activator;
    r->entity_method_busy=1;
    if(use_by_current(&b)&&
       payload_deliver_guarded(r,&b.seal.owner,"trigger",&actor,1,line,NULL,0,use_by_current,&b)>=0&&
       use_by_current(&b)){
        ok=b.call(b.user,&b.q,error,sizeof(error),use_by_current,&b)==1&&use_by_current(&b);
        error[sizeof(error)-1]=0;
    }
    r->entity_method_busy=0;
    if(r->error[0])return 0;
    if(r->executing_task==b.activation.task&&r->executing_task->status==TASK_DEAD)return 1;
    return ok||rfail(r,line,"useBy refused: %s",error[0]?error:"service or entity changed");
}
