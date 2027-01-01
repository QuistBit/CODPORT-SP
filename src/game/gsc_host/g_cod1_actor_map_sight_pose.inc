#include "../../qcommon/cod1_actor_source_channels14.h"
typedef struct {
 C1PhysicalDObjPose *call;
 const cod1ActorLease_t *lease;
 C1MapEyeRead pose;
 const C1ActorPoseRead *prior;
} C1MapCollisionRead;
static int ActorMapCollisionCurrent(void*context){
 const C1MapCollisionRead*read=context;
 return read&&ActorPhysicalPoseRequestCurrent(read->call);
}
/* A ray can meet a falling actor independently of the shooter's
 * opponent. Pin its physical lease and retained death MAIN again at
 * each pose fence. A sight lease alone cannot lend a collision pose. */
static int ActorMapCollisionPoseRead(const cod1ActorLease_t*l,int now,C1MapEyeRead*out,int verify){
 cod1ActorLease_t checked;
 if(!l||l->actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 if(!cod1FaceFrames[l->actorIndex].suppressed)return ActorMapEyeRead(l,now,out,verify);
 return ActorMapCurrentHitLease(&l->entity,&checked)&&!memcmp(l,&checked,sizeof(*l))&&
    ActorMapEyeReadScoped(l,now,out,verify,0,&cod1Actors[l->actorIndex].scriptedController);
}
static int ActorMapLocalPoseOwned(const C1FActorTagCall*c){
 C1MapCollisionRead*read;
#ifdef G_COD1_ACTOR_TAG_FX_H
 if(c&&c->current==ActorTagFxReadCurrent)return ActorTagFxOwned(c,NULL,-1);
#endif
 if(c&&c->current==ActorMapDropCurrent)return ActorMapDropTagOwned(c,NULL);
 if(!c||c->current!=ActorMapCollisionCurrent)return ActorMapEyeTagOwned(c,NULL);
 read=c->context;
 if(!read||c->poseRead!=read->prior||read->call->request.gameTime!=c->now)return 0;
 if(read->prior){
  const C1ActorPoseRead*p=read->prior;
  if(read->pose.partial||!p->scripted||read->pose.tick>=c->now||
     read->pose.tick!=p->header.tick||read->pose.identity!=p->identity||
     read->pose.frame!=p->frame||read->pose.gameFrame!=p->gameFrame)return 0;
 }else if(read->pose.tick!=c->now)return 0;
 return c->sourcePose==3&&c->scripted&&!c->jumper&&
    !memcmp(&c->lease,read->lease,sizeof(c->lease))&&c->sourceRevision==read->pose.bank&&
    c->genericBefore.revision==read->pose.record&&c->treeOwnerIdentity==read->pose.identity&&
    ActorMapCollisionPoseRead(&c->lease,c->now,&read->pose,1);
}
/* This is a local server pose. The source-pose packet has a finite
 * resource vocabulary for its consumer. A map UPDATE can have another
 * ordinary active leaf. Use the actual borrowed map clips, in source
 * order, with exactly the same sampling and controller application.
 * No packet ID is assigned and no model-local mapping is reused by ID. */
static int ActorMapLocalProjection(C1FActorTagCall*c){
 C1MapSetReview check={0};
 int ok;
 check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);
 ok=ActorMapLocalPoseOwned(c)&&C1XAnimStart(&check.tx,&cod1ActorXAnim[c->lease.actorIndex].tree)&&
    ActorMapReviewRows(&check,&c->genericBefore,0);
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 return ok;
}
static int ActorMapSightUpdate(void){
 return cod1Sight&&(cod1Sight->initial||cod1Sight->update||cod1Sight->script||(cod1Sight->pair&&cod1Sight->pair->reading));
}
/* A sight matrix on the local UPDATE path enters here from
 * ActorFaceTagMatrixRead between its resource and result fences. The
 * projection, local clip lookup, sampling, controller and matrix math
 * call no provider. All other readers retain both inner fences. */
