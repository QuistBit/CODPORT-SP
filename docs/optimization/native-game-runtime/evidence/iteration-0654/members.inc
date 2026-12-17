 {
  unsigned i;
  for(i=0;i<36;i++){
   const M38Member*r=x.row+i;
   const cod1ActorLease_t*l=&r->lease;
   if(!l->serial)continue;
   G_Printf("[E0656 roster] slot=%u si=%u role=%u index=%u entity=%u epoch=%llu gen=%u serial=%llu team=%d pos=%08x,%08x,%08x\n",
    q->lease.entity.slot,i,(unsigned)l->kind,l->actorIndex,l->entity.slot,(unsigned long long)l->entity.epoch,
    l->entity.generation,(unsigned long long)l->serial,r->team,
    C1ASP14_Bits(r->origin[0]),C1ASP14_Bits(r->origin[1]),C1ASP14_Bits(r->origin[2]));
  }
 }
