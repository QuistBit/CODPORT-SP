typedef struct {
 int ready,tick;
 unsigned clip;
 cod1ActorLease_t lease;
 uint64_t identity,revision,generation;
} X92Import;
static X92Import x92Wait[COD1_ACTOR_CAPACITY];
static void X92Imported(const C1GARecord*r,const C1ActorXAnim*a){
 X92Import*t=x92Wait+r->lease.actorIndex;
 const c1XAnimRow_t*row;
 int same,ok;
 if(!t->ready)return;
 same=!memcmp(&t->lease,&r->lease,sizeof(t->lease)) && a->identity==t->identity &&
    r->notify->ownerIdentity==t->identity && r->revision==t->revision && r->tick==t->tick &&
    !memcmp(&a->lease,&t->lease,sizeof(t->lease)) && a->importedRevision==t->revision;
 row=same?C1XAnimGet(&a->tree,t->clip):NULL;
 ok=row&&row->registrationGeneration==t->generation&&r->notify->generation[t->clip]==t->generation&&
    !memcmp(&row->server,r->nodes+t->clip,sizeof(row->server))&&
    !memcmp(&row->flag,r->notify->flags+t->clip,sizeof(row->flag));
 t->ready=0;
 G_Printf("[X92I] owner=%u/%u epoch=%llu serial=%llu id=%llu tick=%d rev=%llu clip=%u match=%d target=%d\n",
   t->lease.entity.slot,t->lease.entity.generation,(unsigned long long)t->lease.entity.epoch,
   (unsigned long long)t->lease.serial,(unsigned long long)t->identity,t->tick,
   (unsigned long long)t->revision,t->clip,same,ok);
}
