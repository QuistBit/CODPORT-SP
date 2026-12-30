/* Synchronous measurements only. Both pose readers use already published
 * data and never import, touch or stimulate a sparse tree. */
typedef struct {
 cod1ActorRecord_t actor;
 cod1SentientRecord_t from,to;
 C1ActorEyeCache eye;
 C1FaceFrame clock;
 c1asp14Packet_t packet;
} E0655Before;
static int E0655Pose(const C1FirstSightOwner*h,int after,c1asp14Packet_t*out){
 const cod1ActorLease_t*l=&h->prepared.lease;
 unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1GARecord*r=cod1GenericActors+i;
 const c1XAnimTree_t*tree=&cod1ActorXAnim[i].tree;
 const C1FActorTagResource*m;
 c1asp14Packet_t one={0},two={0};
 c1asp14Decoded_t d={0},e={0};
 unsigned count=0,current=0,full=0,match=0,bones=0;
 int head=-1,ok1,ok2;
 if(!G_Cod1MapFirstHeld(h->borrowed,&cod1GenericMapOwner,0)||!ActorLeaseValid(l)||
    cod1FaceTagBusy||cod1FaceTagOperation||!r->used||!r->nodes||
    memcmp(l,&r->lease,sizeof(*l))||cod1ActorXAnim[i].identity!=h->prepared.identity)return 0;
 for(m=cod1FaceTagResources;m&&count<1024;m=m->next){
  count++;
  if(m->epoch!=l->entity.epoch)continue;
  current++;
  if(!m->full||!m->full->assembly)continue;
  full++;
  if(memcmp(&m->composition,&a->modelComposition,sizeof(m->composition)))continue;
  match++;
  head=C1AT14_Find(m->full->assembly,"BIP01 HEAD");
  bones=m->full->assembly->topology.boneCount;
 }
 ok1=C1ASP14_CollectDecoded(cod1GenericDefinitions,r->nodes,C1GA_COUNT,&one,&d);
 ok2=C1XAnimCollectPose(tree,&two,&e);
 G_Printf("[E0655 pose] t=%d slot=%u post=%d native=%d,%d graph=%llu,%llu tree=%llu,%llu live=%u ok=%d,%d equal=%d nodes=%u,%u leaves=%u,%u first=%u,%u weights=%08x,%08x\n",
  level.time,(unsigned)l->entity.slot,after,!!cod1NativeAnimEnabled,!!cod1NativeDObjEnabled,
  (unsigned long long)r->revision,(unsigned long long)cod1MapTrees.projection[i].record,
  (unsigned long long)tree->revision,(unsigned long long)cod1MapTrees.projection[i].tree,
  (unsigned)tree->live,ok1,ok2,ok1&&ok2&&!memcmp(&one,&two,sizeof(one)),
  one.count,two.count,d.leaves,e.leaves,one.source[0],one.source[1],C1ASP14_Bits(one.weight[0]),C1ASP14_Bits(one.weight[1]));
 G_Printf("[E0655 body] t=%d slot=%u post=%d models=%u,%u skipped=%u declared=%u entries=%u current=%u full=%u match=%u bones=%u head=%d cache=%d,%d,%d\n",
  level.time,(unsigned)l->entity.slot,after,(unsigned)a->modelComposition.descriptorCount,
  (unsigned)a->dobj.summary.modelCount,(unsigned)a->dobj.summary.skippedCount,(unsigned)a->dobj.summary.boneCount,
  count,current,full,match,bones,head,!!cod1ActorEyes[i].valid,cod1ActorEyes[i].tick,!!cod1ActorEyes[i].direction);
 *out=one;
 return ok1&&ok2&&!memcmp(&one,&two,sizeof(one))&&d.leaves==e.leaves;
}
static int E0655Sample(const C1FirstSightOwner*h,C1FirstSightResult*y,char*why,size_t cap){
 const cod1ActorLease_t*l=&h->prepared.lease,*t=&h->target;
 unsigned i=l->actorIndex,j=t->sentientIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 E0655Before*b=malloc(sizeof(*b));
 c1asp14Packet_t after={0};
 int pre=0,post=0,alive,ok;
 if(b){
  memcpy(&b->actor,a,sizeof(*a));memcpy(&b->from,cod1Sentients+l->sentientIndex,sizeof(b->from));
  memcpy(&b->to,cod1Sentients+j,sizeof(b->to));memcpy(&b->eye,cod1ActorEyes+i,sizeof(b->eye));
  memcpy(&b->clock,cod1FaceFrames+i,sizeof(b->clock));
  pre=E0655Pose(h,0,&b->packet);
 }
 ok=ActorSightSample(&h->plan,t,why,cap,NULL,h,y);
 alive=ActorFirstSightSame(h);
 if(b&&alive){
  const float*body=g_entities[l->entity.slot].r.currentOrigin;
  const float*player=g_entities[t->entity.slot].r.currentOrigin;
  post=E0655Pose(h,1,&after);
  G_Printf("[E0655 sample] t=%d frame=%d slot=%u epoch=%llu birth=%u serial=%llu actor=%u si=%u target=%u tBirth=%u tSerial=%llu ti=%u life=%llu ok=%d same=%d,%d,%d,%d,%d poses=%d,%d,%d f0=%u,%u\n",
   level.time,level.framenum,(unsigned)l->entity.slot,(unsigned long long)l->entity.epoch,l->entity.generation,
   (unsigned long long)l->serial,i,(unsigned)l->sentientIndex,(unsigned)t->entity.slot,t->entity.generation,
   (unsigned long long)t->serial,j,(unsigned long long)h->completion,ok,!memcmp(&b->actor,a,sizeof(*a)),
   !memcmp(&b->from,cod1Sentients+l->sentientIndex,sizeof(b->from)),!memcmp(&b->to,cod1Sentients+j,sizeof(b->to)),
   !memcmp(&b->eye,cod1ActorEyes+i,sizeof(b->eye)),!memcmp(&b->clock,cod1FaceFrames+i,sizeof(b->clock)),
   pre,post,pre&&post&&!memcmp(&b->packet,&after,sizeof(after)),b->actor.nativeVisibilityQueriesF0,a->nativeVisibilityQueriesF0);
  if(ok){
   G_Printf("[E0655 eye] slot=%u body=%.9g,%.9g,%.9g eye=%.9g,%.9g,%.9g forward=%.9g,%.9g,%.9g player=%.9g,%.9g,%.9g end=%.9g,%.9g,%.9g ps=%d lean=%.9g height=%.9g\n",
    (unsigned)l->entity.slot,body[0],body[1],body[2],y->eye.origin[0],y->eye.origin[1],y->eye.origin[2],
    y->eye.forward[0],y->eye.forward[1],y->eye.forward[2],player[0],player[1],player[2],y->end[0],y->end[1],y->end[2],
    !memcmp(player,level.clients->ps.origin,12),level.clients->ps.leanf,(double)BG_Cod1LeanEyeHeight(&level.clients->ps));
   G_Printf("[E0655 rank] slot=%u fov=%.9g far=%.9g fog=%.9g threshold=%.9g issued=%d queries=%u previous=%u hit=%u stored=%u visible=%u value=%08x stamp=%u chosen=%llu score=%d delayed=%d attackers=%u\n",
    (unsigned)l->entity.slot,a->defaults.allocation.fovcosine,a->defaults.allocation.maxsightdistsqrd,y->fog,
    a->defaults.allocation.visibilitythreshold,y->issued,y->queries,a->observations.row[j].word[4],y->hit,y->row.word[4],
    y->row.word[0]&255u,y->row.word[1],y->row.word[2],(unsigned long long)y->best.target.serial,
    (int)y->best.score,(int)y->best.delayed,(unsigned)b->to.nativeAttackers3c);
  }
 }else G_Printf("[E0655 incomplete] allocated=%d held=%d ok=%d\n",!!b,alive,ok);
 free(b);
 return ok;
}
