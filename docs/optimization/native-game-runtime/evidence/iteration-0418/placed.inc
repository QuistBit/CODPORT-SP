/* After all entries return, only the matching row and completion header are
 * needed. No callback, borrowed address or authorization escapes this read. */
int G_Cod1ActorBootstrapPlacedMatch(const cod1ActorLease_t *l){
 const cod1ActorBootstrapSnapshot_t *b=&cod1ActorPrefix;
 uint32_t i;int seen=0;
 if(!l||Cod1ActorPrefixPrivate(l,sizeof(*l))||!Cod1ActorPrefixOwner()||
    b->epoch!=l->entity.epoch||!b->receipt||!b->enabled||!b->declarationsReady||
    !b->sealed||!b->selected||!b->runAttempted||!b->runComplete||b->closed||
    b->invalid||b->placedRows>COD1_ACTOR_CAPACITY)return 0;
 for(i=0;i<b->placedRows;i++){
  const cod1ActorBootstrapRow_t *r=&b->rows[i];
  if(!Cod1AiRefEqual(&r->entity,&l->entity))continue;
  if(seen||memcmp(&r->lease,l,sizeof(*l))||r->retired||!r->startupConsumed||
     r->stage!=COD1_ACTOR_ENTRY_ENTERED||r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED)return 0;
  seen=1;
 }
 return seen;
}
