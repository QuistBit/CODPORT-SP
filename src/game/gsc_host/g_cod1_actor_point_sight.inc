/* 6A420 -> 34. Only the matching observation owns the previous code.
 * The counter changes before entering ENGINE and stops the scan even on
 * wrap. The row, cache and goal are held until the final owner check. */
static int ActorSightQuery(C1ActorSight *o,const C1ActorEyeCache *eye,
 const float end[3],uint32_t *hit,int held){
 cod1SpatialTraceQuery_t q={0},sent;
 cod1ActorRecord_t *a;
 int status,previous,result=INT_MIN;
 unsigned j;
 if(!o||o!=cod1Sight||o->queryIssued||!eye||!hit||!end)return 0;
 /* The sole caller may already have checked this local pair before
  * ActorSightRequired. Never reuse that check across the ENGINE call. */
 if((!held||!ActorSightSynchronous(o))&&!ActorSightCurrent(o))return 0;
 a=cod1Actors+o->observer.actorIndex;
 j=o->target.sentientIndex;
 if(!ActorVisibilityBinding(a,&o->target)||!eye->valid||!eye->direction||
    eye->tick!=o->now||memcmp(&eye->lease,&o->observer,sizeof(eye->lease)))return 0;
 q.version=COD1_SPATIAL_VERSION;
 q.bytes=sizeof(q);
 memcpy(q.start,eye->origin,sizeof(q.start));
 memcpy(q.end,end,sizeof(q.end));
 q.passEntity[0]=(int)o->observer.entity.slot;
 q.passEntity[1]=(int)o->target.entity.slot;
 q.contentsMask=UINT32_C(0x0280d003);
 memcpy(&previous,&a->observations.row[j].word[4],sizeof(previous));
 sent=q;
 o->queryIssued=1;
 o->actor.nativeVisibilityQueriesF0=++a->nativeVisibilityQueriesF0;
 if(o->update&&o->update->path){
  /* Closed ordinary movement checks the live Actor against its path
   * snapshot at every callback, including the trace below. */
  o->update->path->actor.nativeVisibilityQueriesF0=a->nativeVisibilityQueriesF0;
 }else if(o->update){
  C1ControllerOperation *owner=o->update->owner;
  owner->before->nativeVisibilityQueriesF0=a->nativeVisibilityQueriesF0;
  owner->stage->nativeVisibilityQueriesF0=a->nativeVisibilityQueriesF0;
 }
 status=trap_Cod1SpatialPointSight(&sent,previous,&result);
 if(status!=COD1_SPATIAL_OK||result< -1||memcmp(&sent,&q,sizeof(q))||
    !ActorSightCurrent(o)||!o->queryIssued)return 0;
 memcpy(hit,&result,sizeof(*hit));
 return 1;
}
