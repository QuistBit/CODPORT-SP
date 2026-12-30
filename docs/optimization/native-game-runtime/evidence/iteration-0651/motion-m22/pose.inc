/* Same projection as map sight, but no tag-cache installation or model loading.
 * Consume only a matching, already published assembly. */
static int M22Eye(C1ActorEyeCache*out){
 const M22Scope*p=m22;
 const cod1ActorLease_t*l=&p->row.lease;
 const cod1ActorRecord_t*a=p->actors+l->actorIndex;
 const gentity_t*e=p->entities+l->sentientIndex;
 const C1FActorTagResource*r;
 const c1XAnimTree_t*tree;
 unsigned char active[C1GA_COUNT]={0};
 c1ast14Node_t nodes[C1AST14_NODES];
 c1ast14Bank_t bank={0};
 c1ab14Accumulator_t accum[128];
 c1aw14Pose_t pose;
 unsigned i,count=0;
 int bone;
 float controller[6],matrix[16];
 if(!M22Fence())return 0;
 if(p->eye.valid&&p->eye.tick==p->mirror.now&&!memcmp(&p->eye.lease,l,sizeof(*l))){
  if(!p->eye.direction)return M22Fail("cache-no-heading");
  *out=p->eye;m22->eyeSource=1;return 1;
 }
 for(r=cod1FaceTagResources;r;r=r->next)
  if(r->epoch==l->entity.epoch&&r->full&&r->full->assembly&&
     !memcmp(&r->composition,&a->modelComposition,sizeof(r->composition)))break;
 if(!r)return M22Fail("no-published-composition");
 bone=C1AT14_Find(r->full->assembly,"BIP01 HEAD");
 if(bone<0)return M22Fail("no-head");
 tree=ActorMapTreeForLease(l);
 bank.bones=r->full->assembly->topology.boneCount;
 if(!tree||tree->count!=C1GA_COUNT||!bank.bones||bank.bones>=128||
    bank.bones!=a->dobj.summary.boneCount)return M22Fail("topology");
 for(i=0;i<C1GA_COUNT;i++){
  const c1agt14Definition_t*d=cod1GenericDefinitions+i;
  const c1atl14Node_t*n=p->mirror.graph.nodes+i;
  const c1XAnimRow_t*row;
  c1ast14Node_t*node;
  if((i?d->parent>=i:d->parent||!d->children)||
     !C1ASP14_Unit(n->currentWeight)||!C1ASP14_Unit(n->phase))return M22Fail("node");
  if((i&&!active[d->parent])||!C1ASP14_Positive(n->currentWeight))continue;
  if(count>=C1AST14_NODES||count>=255||!(row=C1XAnimGet(tree,i))||
     memcmp(n,&row->server,sizeof(*n)))return M22Fail("projection");
  node=nodes+count;active[i]=(unsigned char)++count;
  node->parent=i?(int)active[d->parent]-1:-1;node->ordinal=i;node->leaf=-1;
  node->currentWeight=n->currentWeight;node->phase=d->children?0:n->phase;
  if(!d->children){
   C1MapClipRead clip;
   const c1ab14Clip_t*body;
   if(bank.count>=C1AST14_LEAVES||!ActorMapClipRead(i,l->entity.epoch,&clip))
    return M22Fail("clip");
   body=(const c1ab14Clip_t*)clip.body;
   if(!C1AD14_Map(r->full,body,bank.map[bank.count]))return M22Fail("bone-map");
   node->leaf=(int)bank.count;bank.clip[bank.count++]=body;
  }
 }
 if(!count||!active[0]||C1ASP14_Bits(nodes[0].currentWeight)!=0x3f800000u||
    !bank.count||!C1AST14_Sample(&bank,nodes,count,accum,128))return M22Fail("sample");
 if(!ActorPronePosePacket(a,p->mirror.now,controller)||
    !C1APP14_Apply(r->full,controller,accum,bank.bones))return M22Fail("prone");
 if(!C1AD14_Build(r->full,accum,bank.bones,&pose)||
    !C1AW584_TagMatrix(&pose,e->r.currentOrigin,e->r.currentAngles,(unsigned)bone,matrix)||
    !ActorEyeMatrixOrigin(matrix,out->origin)||!ActorEyeHeading(matrix,out->forward))
  return M22Fail("head-transform");
 out->valid=out->direction=1;out->lease=*l;out->tick=p->mirror.now;m22->eyeSource=2;
 return M22Fence();
}