static int ActorMapSightEnclosed(const C1FActorTagCall*c){
 return c==cod1FaceTagOperation&&c->sourcePose==2&&c->genericBefore.used&&
    c->scripted&&!c->jumper&&!c->poseRead&&c->current==ActorSightCurrent&&
    c->context==cod1Sight&&!cod1NativeDObjEnabled&&cod1Sight&&cod1Sight->update&&
    ActorSightSynchronous(cod1Sight);
}
/* SetLookAtAnimNodes can install the left/right knobs before a body
 * clip exists. Their local weights do not reach the root while each
 * group's own weight is zero. Account for every extra physical row,
 * using the two groups declared by this actor, never fixed ordinals. */
static int ActorMapDormantLook(const C1GARecord*r,const c1XAnimTree_t*tree,unsigned count){
 c1al14State_t look;
 unsigned extra=0;
 if(tree->live<=count||tree->live>tree->high||tree->high>tree->capacity||
    !tree->slots||!tree->rows||!r->nodes||tree->count!=C1GA_COUNT||
    tree->defs!=cod1GenericDefinitions)return 0;
 memcpy(&look,r->lookCells,sizeof(look));
 if(!look.ready||!C1AL14_StateValid(&look)||look.stamp<0||look.stamp>r->tick)return 0;
 for(unsigned side=1;side<=2;++side){
  unsigned root=look.nodes[side];
  if(root>=tree->count||!tree->defs[root].children||tree->defs[root].parent)return 0;
  if(!tree->slots[root]||C1ASP14_Positive(r->nodes[root].currentWeight))continue;
  for(unsigned i=root;i<tree->count;++i){
   const c1XAnimRow_t*row;
   if((i!=root&&tree->defs[i].parent!=root)||!tree->slots[i])continue;
   if(tree->slots[i]>tree->high||!(row=C1XAnimGet(tree,i))||!row->generation||
      row->slot!=tree->slots[i]||row->ordinal!=i||row->registrationGeneration||
      (i!=root&&tree->defs[i].children)||memcmp(&row->server,r->nodes+i,sizeof(row->server)))return 0;
   ++extra;
  }
 }
 return extra==tree->live-count;
}
/* INIT can select branch weights before the first MAIN has selected
 * a clip. The projection and the parent walk below have already checked
 * each positive row against its server clock. Require the complete live
 * tree here. A direct MAIN can query the head after selecting its
 * branches but before selecting its first clip. It still owns the
 * INIT tree. Neither a later selection nor a different tree can use it.
 * Never turn a failed leaf, cut subtree or missing clip into
 * a bind pose. The ordinary empty-child rule supplies no bone channels. */
