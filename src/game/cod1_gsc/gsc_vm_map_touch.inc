/* 11E10 notifies the brush and then the actor while UPDATE still owns
 * MAIN. Both calls share the real bucket. They queue waiters, never run
 * the scheduler recursively. The last fence is inside payload delivery,
 * after all waiter certificates and before any queue or local write. */
typedef struct {
 GscRuntime*r;
 const GscActorControllerRequest*q;
 int(*current)(void*);
 void*ctx;
 uint64_t selection;
 const GscEntityRef*input;
 int(*world)(void*);
 void*contact;
 GscEntityRef actor,brush;
} R243Touch;
static int r243_map_touch_scope(const R243Touch*p){
 GscRuntime*r=p->r;
 const R243MainCapture*c;
 if(!r->events_enabled||!r->event_payloads_enabled||!r->entities_enabled||
    r->entity_prepare_busy||r->entity_certificate_busy||r->hud_elements_busy||
    r->entity_method_busy||r->entity_field_busy||r->entity_sequence_busy||
    !R243MapUpdateOwner(r,p->q,p->current,p->ctx,p->selection))return 0;
 c=r->r243_controller_capture;
 return c->contact==1&&state_ref_equal(&p->actor,&p->q->entity)&&
    state_ref_equal(&p->brush,p->input);
}
static int r243_map_touch_current(void*ctx){
 const R243Touch*p=ctx;
 return r243_map_touch_scope(p)&&p->world(p->contact)==1&&r243_map_touch_scope(p);
}
int R243MapTouch(GscRuntime*r,const GscActorControllerRequest*q,
 int(*current)(void*),void*ctx,uint64_t selection,const GscEntityRef*brush,
 int(*world)(void*),void*contact){
 R243MainCapture*c;
 R243Touch p={r,q,current,ctx,selection,brush,world,contact};
 int side;
 if(!world||!contact||!brush||!q||q->ended_selection||!R243MapUpdateOwner(r,q,current,ctx,selection)||
    !gsc_runtime_r243_controller_storage_separate(r,brush,sizeof(*brush))||
    !brush->generation||brush->epoch!=q->entity.epoch||brush->slot==q->entity.slot)return 0;
 c=r->r243_controller_capture;
 if((c->contact!=0&&c->contact!=2)||brush->slot/32>=sizeof(c->contactSlots)/sizeof(c->contactSlots[0])||
    (c->contactSlots[brush->slot/32]&(1u<<(brush->slot%32))))return 0;
 c->contactSlots[brush->slot/32]|=1u<<(brush->slot%32);
 p.actor=q->entity;p.brush=*brush;c->contact=1;
 for(side=0;side<2;side++){
  const GscEntityRef*owner=side?&p.actor:&p.brush;
  Value value={0};
  int matched;
  value.kind=V_ENTITY;value.entity=side?p.brush:p.actor;
  if(!r243_map_touch_current(&p)||event_owner_live(r,owner)!=1||
     !r243_map_touch_current(&p))return 0;
  matched=payload_deliver_guarded(r,owner,"touch",&value,1,0,NULL,0,r243_map_touch_current,&p);
  if(matched<0||r->error[0])return 0;
  endon_collect_retired(r);
  if(!r243_map_touch_current(&p))return 0;
 }
 c->contact=2;
 return 1;
}
