/* A packed zero clip belongs to exactly one just-completed record. Keep
 * the ordinal and the sparse slot generation in its private GAME owner.
 * The next update frees this same record before returning to state four. */
static int ActorMapFinishMark(C1NormalRecord*p,unsigned n){
 const C1ControllerOperation*o=&cod1ControllerOperation;
 const C1GARecord*r;
 const c1XAnimRow_t*row;
 const cod1ActorScriptedController_t*m;
 unsigned i=o->lease.actorIndex;
 if(!p||!o->busy||o->cancelled||!o->map.bank.program||o->kind!=C1CTRL_UPDATE||
    !o->q.step.frame_generation||i>=COD1_ACTOR_CAPACITY||!n||n>=C1GA_COUNT||
    p->value.clip!=n||p->endOrdinal||p->endFrame||p->endSlot||p->endTree||p->endSelection||p->endRegistration||
    !p->value.firstUpdate||cod1GenericDefinitions[n].children||!ActorControllerScope(o))return 0;
 r=cod1GenericActors+i;row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
 m=&cod1Actors[i].scriptedController;
 if(!m->selectionSerial||!row||!row->generation||row->flag.token!=n+1||
    !row->registrationGeneration||r->notify->nameCount!=1||
    r->notify->generation[n]!=row->registrationGeneration||r->notify->serial!=r->notify->generation[n]||
    C1ASR14_Finished(1,row->server.phase,row->server.oldPhase,
       (uint16_t)row->server.cycle,(uint16_t)row->server.oldCycle)!=1)return 0;
 p->endFrame=o->q.step.frame_generation;p->endSlot=row->generation;p->endOrdinal=n;
 p->endTree=o->treeOwnerIdentity;p->endSelection=m->selectionSerial;
 p->endRegistration=row->registrationGeneration;
 return 1;
}
static int ActorMapFinishedRegistration(const C1ControllerOperation*o,const C1GARecord*r,
 const C1NormalRecord*p,int freed){
 const unsigned i=o->lease.actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const uint64_t frame=o->q.step.frame_generation;
 const unsigned n=p->endOrdinal;
 const c1XAnimRow_t*row;
 int same;
 if(!p->endFrame||!p->endTree||!p->endSlot||!p->endSelection||!p->endRegistration||
    !n||n>=C1GA_COUNT||p->value.clip||!p->value.firstUpdate||
    p->clipNative!=cod1GenericSourceOrder.order[n]||cod1GenericDefinitions[n].children||
    p->endTree!=o->treeOwnerIdentity||p->endSelection!=m->selectionSerial||
    p->endRegistration!=r->notify->serial||r->notify->nameCount||
    r->notify->generation[n]||r->notify->flags[n].token||r->notify->flags[n].cursor!=-1||
    r->notify->pending[n]||r->notify->pendingTick[n]||ActorGenericName(r,n)[0]||
    p->revision<3||p->updated<p->created||p->updated<0)return 0;
 same=frame==p->endFrame;
 if(same){
    if(freed||o->kind!=C1CTRL_UPDATE||p->updated!=o->now)return 0;
 }else if(p->endFrame==UINT64_MAX||frame!=p->endFrame+1||p->updated!=level.previousTime)return 0;
 if(freed){
    const C1ControllerExpected*e=o->expected;
    if(!o->busy||o->kind!=C1CTRL_UPDATE||p!=&o->recordBefore||
       a->scriptedAux.record!=FRESH_AUX_EMPTY||cod1NormalRecords[i])return 0;
    if(e){
       if(!o->recordPointerBefore||e->recordPointer||e->committed||e->present||
          memcmp(&e->record,p,sizeof(*p))||a->scriptedAux.revision!=o->before->scriptedAux.revision+1)return 0;
    }else if(o->recordPointerBefore||o->before->scriptedAux.record!=FRESH_AUX_EMPTY)return 0;
 }
 row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
 return row&&row->generation==p->endSlot&&p->mapSlot==p->endSlot&&!row->registrationGeneration&&
     row->server.goalWeight==1&&row->server.rate==1&&
     !memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&
     !memcmp(&row->server,r->nodes+n,sizeof(row->server));
}
