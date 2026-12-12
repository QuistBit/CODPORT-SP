/* This is a zero-argument entity notification, independent of the clip
 * notetrack packet. Enqueue through normal waittill/endon handling. */
int gsc_runtime_actor_ground(GscRuntime *r,const GscActorMethodRequest *request,
    int (*current)(void *),void *context,int commit) {
    ActorMethodVmLease *l=r?r->actor_method_active:NULL;
    if(!l || context!=l || l->request!=request || current!=actor_method_vm_current ||
       l->checking || !actor_method_vm_scope(l) || request->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES ||
       !r->event_payloads_enabled || l->groundSent || (unsigned)commit>1)return 0;
    if(!commit)return 1;
    l->groundSent=1;
    return payload_deliver(r,&l->snapshot.entity,"groundEntChanged",NULL,0,l->line)>=0 &&
        actor_method_vm_scope(l);
}
