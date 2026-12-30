/* The actor's cell 1B4 selects 4E7D0. State 9 dispatches 5C760,
 * which has no effect against a non-client damage brush. The latter
 * has no touch handler of its own. Both entities still get the event. */
extern int MapSessionControllerTouch(const GscActorControllerRequest*,int(*)(void*),void*,
 uint64_t,const GscEntityRef*,int(*)(void*),void*);
static int ActorMapTouchSend(void*ctx,const GscEntityRef*brush,int(*world)(void*),void*contact){
 C1ControllerOperation*o=ctx;
 const cod1ActorRecord_t*a;
 if(o!=&cod1ControllerOperation||!o->busy||o->checking||!o->map.bank.program||
    o->kind!=C1CTRL_UPDATE||!o->recordPointerBefore||o->recordBefore.updated!=o->now||
    !brush||!world||!contact||!ActorControllerScope(o))return 0;
 a=o->stage;
 if(!a||a->nativeData.entity.cell01b4!=1||a->turretMount.currentTop!=1||
    a->turretMount.currentStack[0]!=4||a->turretMount.currentStack[1]!=9||
    o->entity->client||a->towerTouch.frame||!a->scriptedController.selectionSerial)return 0;
 return MapSessionControllerTouch(o->input,o->current,o->context,a->scriptedController.selectionSerial,
     brush,world,contact)&&ActorControllerScope(o);
}
