/* Proof-only proposed private helper. No descriptor survives a callback. */
static int ActorXAnimAcceptLookMetadata(const C1GARecord*r,uint64_t previous){
 const C1ActorXAnim*owner;
 if(!cod1NativeAnimEnabled||!r||!r->used||r->lease.actorIndex>=COD1_ACTOR_CAPACITY||r!=cod1GenericActors+r->lease.actorIndex||!r->nodes||!r->notify||!r->names||r->notify->nameCount>C1GA_COUNT||previous==UINT64_MAX||r->revision!=previous+1||!r->notify->ownerIdentity)return 0;
 owner=cod1ActorXAnim+r->lease.actorIndex;
 if(!owner->importChecked||!owner->closureBaseValid||!owner->commandBaseValid||owner->identity!=r->notify->ownerIdentity||memcmp(&owner->lease,&r->lease,sizeof(r->lease))||owner->importedRevision!=previous||!owner->tree.slots||owner->tree.defs!=cod1GenericDefinitions||owner->tree.topology!=&cod1GenericTopology||owner->tree.count!=C1GA_COUNT||cod1GenericTopology.count!=C1GA_COUNT||owner->tree.revision==UINT64_MAX)return 0;
 ActorXAnimAcceptMetadata(r,previous);return 1;
}
