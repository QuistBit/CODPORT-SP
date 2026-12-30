/* Only a live initial Actor command can project these five ordered edits.
 * Keep the calculated numeric state private until the same tree commits. */
static int ActorMapInitialProne(C1ActorMapCommand*map,C1CheckProneCall*m,const C1ProneMutation*v){
 C1MapSetReview a={0};
 c1XAnimCommand_t cmd={0};
 const C1GARecord*r;
 unsigned i;
 int live,ok=0;
 float f[3];
 if(!map||!v->update||!v->weightsChanged||v->q.method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE||
    cod1MapReview||cod1GenericOperation.busy||m->owner.call->mapCommand!=map||
    m->owner.call->source!=map->q||!ActorMapInitialOwner(map,&a,0))return 0;
 r=cod1GenericActors+map->lease.actorIndex;
 if(!r->used)return 0;
 memcpy(f,v->q.scalar_bits,sizeof(f));
 a.items=a.local;a.capacity=4;
 if(!C1XAnimStart(&a.tx,&cod1ActorXAnim[map->lease.actorIndex].tree))goto done;
 for(i=0;i<5;i++){
  cmd.kind=i<2?C1XANIM_SET:C1XANIM_SET_WEIGHT;
  cmd.target=i<2?v->q.animation[i].ordinal:v->state.nodes[i-2];
  cmd.weight=i<2?f[0]:v->weights[i-2];cmd.blend=i<2?f[1]:.05f;cmd.rate=i<2?f[2]:1;
  if(!cmd.target||cmd.target>=C1GA_COUNT||
     !C1XAnimCommandStage(&a.tx,&cmd,cod1LocoResources.metadata))goto done;
 }
 if(!ActorMapReviewRows(&a,r,0)||!ActorMapInitialNodes(&a))goto done;
 /* ActorLook owns the Actor/entity/graph snapshots through this callback. */
 cod1MapReview=&a;
 live=ActorProneFence(m);
 cod1MapReview=NULL;
 if(!live||!ActorMapInitialOwner(map,&a,1)||!ActorMapReviewRows(&a,r,1))goto done;
 ok=ActorMapInitialApply(map,&a);
done:
 C1XAnimDiscard(&a.tx);
 if(a.items!=a.local)free(a.items);
 return ok;
}
