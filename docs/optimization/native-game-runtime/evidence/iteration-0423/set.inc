/* The frame has already applied 99 and optional Look adjustments. A
 * journal imported from the published tree would lose those private edits.
 * Use the ordinary dense SET kernel against this same frame. */
static int ActorRecordSet109(C1GARecord*r,unsigned n,const char*name,size_t length){
 const C1LocoLeaf*leaf;const c1anm14Metadata_t*m;unsigned token=0;int restart=0;
 if(!r||!r->notify||!r->names||!n||n>=C1GA_COUNT||cod1GenericDefinitions[n].children||
    !ActorLocomotionReady(cod1EntityEpoch)||!ActorScriptedReady(cod1EntityEpoch)||
    !ActorScriptedClockSelected(r->lease.actorIndex)||ActorGenericNamedPending(r))return 0;
 leaf=cod1LocoResources.leaf+n;m=cod1LocoResources.metadata[n];
 if(!m||m!=leaf->metadata||!leaf->borrowed||!leaf->root||!leaf->body||
    leaf->root!=ActorScriptedRoot(n)||leaf->body!=ActorScriptedBody(n)||
    !C1AGM14_Valid(m)||m->frequency!=cod1LocoResources.frequency[n]||
    !!m->loop!=!!(leaf->root->flags&1u))return 0;
 if(name){
  if(!length||length>=64||name[length]||r->notify->serial==UINT64_MAX)return 0;
  token=n+1;restart=!m->loop;
 }else if(length)return 0;
 if(!C1AGFL14_Set(cod1GenericDefinitions,r->nodes,r->notify->flags,&cod1GenericTopology,
    cod1LocoResources.metadata,n,token,1,.2f,1,restart,0)||!ActorGenericClearUnnamed(r))return 0;
 if(name){
  if(!ActorGenericNameSet(r,n,name,length))return 0;
  r->notify->generation[n]=++r->notify->serial;
  r->notify->pending[n]=0;r->notify->pendingTick[n]=0;
 }
 return 1;
}
