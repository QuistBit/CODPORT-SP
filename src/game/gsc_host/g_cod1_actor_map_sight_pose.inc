/* This is a local server pose. The source-pose packet has a finite
 * resource vocabulary for its consumer. A map UPDATE can have another
 * ordinary active leaf. Use the actual borrowed map clips, in source
 * order, with exactly the same sampling and controller application.
 * No packet ID is assigned and no model-local mapping is reused by ID. */
static int ActorMapEyeProjection(C1FActorTagCall*c){
 C1MapSetReview check={0};
 int ok;
 check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);
 ok=ActorMapEyeTagOwned(c,NULL)&&C1XAnimStart(&check.tx,&cod1ActorXAnim[c->lease.actorIndex].tree)&&
    ActorMapReviewRows(&check,&c->genericBefore,0);
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 return ok;
}
static int ActorMapSightUpdate(void){return cod1Sight&&cod1Sight->update!=NULL;}
static int ActorMapSightPose(C1FActorTagCall*c,C1FActorTagResource*r,
 c1ab14Accumulator_t*out,unsigned*bones){
 c1ast14Node_t nodes[C1AST14_NODES];
 c1ast14Bank_t bank;
 unsigned char active[C1GA_COUNT];
 const c1XAnimTree_t*tree;
 unsigned i,count=0;
 float controller[6];
 if(!c||!r||!r->full||!r->full->assembly||!out||!bones||
    (c->sourcePose==3?!ActorMapEyeProjection(c):
     !ActorMapSightUpdate()||!ActorSightTagOwned(c,NULL)||!ActorSightProjection(cod1Sight))||
    !ActorFaceTagFence(c)||cod1NativeDObjEnabled||
    !(tree=ActorMapTreeForLease(&c->lease))||tree->count!=C1GA_COUNT)return 0;
 memset(&bank,0,sizeof(bank));memset(active,0,sizeof(active));
 bank.bones=r->full->assembly->topology.boneCount;
 if(!bank.bones||bank.bones>=128||bank.bones!=c->actorBefore.dobj.summary.boneCount)return 0;
 /* The immutable definitions are parent-before-child. Index plus one
  * encodes a reachable positive node, including the root. Unreachable
  * branches do not contribute, even with a nonzero local weight. */
 for(i=0;i<C1GA_COUNT;i++){
  const c1agt14Definition_t*d=cod1GenericDefinitions+i;
  const c1atl14Node_t*n=c->genericBefore.nodes+i;
  const c1XAnimRow_t*row;
  c1ast14Node_t*pose;
  if((i?d->parent>=i:d->parent||!d->children)||
     !C1ASP14_Unit(n->currentWeight)||!C1ASP14_Unit(n->phase))return 0;
  if((i&&!active[d->parent])||!C1ASP14_Positive(n->currentWeight))continue;
  if(count>=C1AST14_NODES||!(row=C1XAnimGet(tree,i))||
     memcmp(n,&row->server,sizeof(*n)))return 0;
  pose=nodes+count;active[i]=(unsigned char)++count;
  pose->ordinal=i;pose->parent=i?(int)active[d->parent]-1:-1;
  pose->currentWeight=n->currentWeight;pose->phase=d->children?0:n->phase;
  pose->leaf=-1;
  if(!d->children){
   const c1ab14Clip_t*clip;
   C1MapClipRead read;
   if(c->sourcePose==3){
    if(!ActorMapEyeTagOwned(c,NULL)||!ActorMapClipRead(i,c->actor.epoch,&read))return 0;
    clip=(const c1ab14Clip_t*)read.body;
   }else clip=ActorSightClip(c,i);
   if(bank.count>=C1AST14_LEAVES||!clip||
      !C1AD14_Map(r->full,clip,bank.map[bank.count]))return 0;
   pose->leaf=(int)bank.count;bank.clip[bank.count++]=clip;
  }
 }
 if(!count||!active[0]||C1ASP14_Bits(nodes[0].currentWeight)!=0x3f800000u||
    !bank.count||!C1AST14_Sample(&bank,nodes,count,out,128)||
    !ActorPronePosePacket(&c->actorBefore,c->now,controller)||
    !C1APP14_Apply(r->full,controller,out,bank.bones)||!ActorFaceTagFence(c))return 0;
 *bones=bank.bones;return 1;
}
