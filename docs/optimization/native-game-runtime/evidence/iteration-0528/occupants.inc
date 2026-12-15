/* The Sentient table fixes team, activation, lease identity and reverse
 * binding. Retain the remaining reservation fields across the callback
 * without building and comparing two public GscAiArraySnapshot objects.
 * A reservation not represented by a live Sentient is a hard failure. */
static int ActorFloatOccupants(R243ActorFloatGameFrame*f,int capture){
 unsigned i;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  Cod1ActorFloatReservation*r=f->reservation+i;
  if(capture){
   cod1ActorLease_t lease;
   r->activation=a->activation;
   if(a->activation<0)continue;
   lease.entity=a->owner;lease.actorIndex=i;lease.sentientIndex=a->sentientIndex;
   lease.serial=a->serial;lease.kind=COD1_ACTOR_LEASE_ACTOR;
   if(!ActorLeaseValid(&lease))return 0;
   r->alive=a->alive;r->initialized=a->initialized;
   r->dataInitialized=a->dataInitialized;r->nativeDataInitialized=a->nativeDataInitialized;
  }else{
   if(a->activation<0){if(r->activation>=0)return 0;continue;}
   if(a->activation!=r->activation||a->alive!=r->alive||a->initialized!=r->initialized||
      a->dataInitialized!=r->dataInitialized||a->nativeDataInitialized!=r->nativeDataInitialized)return 0;
  }
 }
 return 1;
}
static int ActorFloatReadCurrent(void*ctx){
 const R243ActorFloatGameFrame*f=ctx;
 return f&&r243ActorFloatGameActive==f&&f->nonce==r243ActorFloatGameNonce&&
        Cod1ActorFloatReadClose(f->source,f->current,f->context);
}
