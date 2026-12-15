/* GAME 6DBB0. This scope belongs only to the initial V7 placement
 * loop. It has no authorization for general traces, sight or 6FAD0.
 * Snapshot physical contents independently from every filter-only view.
 * The native Actor provider owns its own contents. No Actor mutation or
 * transfer to a different allocation is supported by this scope. */
static int cod1NodeStaging;
static uint64_t cod1PlacementReceipt;
static int Cod1PlacementMasked(const GscEntityRef*id){
 const C1SpawnTraceRow*r;
 if(!id||!cod1PlacementReceipt||cod1PlacementReceipt!=cod1NodeWorldReceipt||
    cod1PathWorldPhase!=C1_NODE_PLACING||!cod1NodeStaging||
    id->slot>=(unsigned)cod1NodeWorldCount||id->epoch!=cod1NodeWorldEpoch)return 0;
 r=cod1NodeWorldRows+id->slot;
 return r->active&&!r->isActor&&(r->flags&0x1000u)&&r->ref.slot==id->slot&&
    r->ref.generation==id->generation&&r->ref.epoch==id->epoch;
}
static int Cod1PlacementShared(const C1SpawnTraceRow*r,const entityShared_t*actual){
 entityShared_t expected;
 if(!cod1PlacementReceipt||!(r->flags&0x1000u))return !memcmp(&r->shared,actual,sizeof(*actual));
 if(!Cod1PlacementMasked(&r->ref))return 0;
 expected=r->shared;expected.contents=0;
 return !memcmp(&expected,actual,sizeof(expected));
}
static int Cod1PlacementRestore(void){
 int i,valid=1;
 if(!cod1PlacementReceipt)return 1;
 /* No calls to the engine during rollback. Retirement of the world never
  * grants the old snapshot access to a fresh map or reused generation. */
 for(i=0;i<cod1NodeWorldCount;i++){
  const C1SpawnTraceRow*r=cod1NodeWorldRows+i;cod1ActorPathView_t actor;
  if(!r->active||r->isActor||r->isReserve||r->isHelper)continue;
  if(!G_Cod1EntitySameAllocation(&r->ref)||G_Cod1ActorPathRead(&r->ref,&actor)){
   valid=0;continue;
  }
  g_entities[i].r.contents=r->shared.contents;
 }
 if(cod1PathWorldPhase==C1_NODE_PLACING)cod1PathWorldPhase=0;
 else valid=0;
 cod1PlacementReceipt=0;return valid;
}
static int Cod1NodeOutputPrivate(const void*out,size_t bytes){
 return Cod1PathEntityOverlap(out,bytes)||
  Cod1PathWorldOverlap(out,bytes,g_entities,sizeof(g_entities))||
  Cod1PathWorldOverlap(out,bytes,cod1NodeWorldRows,sizeof(cod1NodeWorldRows))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldReceipt,sizeof(cod1NodeWorldReceipt))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldSerial,sizeof(cod1NodeWorldSerial))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldEpoch,sizeof(cod1NodeWorldEpoch))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldCount,sizeof(cod1NodeWorldCount))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldTime,sizeof(cod1NodeWorldTime))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeStaging,sizeof(cod1NodeStaging))||
  Cod1PathWorldOverlap(out,bytes,&cod1PlacementReceipt,sizeof(cod1PlacementReceipt))||
  Cod1PathWorldOverlap(out,bytes,&cod1PathWorldPhase,sizeof(cod1PathWorldPhase));
}
