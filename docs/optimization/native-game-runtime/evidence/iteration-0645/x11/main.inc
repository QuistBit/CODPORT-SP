#define X11U(x) ((unsigned long long)(x))
void X11Main(const GscRuntime *r,const GscEntityRef *e,uint64_t serial,uint64_t frame,
             const char *edge,int rc,int frontier){
 const R243ControllerMainOwner *o=NULL;
 const Task *t=NULL;
 int i,n=0,member=0,identity=0,event=-1,scope=-1,name=-1,target=-1,ends=-1;
 if(!r||!e||frame<470||frame>475)return;
 for(i=0;i<32;i++){
  const R243ControllerMainOwner *p=r->r243_controller_main+i;
  if(p->used&&state_ref_equal(&p->entity,e)){o=p;++n;}
 }
 if(n==1&&o->runtime==r->array_token&&o->actor_serial==serial&&
    frame==r->r237_frame_generation&&o->task&&o->task_serial){
  member=task_member(r,o->task);
  if(member&&o->task->serial==o->task_serial){
   identity=1;t=o->task;
   event=t->status==TASK_EVENT;
   if(event){
    scope=t->event_scope==EVENT_ENTITY;
    name=!strncmp(t->event,"killanimscript",sizeof(t->event));
    target=scope&&state_ref_equal(&t->event_owner,e);
   }
   if(t->endon_count>=0&&t->endon_count<=GSC_ENDON_CAPACITY){
    ends=0;
    for(i=0;i<t->endon_count;i++){
     const EndonSubscription *s=t->endon+i;
     if(s->scope==EVENT_ENTITY&&state_ref_equal(&s->owner,e)&&
        !strncmp(s->event,"killanimscript",sizeof(s->event)))++ends;
    }
   }
  }
 }
 if(n!=1)o=NULL;
 G_Printf("[X11] edge=%s rc=%d frontier=%d t=%d clock=%llu vmClock=%llu epoch=%llu slot=%u birth=%u serial=%llu vm=%llu n=%d ownVM=%llu actor=%llu map=%llu selection=%llu receipt=%llu task=%llu last=%llu stop=%d ordinary=%d member=%d identity=%d self=%d cert=%d mapMatch=%d state=%d retired=%d depth=%d pins=%d refs=%d archive=%d event=%d entity=%d name=%d target=%d wait=%d match=%d filters=%d endons=%d killEndons=%d queued=%d wake=%d\n",
  edge,rc,frontier,r->now_ms,X11U(frame),X11U(r->r237_frame_generation),X11U(e->epoch),
  (unsigned)e->slot,(unsigned)e->generation,X11U(serial),X11U(r->array_token),n,
  X11U(o?o->runtime:0),X11U(o?o->actor_serial:0),X11U(o?o->map.receipt:0),
  X11U(o?o->selection:0),X11U(o?o->receipt:0),X11U(o?o->task_serial:0),X11U(o?o->last_frame:0),
  o?o->initial_stop:-1,o?o->ordinary_source:-1,member,identity,
  t?(t->initial_self.kind==V_ENTITY&&state_ref_equal(&t->initial_self.entity,e)):-1,
  t?(state_ref_equal(&t->certificate.owner,e)&&t->certificate.serial==serial):-1,
  t?(t->map_certificate.receipt==o->map.receipt):-1,t?t->status:-1,
  t?t->context_retired:-1,t?t->depth:-1,t?(int)t->host_entry_pins:-1,
  t?(int)t->retained_owner_refs:-1,t?(int)t->retained_archive_refs:-1,
  event,scope,name,target,t?(event&&name&&target):-1,
  event==1?t->event_match_active:-1,event==1?t->event_filter_count:-1,
  t?t->endon_count:-1,ends,t?t->r237_enqueued:-1,t?t->wake_ms:-1);
}
#undef X11U
