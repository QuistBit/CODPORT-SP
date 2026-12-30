/* Private fragment after gsc_vm_r243_controller_driver.inc.
 * Caller owns a quiet Session and supplies independently captured certificates.
 * Return by value. No certificate calls, writes to VM, scheduling or grants. */
enum X47Kind { X47_BAD, X47_EMPTY, X47_INITIAL, X47_ORDINARY, X47_SCRIPT };
enum X47Delta { X47_UNKNOWN, X47_STILL_EMPTY, X47_SAME, X47_END_HELD,
                X47_GONE, X47_APPEARED, X47_AFTER_DEAD, X47_OTHER };
typedef struct {
 GscEntityRef ref;
 uint64_t session,runtime,map,actor,frame,next,selection,receipt,task,last;
 int kind,source,status,retired,depth,killEndons,killWait,freeRows;
 unsigned refs,pins;
} X47View;

static X47View x47_read(const GscRuntime*r,uint64_t session,
 const GscEntityExecutionCertificate*cert,const GscMapExecutionCertificate*map){
 X47View z={0},bad={0};
 const R243ControllerMainOwner*o=NULL;
 const Task*t;
 if(!r||!session||!cert||!map||!cert->current||!cert->serial||!cert->owner.epoch||
    !cert->owner.generation||!map->current||!map->receipt||!r->array_token||
    !r->started||r->error[0]||!r->r243_controller_enabled||!r->r243_next_main_receipt||
    r->advancing||r->r243_controller_busy||r->r243_controller_capture||r->executing_task||
    r->entity_entry_depth||r->r237_frame_open||r->entity_certificate_busy)return bad;
 z.session=session;z.actor=cert->serial;z.ref=cert->owner;z.map=map->receipt;
 z.frame=r->r237_frame_generation;z.runtime=r->array_token;z.next=r->r243_next_main_receipt;
 for(int i=0;i<32;i++){
  const R243ControllerMainOwner*p=r->r243_controller_main+i;
  if(!p->used){++z.freeRows;continue;}
  if(p->entity.slot!=z.ref.slot)continue;
  if(o||!state_ref_equal(&z.ref,&p->entity))return bad;
  o=p;
 }
 if(!o){z.kind=X47_EMPTY;return z;}
 if(o->runtime!=z.runtime||o->actor_serial!=z.actor||!o->receipt||o->receipt>=z.next||
    o->last_frame>z.frame||o->certificate.serial!=z.actor||
    !state_ref_equal(&z.ref,&o->certificate.owner)||o->certificate.current!=cert->current||
    o->map.receipt!=z.map||o->map.current!=map->current||
    !r243_main_task_owned(r,o->task,o->task_serial))return bad;
 t=o->task;
 for(int i=0;i<32;i++){
  const R243ControllerMainOwner*p=r->r243_controller_main+i;
  if(p!=o&&p->used&&(p->task==t||p->receipt==o->receipt||p->task_serial==o->task_serial))return bad;
 }
 if(t->initial_self.kind!=V_ENTITY||!state_ref_equal(&t->initial_self.entity,&z.ref)||
    memcmp(&t->certificate,&o->certificate,sizeof(t->certificate))||
    memcmp(&t->map_certificate,&o->map,sizeof(t->map_certificate))||
    t->endon_count<0||t->endon_count>GSC_ENDON_CAPACITY||t->depth<0||
    (t->status!=TASK_READY&&t->status!=TASK_SLEEP&&t->status!=TASK_EVENT&&t->status!=TASK_DEAD))return bad;
 if(o->initial_stop==1&&!o->selection&&!o->ordinary_source)z.kind=X47_INITIAL;
 else if(!o->initial_stop&&o->selection&&o->ordinary_source>=0&&o->ordinary_source<=2)
  z.kind=o->ordinary_source?X47_ORDINARY:X47_SCRIPT;
 else return bad;
 z.selection=o->selection;z.source=o->ordinary_source;z.receipt=o->receipt;
 z.last=o->last_frame;z.task=t->serial;z.status=t->status;z.depth=t->depth;
 z.retired=t->context_retired;z.refs=t->retained_owner_refs;z.pins=t->host_entry_pins;
 for(int j=0;j<t->endon_count;j++)if(t->endon[j].scope==EVENT_ENTITY&&
   state_ref_equal(&t->endon[j].owner,&z.ref)&&
   !memcmp(t->endon[j].event,"killanimscript",sizeof("killanimscript")))++z.killEndons;
 z.killWait=t->status==TASK_EVENT&&t->event_scope==EVENT_ENTITY&&
   state_ref_equal(&t->event_owner,&z.ref)&&!memcmp(t->event,"killanimscript",sizeof("killanimscript"));
 return z;
}
/* Compare ordered samples in one witnessed Session. No inference of causality. */
static int x47_delta(const X47View*a,const X47View*b){
 if(!a||!b||!a->kind||!b->kind||!state_ref_equal(&a->ref,&b->ref)||
    a->actor!=b->actor||a->runtime!=b->runtime||a->map!=b->map||a->session!=b->session||
    a->frame>b->frame||a->next>b->next)return X47_UNKNOWN;
 if(b->kind==X47_EMPTY)return a->kind==X47_EMPTY?X47_STILL_EMPTY:X47_GONE;
 if(b->receipt==a->receipt){
  if(b->task!=a->task||b->kind!=a->kind||b->source!=a->source||b->selection!=a->selection||
     b->last<a->last||(a->status==TASK_DEAD&&b->status!=TASK_DEAD))return X47_UNKNOWN;
  return b->status==TASK_DEAD?X47_END_HELD:X47_SAME;
 }
 if(b->receipt<a->next||b->task==a->task)return X47_UNKNOWN;
 if(a->kind==X47_EMPTY)return X47_APPEARED;
 return a->status==TASK_DEAD?X47_AFTER_DEAD:X47_OTHER;
}
