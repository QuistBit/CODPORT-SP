/* R204-style native operation lifetime, restricted to an explicitly selected
 * SHOOT. Task identity remains pinned after its own endon. */
static int payload_deliver(GscRuntime*,const GscEntityRef*,const char*,const Value*,int,int);
static int endon_matches_owner(const GscRuntime*,const Task*,const GscEntityRef*,const char*,uint32_t);
typedef struct {
 GscRuntime*r;Task*task;uint64_t serial,identity,root,frame,token;
 const GscProgram*program;GscMapExecutionCertificate map;
 GscEntityExecutionCertificate caller;
 GscTurretHost host;GscTurretRequest request,original;GscTurretReply reply;
 GscEntityRef victim,attacker,released,brush;
 GscTurretRayHit ray[GSC_TURRET_RAY_LIMIT];
 unsigned count,index;
 int now,line,active,checking,emitting,hit,damage,death,own_cancelled;
 uint64_t map_program;int slot,depth,fn,pc;
 char error[384];
} NativeTurretOperation;
static NativeTurretOperation *native_turret_active;
static uintptr_t native_turret_nonce;
static int native_turret_storage_overlap(const GscRuntime*r,const void*p,size_t n){
 (void)r;return native_turret_active&&Cod1ModelStringOverlap(p,n,native_turret_active,sizeof(*native_turret_active));
}
static NativeTurretOperation*native_turret_find(void*p,uint64_t token){
 NativeTurretOperation*l=native_turret_active;
 return l&&token&&l->token==token&&(uintptr_t)p==(uintptr_t)token?l:NULL;
}
/* The current script frame is part of a map command's authority. Only the
 * actual endon primitive can transfer its continuation to the native tail. */