static int ActorMapInitialBranches(const C1FActorTagCall*c,const c1XAnimTree_t*tree,
 const c1ast14Bank_t*bank,const c1ast14Node_t*nodes,unsigned count,c1ab14Accumulator_t*out){
 const cod1ActorScriptedController_t*m=&c->actorBefore.scriptedController;
 const C1GARecord*r=&c->genericBefore;
 unsigned i;
 /* Between INIT and SET 6, an unselected casualty still has the
  * component skeleton. No death clip has been sampled on this clock. */
 if(!c->scripted||c->jumper||!c->treeOwnerIdentity||
    (!c->actorBefore.alive&&!ActorMapInitDeath(&c->lease,&c->actorBefore)&&
     m->currentSource!=GSC_MAP_DEATH)||
    c->actorBefore.initialized||!c->actorBefore.nativeDataInitialized||
    !c->actorBefore.dataInitialized||!m->initialized||!m->entered||m->invalid||
    !m->initTask||m->actorSerial!=c->lease.serial||!m->revision||
    m->entered_ms<0||m->entered_ms>r->tick||
    r->tick>c->now||!r->used||m->runtime!=r->runtime||m->catalog!=r->catalog||
    !r->notify||r->notify->serial||r->notify->nameCount||
    !count||count>C1AST14_NODES||bank->count)return 0;
 if(tree->live!=count&&
    (m->selectionSerial||m->currentSource||!c->actorBefore.alive||
     !ActorMapDormantLook(r,tree,count)))return 0;
 if(m->currentSource||m->selectionSerial){
  const cod1ActorRecord_t*a=&c->actorBefore;
  if(c->sourcePose!=3||m->selectionSerial!=1||m->currentSource<1||
     (m->currentSource>3&&m->currentSource!=GSC_MAP_COMBAT&&m->currentSource!=GSC_MAP_DEATH)||
     m->currentSource!=a->mapPath.source||!m->lastSelectionFrame||
     m->lastSelectionFrame!=a->mapPath.frame||m->lastSelectionFrame!=cod1FaceFrames[c->lease.actorIndex].frame||
     r->tick!=c->now||m->initTask!=a->mapPath.directInit||a->mapPath.directTree!=c->treeOwnerIdentity||
     !ActorMapDirectInitOwner(a,&c->lease,cod1GenericMapOwner.program))return 0;
  /* A direct death may call DropWeapon before starting the first
   * death clip. Only use the live drop's hand tag and pose receipt. */
  if(m->currentSource==GSC_MAP_DEATH&&(a->alive||!ActorMapDeathSource(a)||
     !ActorMapDropTagOwned(c,NULL)))return 0;
  /* The first open-combat MAIN can query a tag after setting branch
   * weights but before selecting its first leaf. SELECT published the
   * same direct INIT receipt as for stop/run/walk. Accept only the live
   * stationary combat order with the matching body, class and category.
   * The local projection and both provider fences still own this read. */
  if(m->currentSource==GSC_MAP_COMBAT){
   if(c->current!=ActorLookFence||!a->dobj.present||a->dobj.busy||
      !ActorRefEqual(&a->owner,&c->lease.entity)||!ActorLeaseValid(&c->lease)||
      m->nativeClass268!=a->mapPath.kind||m->lastCategory258!=a->mapPath.category||
      a->defaults.allocation.cell025c!=a->mapPath.category||a->pathPlanning||
      !a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
      a->mapPath.goal!=a->goal.assignment||a->pathGraphReceipt||
      !ActorMapCombatStationary(a))return 0;
  }
 }
 for(i=0;i<count;i++)if(nodes[i].leaf!=-1)return 0;
 return C1AST14_Node(bank,nodes,count,0,1,out,1,1,0);
}
static int ActorMapSightPose(C1FActorTagCall*c,C1FActorTagResource*r,
 c1ab14Accumulator_t*out,unsigned*bones){
 c1ast14Node_t nodes[C1AST14_NODES];
 c1ast14Bank_t bank;
 c1asc14Walk_t walk;
 unsigned char active[C1GA_COUNT];
 const c1XAnimTree_t*tree;
 unsigned i,count=0;
 int partial=0,enclosed;
#ifdef C1_ACTOR_LOOK_LEAF_OWNER
 const C1ALCall*leafOwner;
#endif
 float controller[6];
 if(!c||!r||!r->full||!r->full->assembly||!out||!bones||
    (c->sourcePose==3?!ActorMapLocalProjection(c):
     !ActorMapSightUpdate()||!ActorSightTagOwned(c,NULL)||!ActorSightProjection(cod1Sight)))return 0;
 enclosed=ActorMapSightEnclosed(c);
 if((!enclosed&&!ActorFaceTagFence(c))||cod1NativeDObjEnabled||
    !(tree=ActorMapTreeForLease(&c->lease))||tree->count!=C1GA_COUNT)return 0;
#ifdef C1_ACTOR_LOOK_LEAF_OWNER
 /* ActorFaceTagFence ended in ActorFaceTagCurrent for this reader.
  * From here to the last binding, tree and clip lookups are local and
  * writes target only the scratch bank and traversal arrays. Never let
  * this proof cross an import, callback or storage publication. */
 leafOwner=enclosed?NULL:ActorMapEyeLeafOwner(c);
#endif
 /* Only lanes below clip->bones for leaves below count are consumed.
  * A sight leaf uses only the local ActorSightClip and ActorMapClipRead
  * between bindings. No index may survive a call into an owner callback. */
 walk.owner=NULL;
 /* No bank escapes this call. Only leaves below count are published.
  * A local projection still starts every issued mapping with zeroes,
  * including channels beyond this clip's current bone count. */
 bank.count=0;
 memset(active,0,sizeof(active));
 bank.bones=r->full->assembly->topology.boneCount;
 if(!bank.bones||bank.bones>=128||bank.bones!=c->actorBefore.dobj.summary.boneCount)return 0;
 /* For a newly reserved, empty tree all animation weights are zero.
  * C1AD14_Build evaluates each actual model's bind rotations, offsets,
  * duplicate bones and attachments. Still apply the live root controller. */
 if(!c->genericBefore.used){
  if(!ActorFaceInitialSight(c)||tree->high||tree->rows||tree->live||tree->capacity)return 0;
  memset(out,0,sizeof(*out)*bank.bones);
  if(!ActorPronePosePacket(&c->actorBefore,c->now,controller)||
     !C1APP14_Apply(r->full,controller,out,bank.bones)||!ActorFaceTagFence(c))return 0;
  *bones=bank.bones;return 1;
 }
 /* The immutable definitions are parent-before-child. Index plus one
  * encodes a reachable positive node, including the root. Unreachable
  * branches do not contribute, even with a nonzero local weight. */
 for(i=0;i<C1GA_COUNT;i++){
  const c1agt14Definition_t*d=cod1GenericDefinitions+i;
  const c1atl14Node_t*n=c->genericBefore.nodes+i;
  const c1XAnimRow_t*row;
  c1ast14Node_t*pose;
  /* Zero (including negative zero) is valid for both fields. Four
   * such weights can never contribute. Verify all four parent edges,
   * even in an unreachable branch, before using that shortcut. */
  if(i&&i+3<C1GA_COUNT&&d[0].parent<i&&d[1].parent<i+1&&d[2].parent<i+2&&d[3].parent<i+3&&
     !((C1ASP14_Bits(n[0].currentWeight)|C1ASP14_Bits(n[0].phase)|
        C1ASP14_Bits(n[1].currentWeight)|C1ASP14_Bits(n[1].phase)|
        C1ASP14_Bits(n[2].currentWeight)|C1ASP14_Bits(n[2].phase)|
        C1ASP14_Bits(n[3].currentWeight)|C1ASP14_Bits(n[3].phase))&0x7fffffffu)){
   i+=3;continue;
  }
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
   int binding;
   if(c->sourcePose==3){
#ifdef C1_ACTOR_LOOK_LEAF_OWNER
    if(leafOwner){
     if(!ActorMapEyeLeafMatches(c,leafOwner))return 0;
    }else
#endif
    if(!ActorMapLocalPoseOwned(c))return 0;
    if(!ActorMapClipRead(i,c->actor.epoch,&read))return 0;
    clip=(const c1ab14Clip_t*)read.body;
   }else clip=ActorSightClip(c,i);
   if(bank.count>=C1AST14_LEAVES||!clip)return 0;
   if(c->sourcePose!=2)memset(bank.map[bank.count],0,sizeof(bank.map[bank.count]));
   if(!(binding=(c->sourcePose==2?C1ASC14_MapVisit(r->full,clip,bank.map[bank.count],&walk):
                     C1ASC14_Map(r->full,clip,bank.map[bank.count]))))return 0;
   partial|=binding==C1ASC14_PARTIAL;
   pose->leaf=(int)bank.count;bank.clip[bank.count++]=clip;
  }
 }
 if(!count||!active[0]||C1ASP14_Bits(nodes[0].currentWeight)!=0x3f800000u)return 0;
 if(!bank.count){
  if(!ActorMapInitialBranches(c,tree,&bank,nodes,count,out)){
   if(g_debugMove.integer)
    G_Printf("[map pose] no channels owner=%u tick=%d branches=%u live=%u selection=%llu source=%d\n",
     c->lease.entity.slot,c->now,count,tree->live,c->actorBefore.scriptedController.selectionSerial,
     c->actorBefore.scriptedController.currentSource);
   return 0;
  }
 }else if(!C1ASC14_Sample(&bank,nodes,count,out,128,partial))return 0;
 if(!ActorPronePosePacket(&c->actorBefore,c->now,controller)||
    !C1APP14_Apply(r->full,controller,out,bank.bones)||(!enclosed&&!ActorFaceTagFence(c)))return 0;
 *bones=bank.bones;return 1;
}

