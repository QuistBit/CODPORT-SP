 if(!cod1GenericMapOwner.program)return !cod1MapTrees.ready;
 if(o->kind!=C1CTRL_INIT||!G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1))return 0;
 if(o->current==ActorPlacedControllerCurrent&&o->context==&cod1PlacedControllerScope){
  const C1PlacedControllerScope*p=&cod1PlacedControllerScope;
  if(!p->active||!p->popActive||!p->borrowed||p->controllerBorrowed!=o->input)return 0;
  m->placed=p->borrowed;m->service=p->api.context;m->source=p->lease.entity;
 }else{
  if(o->context!=f||o->current!=ActorSpawnControllerCurrent||!f->active||f->borrowed!=o->input)return 0;
  m->session=f->session;m->source=f->source;
 }
 m->bank=cod1GenericMapOwner;m->frame=level.framenum;