static int native_turret_invocation(const NativeTurretOperation*l){
 const GscRuntime*r=l->r;const Task*t=l->task;
 if(!l->map_program)return 1;
 return r->program==l->program&&r->program->map_turret_events&&
    gsc_program_identity(l->program)==l->map_program&&l->slot>=0&&l->slot<r->task_count&&
    l->slot<task_directory_limit(r)&&task_at(r,l->slot)==t&&
    (l->own_cancelled||(t->status==TASK_READY&&!t->context_retired&&t->depth==l->depth&&
     t->frames[l->depth-1].fn==l->fn&&t->frames[l->depth-1].pc==l->pc));
}
static int native_turret_shape(NativeTurretOperation*l){
 GscRuntime*r=l?l->r:NULL;
 return l&&l->active&&l==native_turret_active&&r&&r->native_turret_events_enabled&&
  !r->error[0]&&r->advancing&&r->entity_method_busy&&r->executing_task==l->task&&
  l->task&&l->task->serial==l->serial&&native_turret_invocation(l)&&(l->task->status!=TASK_DEAD||l->own_cancelled)&&
  !memcmp(&l->task->certificate,&l->caller,sizeof(l->caller))&&
  !memcmp(&l->task->map_certificate,&l->map,sizeof(l->map))&&
  r->program==l->program&&r->array_token==l->identity&&r->now_ms==l->now&&
  r->r237_frame_generation==l->frame&&r237_owner_current(r,l->root)&&
  !memcmp(&r->turrets,&l->host,sizeof(l->host))&&!memcmp(&l->request,&l->original,sizeof(l->request));
}
static int native_turret_current(void*p,uint64_t token){
 NativeTurretOperation*l=native_turret_find(p,token);GscRuntime*r;GscMapExecutionCertificate map;int ok;
 if(!native_turret_shape(l))return 0;r=l->r;
 if(l->checking||r->entity_certificate_busy||r->entity_prepare_busy)return rfail(r,l->line,"native turret map validation reentered");
 map=l->map;if(!map.receipt||!map.current)return 0;
 l->checking=1;
 if(!l->own_cancelled)ok=entity_certificate_current(r,l->task);
 else {r->entity_certificate_busy=1;ok=map.current(map.receipt);r->entity_certificate_busy=0;}
 l->checking=0;
 if(memcmp(&map,&l->map,sizeof(map))||!native_turret_shape(l))return 0;
 if(ok!=0&&ok!=1)return rfail(r,l->line,"invalid native turret map result");return ok;
}
static int native_turret_current_raw(void*p){
 return native_turret_current(p,(uint64_t)(uintptr_t)p);
}
static void native_turret_endon_cancelled(GscRuntime*r,Task*task,const GscEntityRef*owner,const char*event,uint32_t object){
 NativeTurretOperation*l=native_turret_active;
 /* Observe the actual cancellation primitive, not status after arbitrary
  * validation callbacks which may have retired the Task for another reason. */
 if(l&&l->r==r&&l->task==task&&l->emitting&&native_turret_shape(l)&&!object&&owner&&
    ((l->brush.epoch&&entity_ref_equal(owner,&l->brush)&&(!strcmp(event,"damage")||!strcmp(event,"trigger")))||
     (entity_ref_equal(owner,&l->victim)&&(!strcmp(event,"damage")||!strcmp(event,"death")))||
     (l->released.epoch&&entity_ref_equal(owner,&l->released)&&!strcmp(event,"turretownerchange"))))
  l->own_cancelled=1;
}
static int native_turret_live(NativeTurretOperation*l,const GscEntityRef*input){
 GscEntityRef copy,expected;int alive;GscRuntime*r=l->r;void*token=(void*)(uintptr_t)l->token;
 if(!input||!native_turret_current(token,l->token))return 0;
 expected=copy=*input;
 if(!copy.epoch||!copy.generation||copy.epoch!=l->request.entity.epoch)return 0;
 l->checking=1;r->entity_certificate_busy=1;alive=r->entities.validate(r->entities.user,&copy);r->entity_certificate_busy=0;l->checking=0;
 if(!entity_ref_equal(&copy,&expected))return rfail(r,l->line,"native turret validator changed identity");
 if(alive!=0&&alive!=1)return rfail(r,l->line,"invalid native turret allocation result");
 return alive&&native_turret_current(token,l->token);
}
/* 48BD0 visits up to thirteen contacts. Reserve every actual damage
 * recipient before the first physical hit, while the originating VM
 * task and all allocations are still live. Empty/friendly passes never
 * enter this sequence. The single-hit host uses the old Begin directly. */
/* A trigger is neither a physical victim nor a release. Several brushes
 * may receive damage before the ray reserves its first body. */
