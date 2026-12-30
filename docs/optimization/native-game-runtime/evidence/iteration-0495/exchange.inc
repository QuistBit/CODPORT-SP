 if(BodyAllocationHeld(&q->lease.entity)||!BodyMapSelect(q->capacity,&q->player,&choice)||
    choice.index!=q->slot||choice.previous.epoch||cod1MapTrees.deferred[i].used||
    !ActorMapSlotMatches(empty)||empty->slots==t->slots||empty->serial>=UINT64_MAX-t->high||
    empty->revision>=UINT64_MAX-1||empty->serverPoseRevision>=UINT64_MAX-1)return 0;
 if(!choice.retained)return !q->oldIdentity&&!q->oldTree&&!q->oldRecord&&
    !q->displaced.epoch&&!q->displaced.slot&&!q->displaced.generation&&
    !cod1MapTrees.body[q->slot].used&&!cod1MapTrees.body[q->slot].nodes&&
    !empty->live&&!empty->high&&!empty->freeHead&&!empty->capacity&&!empty->rows;
 /* Only a detached row with its exact former allocation, already cleared
  * and not yet recycled. No forwarding of a stale Actor lease. */
 {
  const C1GARecord*old=cod1MapTrees.body+q->slot;
  const GscEntityRef*ref=&q->displaced;
  return q->oldIdentity&&q->identity!=q->oldIdentity&&q->oldTree==empty->revision&&
   q->oldRecord&&old->revision==q->oldRecord&&old->used&&old->nodes&&old->names&&old->notify&&
   old->nodes!=r->nodes&&old->notify!=r->notify&&old->names!=r->names&&
   old->runtime==r->runtime&&old->catalog==r->catalog&&!old->detachedMG&&
   !old->notify->nameCount&&!old->notify->serial&&old->notify->ownerIdentity==q->oldIdentity&&
   ActorRefEqual(ref,&old->lease.entity)&&ref->epoch==cod1EntityEpoch&&ref->generation&&
   ref->slot>=MAX_CLIENTS&&ref->slot<ENTITYNUM_MAX_NORMAL&&ref->slot<(unsigned)level.num_entities&&
   ref->generation==cod1EntityGeneration[ref->slot]&&!g_entities[ref->slot].inuse&&
   !BodyAllocationHeld(ref)&&!cod1ActorByEntity[ref->slot]&&!cod1SentientByEntity[ref->slot]&&
   empty->rows&&empty->rows!=t->rows&&empty->live&&empty->high==empty->live&&!empty->freeHead&&
   t->serial<UINT64_MAX-empty->high;
 }
}