/* A clock in the ordinary bank is independent from a placed map's
 * sparse graph. Use its own read fences, tag selector and bone cache.
 * A failed map lookup is never a reason to switch pose providers. */
static int ActorFaceCollisionCurrent(void*ctx){
 const C1MapCollisionRead*v=ctx;
 const unsigned i=v->lease->actorIndex;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const C1GARecord*r=cod1GenericActors+i;
 const cod1ActorRecord_t*a=cod1Actors+i;
 return cod1GenericEpoch==v->lease->entity.epoch&&cod1GenericReceipt&&
    !cod1GenericMapOwner.program&&!cod1MapTrees.ready&&!cod1GenericOperation.busy&&
    f->selected&&f->frame&&f->done&&!f->open&&!f->poisoned&&!f->count&&!f->nextNote&&
    f->gameFrame==level.framenum&&f->tick==level.time&&f->tick==v->call->request.gameTime&&
    f->tick==r->tick&&f->runtime==r->runtime&&f->catalog==r->catalog&&
    r->notify&&f->identity&&f->identity==r->notify->ownerIdentity&&
    !memcmp(&f->lease,v->lease,sizeof(*v->lease))&&!memcmp(&r->lease,v->lease,sizeof(*v->lease))&&
    !a->modelBusy&&!a->modelMethodBusy&&!a->spatial.busy&&!a->dobj.busy&&
    ActorPhysicalPoseRequestCurrent(v->call);
}
static int ActorFacePhysicalPose(C1MapCollisionRead*v,const GscEntityRef*actor){
 const cod1DObjPoseRequest_t*q=&v->call->request;
 C1FActorTagCall*c;
 C1FActorTagResource*r;
 c1DObjBones_t*cache;
 C1ActorXAnim*tree;
 float facial[2][25]={{0}};
 uint64_t revision,generation,pose;
 int accepted=0;
 if(!ActorFaceCollisionCurrent(v))return 0;
 c=ActorFaceTagAcquire(actor,"",q->gameTime,ActorFaceCollisionCurrent,v,NULL);
 if(!c)return 0;
 if(memcmp(&c->lease,v->lease,sizeof(c->lease))||!c->actorBefore.dobj.present||
    c->actorBefore.dobj.summary.topologySerial!=q->topology||
    c->actorBefore.dobj.summary.modelCount!=q->modelCount||
    c->actorBefore.dobj.summary.boneCount!=q->boneCount||
    !ActorFaceTagStart(c,facial)||c->sourcePose>1)goto done;
 r=ActorFaceTagResource(c);
 if(!r||!ActorFaceTagFence(c)||!r->full||!r->full->assembly||
    r->full->assembly->topology.modelCount!=q->modelCount||
    r->full->assembly->topology.boneCount!=q->boneCount)goto done;
 if(!cod1NativeDObjEnabled){
  c1aw14Pose_t full;
  if(ActorFaceModelPose(c,r,facial,&full)&&full.bones==q->boneCount&&ActorFaceTagFence(c))
   accepted=trap_Cod1DObjPhysicalPose(v->call->borrowed,q,full.matrix)==1&&ActorFaceTagFence(c);
  goto done;
 }
 if(!(tree=ActorXAnimAcquire(&c->genericBefore))||!(pose=tree->tree.serverPoseRevision))goto done;
 cache=ActorFacePrepareBones(c,r,C1DOBJ_PLAN_ALL,facial);
 if(!cache||!C1DObjAllReady(cache))goto done;
 generation=cache->generation;revision=cache->revision;
 if(!ActorFaceTagFence(c)||tree->tree.serverPoseRevision!=pose||
    cache->generation!=generation||cache->revision!=revision)goto done;
 accepted=trap_Cod1DObjPhysicalPose(v->call->borrowed,q,cache->pose.matrix)==1&&
    ActorFaceTagFence(c)&&tree->tree.serverPoseRevision==pose&&
    cache->generation==generation&&cache->revision==revision;
done:
 ActorFaceTagRelease(c);
 return accepted;
}