static int native_turret_brush(void*p,uint64_t token,const GscEntityRef*source,
                                const GscEntityRef*trigger,int action,int amount){
 NativeTurretOperation*l=native_turret_find(p,token);
 GscEntityRef a,b;
 Value values[2]={{0}};
 int ok,count;
 if(!native_turret_shape(l)||!l->map_program||l->count||l->hit||l->damage||l->death||
    l->checking||l->emitting||!source||!trigger||
    (action==SH_DAMAGE?amount<=0:action!=SH_TRIGGER||amount!=0))return 0;
 a=*source;b=*trigger;
 /* An unoccupied map gun is its own attacker. The owner slot may
  * identify only the original allocation, never a later occupant. */
 if(!a.slot||!b.slot||a.slot==b.slot||b.slot==l->request.entity.slot||
    (a.slot==l->request.entity.slot&&!entity_ref_equal(&a,&l->request.entity))||
    (l->attacker.epoch&&!entity_ref_equal(&l->attacker,&a)))return 0;
 l->emitting=1;
 ok=native_turret_live(l,&a)&&native_turret_live(l,&b)&&
    entity_ref_equal(source,&a)&&entity_ref_equal(trigger,&b);
 if(ok){
  l->attacker=a;l->brush=b;
  count=action==SH_DAMAGE?2:1;
  if(count==2){values[0].kind=V_NUMBER;values[0].number=(float)amount;}
  values[count-1].kind=V_ENTITY;values[count-1].entity=a;
  ok=payload_deliver(l->r,&b,count==2?"damage":"trigger",values,count,l->line)>=0&&
     native_turret_live(l,&a)&&native_turret_live(l,&b)&&
     entity_ref_equal(source,&a)&&entity_ref_equal(trigger,&b);
  memset(&l->brush,0,sizeof(l->brush));
 }
 l->emitting=0;
 return ok&&native_turret_current(p,token);
}
static int native_turret_ray(void*p,uint64_t token,const GscEntityRef*actor,
 const GscTurretRayHit*input,unsigned count){
 NativeTurretOperation*l=native_turret_find(p,token);
 GscTurretRayHit v[GSC_TURRET_RAY_LIMIT];
 GscEntityRef a;
 if(!native_turret_shape(l)||!l->map_program||l->count||l->hit||l->damage||l->death||
    l->checking||l->emitting||!actor||!input||!count||count>GSC_TURRET_RAY_LIMIT)return 0;
 a=*actor;
 memcpy(v,input,count*sizeof(*v));
 if((l->attacker.epoch&&!entity_ref_equal(&l->attacker,&a))||
    (a.slot==l->request.entity.slot&&!entity_ref_equal(&a,&l->request.entity))||
    !native_turret_live(l,&a))return 0;
 for(unsigned i=0;i<count;++i){
  const GscTurretRayHit*h=v+i;
  if(h->take<=0||(unsigned)h->killed>1||h->victim.slot==a.slot||
     h->segment>GSC_TURRET_RAY_LIMIT||(h->segment&&!h->victim.slot)||
     h->victim.slot==l->request.entity.slot||!native_turret_live(l,&h->victim))return 0;
  if(h->release.epoch){
   if(!h->release.slot||h->release.slot==l->request.entity.slot||h->release.slot==a.slot||
      !native_turret_live(l,&h->release))return 0;
  }else if(h->release.slot||h->release.generation)return 0;
  for(unsigned j=0;j<count;++j){
   if(j<i){
    if(h->segment&&v[j].segment>=h->segment)return 0;
    /* A bullet may re-enter a previously wounded actor after another
     * physical segment. A replay or a replacement allocation is invalid. */
    if(h->victim.slot==v[j].victim.slot&&(!v[j].segment||v[j].segment+1>=h->segment||
       !entity_ref_equal(&h->victim,&v[j].victim)))return 0;
   }
   if(h->release.epoch&&(h->release.slot==v[j].victim.slot||
      (i!=j&&v[j].release.epoch&&h->release.slot==v[j].release.slot)))return 0;
  }
 }
 if(!entity_ref_equal(&a,actor)||memcmp(input,v,count*sizeof(*v)))return 0;
 l->attacker=a;memcpy(l->ray,v,count*sizeof(*v));l->count=count;
 return 1;
}
static int native_turret_begin(void*p,uint64_t token,const GscEntityRef*victim,const GscEntityRef*attacker){
 NativeTurretOperation*l=native_turret_find(p,token);GscEntityRef v,a;
 if(!native_turret_shape(l)||!victim||!attacker||l->hit||l->damage||l->death||l->emitting||l->checking)return 0;
 v=*victim;a=*attacker;
 if(l->count&&(l->index>=l->count||!entity_ref_equal(&v,&l->ray[l->index].victim)||
    !entity_ref_equal(&a,&l->attacker)))return 0;
 if(!native_turret_live(l,&v)||!native_turret_live(l,&a))return 0;
 l->victim=v;l->attacker=a;l->hit=1;return 1;
}
static int native_turret_emit(void*p,uint64_t token,int kind,int amount){
 NativeTurretOperation*l=native_turret_find(p,token);GscRuntime*r;Value values[2];const char*event;int matched,count;
 if(!native_turret_shape(l)||!l->hit||l->released.epoch||l->checking||l->emitting)return 0;r=l->r;
 if((kind!=GSC_NATIVE_TURRET_DAMAGE&&kind!=GSC_NATIVE_TURRET_DEATH)||
    (kind==GSC_NATIVE_TURRET_DAMAGE&&(l->damage||l->death||amount<=0))||
    (kind==GSC_NATIVE_TURRET_DEATH&&l->death))return rfail(r,l->line,"invalid native turret event order");
 if(l->count){
  const GscTurretRayHit*h=l->ray+l->index;
  if(kind==GSC_NATIVE_TURRET_DAMAGE?amount!=h->take:!h->killed||!l->damage)return 0;
 }
 /* Consume before validation callbacks. Failure cannot replay committed damage. */
 l->emitting=1;if(kind==GSC_NATIVE_TURRET_DAMAGE)l->damage=1;else l->death=1;
 if(!native_turret_live(l,&l->victim)||!native_turret_live(l,&l->attacker))goto fail;
 event=kind==GSC_NATIVE_TURRET_DAMAGE?"damage":"death";count=kind==GSC_NATIVE_TURRET_DAMAGE?2:1;
 memset(values,0,sizeof(values));
 if(count==2){values[0].kind=V_NUMBER;values[0].number=(float)amount;}
 values[count-1].kind=V_ENTITY;values[count-1].entity=l->attacker;
 matched=payload_deliver(r,&l->victim,event,values,count,l->line);
 if(matched<0||r->error[0])goto fail;
 l->emitting=0;return native_turret_current(p,token);
fail:l->emitting=0;return 0;
}
static int native_turret_release(void*p,uint64_t token,const GscEntityRef*gun){
 NativeTurretOperation*l=native_turret_find(p,token);
 GscEntityRef copy;
 if(!native_turret_shape(l)||!l->map_program||!l->hit||!l->damage||l->checking||
    l->emitting||l->released.epoch||!gun)return 0;
 copy=*gun;
 if(l->count&&(!entity_ref_equal(&copy,&l->ray[l->index].release)||
    l->ray[l->index].killed!=l->death))return 0;
 if(!copy.slot||!copy.generation||copy.epoch!=l->request.entity.epoch||
    copy.slot==l->request.entity.slot||copy.slot==l->victim.slot||copy.slot==l->attacker.slot)return 0;
 l->emitting=1;
 if(!native_turret_live(l,&copy)||!native_turret_live(l,&l->victim)||
    !native_turret_live(l,&l->attacker)||!entity_ref_equal(gun,&copy))goto fail;
 l->released=copy;
 if(entity_notify_internal(l->r,&l->released,"turretownerchange")<0||l->r->error[0])goto fail;
 l->emitting=0;return native_turret_current(p,token);
fail:l->emitting=0;return 0;
}
static int native_turret_end(void*p,uint64_t token){
 NativeTurretOperation*l=native_turret_find(p,token);int ok;
 if(!native_turret_shape(l)||!l->hit||l->checking||l->emitting)return 0;
 if(l->count){
  const GscTurretRayHit*h=l->ray+l->index;
  if(!l->damage||l->death!=h->killed||!entity_ref_equal(&h->release,&l->released))return 0;
  ++l->index;
  l->damage=l->death=0;memset(&l->released,0,sizeof(l->released));
 }
 l->hit=0;ok=native_turret_current(p,token);return ok;
}
int gsc_runtime_select_native_turret_events(GscRuntime*r){
 if(!r||r->started||r->advancing||r->executing_task||r->error[0]||r->native_turret_events_enabled||
    !r->turrets_enabled||!r->program||(r->program->map_turret_commands&&!r->program->map_turret_events)||!r->event_payloads_enabled||!r->endon_enabled||!r->r237_frame_buckets_enabled)return 0;
 r->native_turret_events_enabled=1;return 1;
}
int gsc_runtime_native_turret_events(GscRuntime*r,int(*current)(void*),void*context,GscNativeTurretEvents*out){
 NativeTurretOperation*l=native_turret_active;GscNativeTurretEvents s;
 if(!r||!r->native_turret_events_enabled)return 0;
 if(!l||l->r!=r||current!=native_turret_current_raw||context!=(void*)(uintptr_t)l->token||
    !native_turret_shape(l)||l->checking||!out||!gsc_runtime_storage_separate(r,out,sizeof(*out)))return -1;
 memset(&s,0,sizeof(s));s.context=context;s.token=l->token;s.current=native_turret_current;
 s.begin=native_turret_begin;s.emit=native_turret_emit;s.end=native_turret_end;
 if(l->map_program){s.release=native_turret_release;s.ray=native_turret_ray;s.brush=native_turret_brush;}
 *out=s;return 1;
}
static int native_turret_shoot_invoke(GscRuntime*r,const Value*receiver,int argc,int line,Value*out){
 NativeTurretOperation l;void*token;int accepted,ok=0,finished;
 if(!receiver||receiver->kind!=V_ENTITY||argc<0||argc>MAX_PARAMS||(argc&&!r->program->map_turret_events)||!r->executing_task||native_turret_active||native_turret_nonce==UINTPTR_MAX||
    r->entity_method_busy||r->entity_field_busy||r->entity_prepare_busy||r->entity_certificate_busy||r->entity_inheritance_busy)
  return rfail(r,line,"native turret operation unavailable");
 memset(&l,0,sizeof(l));l.r=r;l.task=r->executing_task;l.serial=l.task->serial;l.identity=r->array_token;
 l.program=r->program;l.root=r237_owner_stamp(r);l.frame=r->r237_frame_generation;l.now=r->now_ms;l.line=line;
if(r->program->map_turret_commands){
  Task*t=l.task;
  if(!r->program->map_turret_events||!(l.map_program=gsc_program_identity(r->program))||
     t->depth<1||t->depth>MAX_FRAMES||r->task_count<1||r->task_count>task_directory_limit(r))
   return rfail(r,line,"map event invocation unavailable");
  while(l.slot<r->task_count&&task_at(r,l.slot)!=t)++l.slot;
  if(l.slot==r->task_count)return rfail(r,line,"map event task outside directory");
  l.depth=t->depth;l.fn=t->frames[t->depth-1].fn;l.pc=t->frames[t->depth-1].pc;
 }
 l.map=l.task->map_certificate;l.caller=l.task->certificate;l.host=r->turrets;l.request.kind=GSC_TURRET_SHOOT;l.request.entity=receiver->entity;
 l.request.now_ms=r->now_ms;l.original=l.request;l.reply.kind=-1;l.token=++native_turret_nonce;token=(void*)(uintptr_t)l.token;
 r->entity_method_busy=1;finished=entity_method_finish(r,&l.request.entity,line);
 if(finished<0){r->entity_method_busy=0;return finished==-2;}
 l.active=1;native_turret_active=&l;
 if(!native_turret_current(token,l.token)||!native_turret_live(&l,&l.request.entity))goto done;
 accepted=l.host.invoke(l.host.user,&l.request,&l.reply,l.error,sizeof(l.error),native_turret_current_raw,token);
 l.error[sizeof(l.error)-1]=0;
 if(accepted!=1||l.hit||l.index!=l.count||!native_turret_current(token,l.token)||!native_turret_live(&l,&l.original.entity))goto done;
 if(l.reply.kind!=GSC_TURRET_RESULT_VOID||l.reply.boolean||l.reply.entity.epoch||l.reply.entity.slot||l.reply.entity.generation)
  {rfail(r,line,"invalid native turret typed reply");goto done;}
 ok=1;
done:
 l.active=0;if(native_turret_active==&l)native_turret_active=NULL;r->entity_method_busy=0;
 if(!ok&&!r->error[0])rfail(r,line,"native turret operation refused: %s",l.error[0]?l.error:"retired or incomplete scope");
 if(ok&&l.task->status!=TASK_DEAD&&out)memset(out,0,sizeof(*out));return ok;
}
