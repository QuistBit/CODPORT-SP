/* A placed actor's INIT returns through the placed row service, a
 * factory INIT through its issued source. Bind an operation to exactly one
 * such return. Only compare local state here. The selected current callback
 * validates the service and its VM task on both sides of the provider. */
static int ActorControllerMapSource(const C1ControllerOperation*o){
 const C1ControllerMap*m=&o->map;
 if(o->kind!=C1CTRL_INIT||!m->bank.id||m->bank.epoch!=o->epoch||
    m->frame!=level.framenum||o->inputBytes!=sizeof(o->q.init))return 0;
 if(m->placed){
  const C1PlacedControllerScope*f=&cod1PlacedControllerScope;
  const GscActorInitReturnRequest*q=&o->q.init;
  const GscPlacedInitReturnRequest*p=&f->seal;
  return !m->session&&o->current==ActorPlacedControllerCurrent&&o->context==f&&
   f->active&&f->popActive&&!f->completed&&!f->cancelled&&cod1PlacedInitBusy&&!cod1PlacedInitCancelled&&
   f->vmCurrent&&f->api.placed_init_return_current&&f->api.context==m->service&&m->service&&
   f->borrowed==m->placed&&!memcmp(f->borrowed,p,sizeof(*p))&&
   p->program_identity==m->bank.program&&p->session_id==m->bank.id&&
   p->host_now_ms==o->now&&f->now==o->now&&p->init.now_ms==0&&q->now_ms==o->now&&
   f->controllerBorrowed==o->input&&!memcmp(&f->controllerSeal,q,sizeof(*q))&&
   q->task_serial&&q->task_serial==p->init.task_serial&&q->runtime_identity==p->init.runtime_identity&&
   q->catalog_identity==p->init.catalog_identity&&ActorRefEqual(&q->entity,&p->init.entity)&&
   ActorRefEqual(&q->entity,&o->lease.entity)&&ActorRefEqual(&m->source,&o->lease.entity)&&
   !memcmp(&f->lease,&o->lease,sizeof(o->lease));
 }
 const C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 return !m->service&&o->current==ActorSpawnControllerCurrent&&o->context==f&&
  f->active&&!f->cancelled&&m->session&&f->session==m->session&&
  m->bank.id==f->id&&m->bank.program==f->program&&
  ActorRefEqual(&m->source,&f->source)&&!memcmp(&f->lease,&o->lease,sizeof(o->lease))&&
  f->borrowed==o->input&&!memcmp(&f->seal,&o->q.init,sizeof(f->seal))&&
  f->run.status==GSC_ENTITY_ENTRY_RETURNED&&ActorRefEqual(&f->run.entity,&o->lease.entity)&&
  f->run.task_serial&&f->run.task_serial==f->seal.task_serial&&o->now==f->now;
}
/* During a generic operation only the exact clock transaction may enter
 * this private map frame. The public catalog remains unavailable. */
