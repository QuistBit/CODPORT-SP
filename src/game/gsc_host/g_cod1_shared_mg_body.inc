/* A selected MG can drive the actor before any general GSC animation has
 * allocated a generic instance. Both clocks belong to the mounted record. */
static void ActorSharedBodyPublish(unsigned index,uint64_t transfer,int transferred) {
    const cod1ActorRecord_t *actor=cod1Actors+index;
    const GscEntityRef *peer=&actor->turretMount.occupiedGun;
    const C1TRecord *gun;
    const C1TARecord *a;
    const C1TActorPublished *published;
    const entityState_t *s;
    c1spObject_t o={0};
    if(!transfer || !actor->dobj.present || actor->dobj.busy || !actor->dobj.summary.topologySerial ||
       cod1GenericActors[index].used || !actor->turretMount.mounted ||
       !ActorRefEqual(peer,&actor->turretMount.requestedGun) || !(gun=TurretFind(peer))) return;
    a=cod1TurretAnimations+(gun-cod1Turrets);published=cod1TurretPublished+(gun-cod1Turrets);
    if(!a->used || a->selected<0 || a->selected>1 || !a->actorClockIdentity || !a->actorClockRevision ||
       a->lease.actorIndex!=index || !ActorLeaseValid(&a->lease) || !ActorRefEqual(&a->actor,&a->lease.entity) ||
       !ActorRefEqual(&a->gun,peer) || !ActorRefEqual(&gun->actor,&a->actor) ||
       !published->used || !ActorRefEqual(&published->owner,&a->actor) || published->sharedGenericRevision ||
       published->sharedMGRevision!=a->actorClockRevision || !cod1TurretAnimationReceipt ||
       cod1TurretBankEpoch!=a->actor.epoch || cod1TurretAnimationEpoch!=a->actor.epoch) return;
    s=&g_entities[a->actor.slot].s;
    if(s->cod1TurretActorVersion!=COD1_TURRET_ACTOR_WIRE_VERSION ||
       (unsigned)s->number!=a->actor.slot || (unsigned)s->cod1TurretActorGeneration!=a->actor.generation ||
       (uint32_t)s->cod1TurretEpochLo!=(uint32_t)a->actor.epoch ||
       (uint32_t)s->cod1TurretEpochHi!=(uint32_t)(a->actor.epoch>>32) || peer->epoch!=a->actor.epoch ||
       (unsigned)s->cod1TurretActorGun!=peer->slot || (unsigned)s->cod1TurretActorGunGeneration!=peer->generation ||
       a->actorTree[0].sampleTick!=s->cod1TurretActorTick || a->actorTree[1].sampleTick!=s->cod1TurretActorTick) return;
    o.abi=C1SP_ABI;o.key.epoch=a->actor.epoch;o.key.generation=a->actor.generation;o.key.slot=a->actor.slot;
    o.key.topology=actor->dobj.summary.topologySerial;o.key.tree=a->actorClockIdentity;
    o.treeRevision=a->actorClockRevision;o.clockTransfer=transfer;
    o.actorTick=s->cod1TurretActorTick;o.version=s->cod1TurretActorVersion;
    o.config=s->cod1TurretActorConfig;o.flags=s->cod1TurretActorFlags;o.frame=s->frame;
    o.effect[0]=s->effect1Time;o.effect[1]=s->effect2Time;o.effect[2]=s->effect3Time;
    memcpy(o.origin,s->pos.trBase,sizeof(o.origin));memcpy(o.angles,s->apos.trBase,sizeof(o.angles));
    o.mg.kind=C1SP_MG_MOUNTED;o.mg.epoch=peer->epoch;o.mg.gunSlot=peer->slot;o.mg.gunGeneration=peer->generation;
    o.mg.identity=a->actorClockIdentity;o.mg.revision=a->actorClockRevision;o.mg.sampleTick=o.actorTick;
    o.mg.bankReceipt=cod1TurretAnimationReceipt;
    ActorSharedMGCommit(NULL,NULL,a,&o,0,transferred);
}