/* Build all model-space rows for the single synchronous server visitor.
 * The collision walker applies the world transform itself. */
static int ActorMapPhysicalPose(C1PhysicalDObjPose*call,const GscEntityRef*actor,
 const cod1ActorLease_t*lease){
 const cod1DObjPoseRequest_t*q=&call->request;
 C1MapCollisionRead read={call,lease};
 C1ActorPoseRead prior;
 C1FActorTagCall*c;
 C1FActorTagResource*r;
 c1ab14Accumulator_t accum[128];
 c1aw14Pose_t pose;
 unsigned bones=0;
 int accepted=0;
 /* A shot can run before or after this target's update. A continuation
  * through a body can also visit the original shooter. Keep the physical
  * request at the current time. Only an authenticated native VM phase
  * can borrow the preceding closed tree, just as for the muzzle. */
 if(cod1GenericEpoch||!cod1GenericMapOwner.program)return ActorFacePhysicalPose(&read,actor);
 if(cod1NativeDObjEnabled)return 0;
 if(!ActorMapCollisionPoseRead(lease,q->gameTime,&read.pose,0))return 0;
 if(read.pose.tick!=q->gameTime){
  const cod1ActorRecord_t*a=cod1Actors+lease->actorIndex;
  int mode=a->alive?0:a->turretMount.currentStack[0]==6?C1_POSE_DEATH_HIT:1;
  if(read.pose.partial||read.pose.tick>q->gameTime||
     !ActorPoseReadBeginMode(actor,q->gameTime,&prior,mode))return 0;
  read.prior=&prior;
 }
 c=ActorFaceTagAcquire(actor,"",q->gameTime,ActorMapCollisionCurrent,&read,read.prior);
 if(!c)return 0;
 c->sourcePose=3;c->sourceRevision=read.pose.bank;
 cod1FaceTagOperation=c;cod1FaceTagBusy=actor->epoch;
 if(!c->scripted||!c->actorBefore.dobj.present||
    c->actorBefore.dobj.summary.topologySerial!=q->topology||
    c->actorBefore.dobj.summary.modelCount!=q->modelCount||
    c->actorBefore.dobj.summary.boneCount!=q->boneCount||
    !ActorFaceTagFence(c))goto done;
 r=ActorFaceTagResource(c);
 if(!r||!ActorFaceTagFence(c)||!r->full||!r->full->assembly||
    r->full->assembly->topology.modelCount!=q->modelCount||
    r->full->assembly->topology.boneCount!=q->boneCount)goto done;
 if(!ActorMapSightPose(c,r,accum,&bones)||bones!=q->boneCount||
    !C1AD14_Build(r->full,accum,bones,&pose)||pose.bones!=bones||!ActorFaceTagFence(c))goto done;
 accepted=trap_Cod1DObjPhysicalPose(call->borrowed,q,pose.matrix)==1&&ActorFaceTagFence(c);
done:
 ActorFaceTagRelease(c);
 return accepted;
}
