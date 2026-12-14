/* Test adapter. Store the envelope while the body membership is exact.
 * Neither a snapshot stamp nor a recycled entity can manufacture a tree. */
static entityState_t captured[2];
static int agrees(unsigned ordinal,unsigned resource,const char*name){
 return ordinal<C1GA_COUNT&&resource<C1ASP14_RESOURCES&&
    c1asp14Definition[ordinal].leaf==(int)resource&&c1asp14Source[resource]==ordinal&&
    name&&!strcmp(name,c1asp14Name[resource]);
}
static void capture_body(const c1spObject_t*o){
 unsigned j=o->key.slot-144;
 const c1XAnimTree_t*t=cod1MapTrees.other+1;
 const C1GARecord*r=cod1MapTrees.body;
 c1asp14Packet_t dense,sparse;
 c1asp14Decoded_t a,b;
 assert(j<=1&&BodyMemberAt(0,&r->lease.entity)&&G_Cod1EntitySameAllocation(&r->lease.entity));
 assert(!G_Cod1ActorLeaseCurrent(&r->lease)&&!cod1GenericActors[j].used);
 assert(r->lease.entity.slot==o->key.slot&&r->lease.entity.generation==o->key.generation);
 assert(r->notify->ownerIdentity==o->key.tree&&t->revision==o->treeRevision&&ActorMapSlotMatches(t));
 assert(C1XAnimPoseCatalog(cod1GenericDefinitions,C1GA_COUNT));
 assert(!cod1NativeAnimEnabled&&ActorSourcePoseCollect(r,&dense,&a));
 assert(C1XAnimCollectPose(t,&sparse,&b));
 assert(!memcmp(&sparse,&dense,sizeof(sparse))&&a.count==6&&a.leaves==1&&b.count==a.count&&b.leaves==1);
 unsigned id=a.resource[0];
 assert(id==b.resource[0]&&agrees(273,id,cod1GenericNames[273].name));
 assert(!agrees(273,id,cod1GenericNames[284].name)&&!agrees(273,(id+1)%C1ASP14_RESOURCES,cod1GenericNames[273].name));
 unsigned named=0;
 for(unsigned k=0;k<C1ASP14_RESOURCES;k++){
    unsigned n=c1asp14Source[k];
    assert(n<C1GA_COUNT);
    named+=agrees(n,k,cod1GenericNames[n].name);
 }
 assert(named==C1ASP14_RESOURCES);
 c1agt14Definition_t*wrong=malloc(sizeof(*wrong)*C1GA_COUNT);
 assert(wrong);memcpy(wrong,cod1GenericDefinitions,sizeof(*wrong)*C1GA_COUNT);
 wrong[273].parent=0;
 assert(!C1XAnimPoseCatalog(wrong,C1GA_COUNT));
 free(wrong);
 entityState_t*s=captured+j;
 memset(s,0,sizeof(*s));s->number=o->key.slot;s->eType=ET_GENERAL;
 s->pos.trType=s->apos.trType=TR_STATIONARY;
 s->cod1TurretActorGeneration=o->key.generation;s->cod1TurretEpochLo=(int)o->key.epoch;
 s->cod1TurretEpochHi=(int)(o->key.epoch>>32);s->cod1TurretActorVersion=o->version;
 s->cod1TurretActorConfig=o->config;s->cod1TurretActorTick=o->actorTick;
 s->cod1TurretActorFlags=o->flags;s->cod1TurretActorGun=-1;
 assert(C1SourcePoseWireWrite(s,&sparse)&&C1SourcePoseWireValid(s,level.time));
 assert(C1SourcePoseWireRead(s,&dense)&&!memcmp(&dense,&sparse,sizeof(dense)));
 printf("catalog %u %u %u %u %u %u\n",o->key.slot,t->live,named,a.count,a.leaves,id);
}
void SupplyWire(entityState_t*out,unsigned slot){
 assert(slot>=144&&slot<=145);
 *out=captured[slot-144];
 assert(out->number==(int)slot&&C1SourcePoseWireValid(out,17050));
}
