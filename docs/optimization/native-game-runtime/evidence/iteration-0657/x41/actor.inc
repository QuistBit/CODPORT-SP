int C141Actor(const C1MCBinding*k,C141Seal*p){
 C1MCPrepared row={0};
 unsigned i;
 const C1FaceFrame*f;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 if(!k||!p||cod1MapActorCall||!ActorGoalLease(&p->ref,&row.lease))return 0;
 i=row.lease.actorIndex;
 if(i>=COD1_ACTOR_CAPACITY)return 0;
 f=cod1FaceFrames+i;a=cod1Actors+i;m=&a->scriptedController;
 row.identity=f->identity;
 if(!C141Owner(k,&row)||f->open||f->done||f->frame||f->count||f->nextNote||
    f->tick!=p->now||f->gameFrame!=p->gameFrame||m->entered_ms!=p->now||
    m->selectionSerial||m->lastSelectionFrame||m->currentSource||m->invalid||
    cod1NormalRecords[i]||cod1MapTrees.projection[i].queued.selection||
    a->scriptedAux.actorSerial!=row.lease.serial||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    a->scriptedAux.record!=FRESH_AUX_EMPTY||a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED)return 0;
 p->actor=row.lease.serial;p->identity=f->identity;p->controller=m->revision;
 p->aux=a->scriptedAux.revision;p->init=m->initTask;
 p->tree=cod1ActorXAnim[i].tree.revision;p->record=cod1GenericActors[i].revision;
 return 1;
}
