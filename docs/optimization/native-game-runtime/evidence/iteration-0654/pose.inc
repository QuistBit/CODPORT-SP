/* One first valid owner per epoch. This is data for comparison only.
 * No controller row, clock, render model or permission is constructed. */
typedef struct {
 cod1ActorLease_t lease,target;
 E0655Before before;
 uint64_t life,identity;
 int time,frame,valid;
 float body[3],angles[3],player[3],ps[3],lean,height;
 vmCvar_t vars[5];
} E0656Prior;
static E0656Prior e0656Prior;
static void E0656Probe(const cod1ActorLease_t*l,const gentity_t*e){
 unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1GARecord*r=cod1GenericActors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const c1XAnimTree_t*tree=ActorMapTreeForLease(l);
 C1VisibilityPlan p={0};
 cod1ActorLease_t t={0};
 E0656Prior*b=&e0656Prior;
 c1asp14Packet_t one={0},two={0};
 c1asp14Decoded_t d={0},u={0};
 int row=r->used&&!r->detachedMG&&r->nodes&&!memcmp(l,&r->lease,sizeof(*l));
 int owner=row&&tree&&r->revision&&tree->revision&&
   r->revision==cod1MapTrees.projection[i].record&&tree->revision==cod1MapTrees.projection[i].tree&&
   ActorReserveProjection(r)&&!cod1ActorLookOperation.busy&&!cod1FaceFrameOperation&&!cod1FaceTagBusy&&
   !cod1FaceTagOperation&&!cod1MapTrees.poseBusy&&!cod1MapTrees.closing&&!cod1MapTrees.moving&&
   !cod1MapTrees.deferred[i].used&&!cod1GenericOperation.busy;
 int ok1=owner&&C1ASP14_CollectDecoded(cod1GenericDefinitions,r->nodes,C1GA_COUNT,&one,&d);
 int ok2=owner&&C1XAnimCollectPose(tree,&two,&u);
 int equal=ok1&&ok2&&!memcmp(&one,&two,sizeof(one))&&d.leaves==u.leaves;
 int scan=ActorVisibilityCollect(l,&p),next=scan?ActorVisibilityNext(&p,&t):-99;
 int player=scan&&next>=0&&p.count==1&&t.sentientIndex==(unsigned)next&&
    t.kind==COD1_ACTOR_LEASE_PLAYER&&!t.entity.slot&&ActorLeaseValid(&t)&&
    level.clients&&g_entities->client==level.clients&&level.clients->pers.connected==CON_CONNECTED;
 uint64_t life=player?G_Cod1MapSightLife(&t.entity,t.serial):0;
 G_Printf("[E0656 clock] t=%d slot=%u selected=%d scripted=%d open=%d done=%d poison=%d count=%u note=%u tick=%d game=%d frame=%llu lease=%d identity=%llu,%llu record=%d,%d graph=%llu,%llu tree=%llu,%llu owner=%d\n",
  level.time,l->entity.slot,!!f->selected,!!f->scripted,!!f->open,!!f->done,!!f->poisoned,
  (unsigned)f->count,(unsigned)f->nextNote,f->tick,f->gameFrame,(unsigned long long)f->frame,
  !memcmp(&f->lease,l,sizeof(*l)),(unsigned long long)f->identity,(unsigned long long)cod1ActorXAnim[i].identity,
  row,r->tick,(unsigned long long)r->revision,(unsigned long long)cod1MapTrees.projection[i].record,
  (unsigned long long)(tree?tree->revision:0),(unsigned long long)cod1MapTrees.projection[i].tree,owner);
 G_Printf("[E0656 pose] slot=%u ok=%d,%d equal=%d nodes=%u,%u leaves=%u,%u first=%u,%u weights=%08x,%08x models=%u,%u skipped=%u scan=%d count=%u next=%d player=%d serial=%llu life=%llu f0=%u\n",
  l->entity.slot,ok1,ok2,equal,one.count,two.count,d.leaves,u.leaves,one.source[0],one.source[1],
  C1ASP14_Bits(one.weight[0]),C1ASP14_Bits(one.weight[1]),(unsigned)a->modelComposition.descriptorCount,
  (unsigned)a->dobj.summary.modelCount,(unsigned)a->dobj.summary.skippedCount,scan,(unsigned)p.count,next,player,
  (unsigned long long)t.serial,(unsigned long long)life,(unsigned)a->nativeVisibilityQueriesF0);
 if(!equal||!life||(b->valid&&b->lease.entity.epoch==l->entity.epoch))return;
 memset(b,0,sizeof(*b));b->lease=*l;b->target=t;b->life=life;b->time=level.time;b->frame=level.framenum;
 b->identity=cod1ActorXAnim[i].identity;b->before.packet=one;
 memcpy(&b->before.actor,a,sizeof(*a));b->before.from=cod1Sentients[l->sentientIndex];
 b->before.to=cod1Sentients[t.sentientIndex];b->before.eye=cod1ActorEyes[i];b->before.clock=*f;
 memcpy(b->body,e->r.currentOrigin,12);memcpy(b->angles,e->r.currentAngles,12);
 memcpy(b->player,g_entities->r.currentOrigin,12);memcpy(b->ps,level.clients->ps.origin,12);
 b->lean=level.clients->ps.leanf;b->height=BG_Cod1LeanEyeHeight(&level.clients->ps);
 ActorFirstSightVars(b->vars);b->valid=1;
}
static void E0656Compare(const cod1ActorLease_t*l,const cod1ActorLease_t*t,const c1asp14Packet_t*packet,int ok){
 const E0656Prior*b=&e0656Prior;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex,*old=&b->before.actor;
 const gentity_t*e=g_entities+l->entity.slot;
 vmCvar_t vars[5];
 if(!b->valid||memcmp(l,&b->lease,sizeof(*l))||memcmp(t,&b->target,sizeof(*t))||!level.clients)return;
 ActorFirstSightVars(vars);
 G_Printf("[E0656 pair] slot=%u serial=%llu t=%d,%d game=%d,%d identity=%d life=%d actor=%d from=%d to=%d eye=%d clock=%d packet=%d composition=%d model=%d body=%d angle=%d player=%d ps=%d lean=%d height=%d vars=%d row=%d defaults=%d\n",
  l->entity.slot,(unsigned long long)l->serial,b->time,level.time,b->frame,level.framenum,
  b->identity==cod1ActorXAnim[l->actorIndex].identity,b->life==G_Cod1MapSightLife(&t->entity,t->serial),
  !memcmp(old,a,sizeof(*a)),!memcmp(&b->before.from,cod1Sentients+l->sentientIndex,sizeof(b->before.from)),
  !memcmp(&b->before.to,cod1Sentients+t->sentientIndex,sizeof(b->before.to)),
  !memcmp(&b->before.eye,cod1ActorEyes+l->actorIndex,sizeof(b->before.eye)),
  !memcmp(&b->before.clock,cod1FaceFrames+l->actorIndex,sizeof(b->before.clock)),
  ok&&!memcmp(packet,&b->before.packet,sizeof(*packet)),
  !memcmp(&old->modelComposition,&a->modelComposition,sizeof(a->modelComposition)),
  !memcmp(&old->dobj,&a->dobj,sizeof(a->dobj)),!memcmp(b->body,e->r.currentOrigin,12),
  !memcmp(b->angles,e->r.currentAngles,12),!memcmp(b->player,g_entities->r.currentOrigin,12),
  !memcmp(b->ps,level.clients->ps.origin,12),b->lean==level.clients->ps.leanf,
  b->height==BG_Cod1LeanEyeHeight(&level.clients->ps),!memcmp(vars,b->vars,sizeof(vars)),
  !memcmp(&old->observations,&a->observations,sizeof(a->observations)),!memcmp(&old->defaults,&a->defaults,sizeof(a->defaults)));
}
