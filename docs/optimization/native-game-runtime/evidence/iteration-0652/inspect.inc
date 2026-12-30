/* Collect the actual support of the same state, using the packet
 * collector and the sparse owner independently. No animation writes. */
static void inspectTree(void){
 const C1GARecord*r=cod1GenericActors;
 const c1XAnimTree_t*t=&cod1ActorXAnim[0].tree;
 const C1FActorTagResource*m=cod1FaceTagResources;
 c1asp14Packet_t p={0};
 c1asp14Decoded_t decoded={0};
 unsigned char active[C1GA_COUNT]={0};
 unsigned visits=0,leaves=0;
 int ok=ActorSourcePoseCollect(r,&p,&decoded);
 for(unsigned i=0;i<C1GA_COUNT;i++){
  const c1atl14Node_t*n=r->nodes+i;
  const c1agt14Definition_t*d=cod1GenericDefinitions+i;
  const c1XAnimRow_t*row=C1XAnimGet(t,i);
  assert(!i||d->parent<i);
  if(!row&&!n->currentWeight)continue;
  if((!i||active[d->parent])&&C1ASP14_Positive(n->currentWeight)){
   active[i]=1;visits++;leaves+=!d->children;
   assert(row&&!memcmp(n,&row->server,sizeof(*n)));
  }
  printf("branch ordinal=%u parent=%d children=%d live=%d weight=%08x goal=%08x phase=%08x reachable=%u\n",
     i,d->parent,d->children,!!row,bword(n->currentWeight),bword(n->goalWeight),bword(n->phase),active[i]);
 }
 printf("support sparse=%u leaves=%u packet=%d nodes=%u clips=%u model=%d bones=%u head=%d\n",visits,leaves,ok,
        decoded.count,decoded.leaves,m&&m->full,m&&m->full?m->full->assembly->topology.boneCount:0,
        m&&m->full?C1AT14_Find(m->full->assembly,"BIP01 HEAD"):-1);
}
