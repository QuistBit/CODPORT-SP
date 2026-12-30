/* Local evidence only. Watch a successful node assignment with a live
 * owner. Read after the decision or after all prefix postconditions. */
void E0644ControllerEvidence(const cod1ActorLease_t*l,uint64_t frame,int ready,
                             const GscActorControllerPrefixRun*run){
 static uint64_t epoch;
 static unsigned count;
 const unsigned i=l->actorIndex;
 if(i>=COD1_ACTOR_CAPACITY||!l->serial)return;
 const M07Watch*w=m07Watch+i;
 if(!w->serial||w->epoch!=l->entity.epoch||w->serial!=l->serial||
    w->slot!=l->entity.slot||w->birth!=l->entity.generation)return;
 const cod1ActorRecord_t*a=cod1Actors+i;
 if(a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity))return;
 if(epoch!=l->entity.epoch){count=0;epoch=l->entity.epoch;}
 if(count>=48)return;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1NormalRecord*p=cod1NormalRecords[i];
 const int owned=p&&p->present&&!memcmp(&p->lease,l,sizeof(*l));
 const C1GARecord*r=cod1GenericActors+i;
 const int live=r->used&&r->notify&&!memcmp(&r->lease,l,sizeof(*l));
 G_Printf("[E0644 CTRL] t=%d game=%d clock=%llu slot=%u birth=%u serial=%llu after=%u ready=%d assigned=%d number=%llu node=%u moving=%d path=%u queue=%d commands=%u top=%d current=%d source=%d resumed=%d force=%d selection=%llu record=%d clip=%u end=%u marked=%llu reg=%llu names=%u generation=%llu main=%d task=%llu receipt=%llu changed=%d result=%d present=%d\n",
  level.time,level.framenum,(unsigned long long)frame,(unsigned)l->entity.slot,(unsigned)l->entity.generation,
  (unsigned long long)l->serial,(unsigned)(run!=NULL),ready,(int)a->goal.assigned,(unsigned long long)a->goal.assignment,
  (unsigned)a->goal.node.index,(int)a->motion.active,(unsigned)a->defaults.pathWords[(0x6f4-0x374)/4],
  (int)(a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED),(unsigned)a->critical.command_count,
  (int)a->turretMount.currentTop,(int)(a->turretMount.currentTop==1?a->turretMount.currentStack[1]:a->turretMount.currentStack[0]),
  (int)m->currentSource,(int)m->resumed4,(int)m->force250,(unsigned long long)m->selectionSerial,
  owned,(unsigned)(owned?p->value.clip:0),(unsigned)(owned?p->endOrdinal:0),
  (unsigned long long)(owned?p->endFrame:0),(unsigned long long)(owned?p->endRegistration:0),
  (unsigned)(live?r->notify->nameCount:0),(unsigned long long)(live?r->notify->serial:0),
  run?run->main_status:0,(unsigned long long)(run?run->task_serial:0),
  (unsigned long long)(run?run->main_receipt:0),run?run->source_changed:0,
  run?run->frontier:0,run?run->record_present:0);
 if(++count==48)G_Printf("[E0644 LIMIT] controller\n");
}
