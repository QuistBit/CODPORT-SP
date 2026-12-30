/* Native 530E8..53188: the link owns translation. 52DC0 still runs on
 * the real XAnim tree with class-1 weighting and the current frame angles.
 * 45280(entity,1) changes the rotational part of the link only. */
static int ActorCustomLocal(const float parent[12],const float world[12],
                            const float angles[3],float local[12]){
 float pose[12];
 if(!C1EL_Bind(parent,0,world+9,angles,pose,NULL))return 0;
 memcpy(local,pose,9*sizeof(*local));return 1;
}
/* A linked actor keeps the translation in its actual parent frame.
 * The selected ordinary MAIN still computes its own heading, path,
 * interest and XAnim interval before this callback-free publication. */
static void ActorLinkedFacingWrite(C1GARecord*r,const C1PredictionMotion*motion,
 unsigned char kind,const float world[12],const float angles[3],const float local[12]){
 const cod1ActorLease_t*l=&r->lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 gentity_t*e=g_entities+l->entity.slot;
 ActorMovementFacing(r,motion,kind);
 a->defaults.lifeWords[(0x2ac-0x26c)/4]=motion->physics;
 memset(&a->defaults.lifeWords[(0x278-0x26c)/4],0,12);
 memset(&a->defaults.lifeWords[(0x298-0x26c)/4],0,12);
 a->defaults.pathWords[(0x748-0x374)/4]=0;
 memcpy(a->nativeData.entity.origin,world+9,12);
 memcpy(cod1EntityLinks[l->entity.slot].local,local,9*sizeof(float));
 EntityLinkPose(e,world+9,angles,1);
}
typedef struct {C1EntityLink edge;float parent[12],world[12],yaw;} C1LinkedBasePose;
static int ActorLinkedBaseRead(C1MapMovement*c,C1LinkedBasePose*pose){
 const cod1ActorLease_t*l=&c->owner->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 float angles[3];
 if(!ActorLinkedBaseCurrent(a)||a->scriptedController.resumed4)return 0;
 pose->edge=cod1EntityLinks[l->entity.slot];
 if(!EntityLinkScriptedFrame(l,pose->parent)||!C1EL_Multiply(pose->edge.local,pose->parent,pose->world)||
    !C1EL_Angles(pose->world,angles)||!ActorMapMovementCurrent(c)||!ActorLinkedBaseCurrent(a)||
    memcmp(&pose->edge,cod1EntityLinks+l->entity.slot,sizeof(pose->edge)))return 0;
 pose->yaw=angles[1];return 1;
}
static int ActorLinkedBasePublish(C1MapMovement*c,const C1LinkedBasePose*pose,
 const C1PredictionMotion*t,const C1PathStep*plan,int travel,int*stage){
 const cod1ActorLease_t*l=&c->owner->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 float parent[12],local[12]={0},angles[3]={0,t->body.yaw,0};
 if(plan->traverse||c->world||!ActorMapMovementCurrent(c)||!ActorLinkedBaseCurrent(a)||
    !EntityLinkScriptedFrame(l,parent)||memcmp(parent,pose->parent,sizeof(parent))||
    !ActorCustomLocal(parent,pose->world,angles,local)||!ActorMapMovementCurrent(c)||
    !ActorLinkedBaseCurrent(a)||a->scriptedController.resumed4||
    memcmp(&pose->edge,cod1EntityLinks+l->entity.slot,sizeof(pose->edge)))return 0;
 *stage=7;
 memcpy(a->defaults.pathWords,plan->path,sizeof(plan->path));
 memcpy(a->motion.route.turnDirections,plan->history.direction,sizeof(plan->history.direction));
 a->motion.route.turnNext=plan->history.next;
 if(travel&&c->count<10)a->motion.route.turnCount=c->count+1;
 ActorLinkedFacingWrite(cod1GenericActors+l->actorIndex,t,a->scriptedController.nativeClass268,pose->world,angles,local);
 return ActorMapLinkAndContact(c->owner,pose->world+9,stage);
}
static int ActorCustomMotion(C1MapPoseCall*c,char*error,size_t cap){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 const unsigned i=l->actorIndex;
 cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 const c1XAnimTree_t*tree=ActorMapTreeForLease(l);
 C1GARecord*r=cod1GenericActors+i;
 const C1EntityLink before=cod1EntityLinks[l->entity.slot];
 const unsigned mode=a->defaults.allocation.cell0134,category=a->defaults.allocation.cell025c;
 const int now=c->request.now;
 const uint64_t selection=a->scriptedController.selectionSerial;
 c1agr14Projection_t active={0};
 c1ari14Result_t root;
 C1PredictionFacing f={0};
 C1PredictionMotion motion;
 float world[12],parent[12],next[12],angles[3],local[12];
 int stage=0;
 if(!ActorMapPublishCurrent(c)||!ActorLeaseValid(l)||!ActorCustomCurrent(a)||!tree||
    a->mapPath.frame!=c->request.generation||category<2||category>7||
    !ActorMapRouteGoal(l,a)||a->mapPath.category!=category||r->detachedMG||
    !EntityLinkScriptedFrame(l,parent)||!C1EL_Multiply(before.local,parent,world)||
    !C1EL_Angles(world,angles)||!ActorMapPublishCurrent(c))goto fail;
 stage=2;
 if(!MotionCollectRoots(r->nodes,tree,ActorMapMotionRoot,0,-1,0,1,&active)||
    !C1ARI14_Interval(active.roots,active.leaves,active.nodes,active.count,1,&root))goto fail;
 stage=3;
 f.base[0]=o->pitch;f.base[1]=o->yaw;f.base[2]=o->yawCopy;
 memcpy(f.alternate,a->orientAngles138,12);
 f.look[0]=o->lookPitch;f.look[1]=o->lookYaw;
 f.body=angles[1];f.disabled=a->nativeData.actor.zeroCells[3];
 f.start=a->nativeData.actor.zeroCells[4];f.duration=a->nativeData.actor.zeroCells[5];
 f.now=now;f.from=world+9;f.useAlternate=mode!=0;
 if(mode&&!ActorMapOverrideCurrent(l,r,cod1ActorImmediate+i,mode,now,0))goto fail;
 if(mode==3){
  cod1ActorLease_t target;
  if(!t->enemyKnown||!t->enemy.epoch||!SentientLeaseForEntity(&t->enemy,&target)||
     !ActorLeaseValid(&target)||!ActorMapDirectFacing(now,(const unsigned char*)a->defaults.pathWords,
       a->observations.row[target.sentientIndex].word))goto fail;
  f.enemy=g_entities[target.entity.slot].r.currentOrigin;
 }else if(mode!=1&&(mode||a->defaults.allocation.cell0120!=1))goto fail;
 if(!ActorPredictionCompute(&f,category,&root,&motion))goto fail;
 angles[0]=angles[2]=0;angles[1]=motion.body.yaw;
 memcpy(local,before.local,sizeof(local));
 stage=6;
 if(!EntityLinkScriptedFrame(l,next)||memcmp(parent,next,sizeof(parent))||
    !ActorCustomLocal(next,world,angles,local)||!ActorMapPublishCurrent(c)||!ActorLeaseValid(l)||
    !ActorCustomCurrent(a)||a->scriptedController.selectionSerial!=selection||
    memcmp(&before,cod1EntityLinks+l->entity.slot,sizeof(before)))goto fail;
 ActorLinkedFacingWrite(r,&motion,1,world,angles,local);
 stage=7;
 if(!ActorMapLinkAndContact(c,world+9,&stage))goto fail;
 return 1;
fail:
 if(error&&cap&&!*error)snprintf(error,cap,"actor %u/%u custom pose: stage %d mode %u class %u",
    l->entity.slot,l->entity.generation,stage,mode,category);
 return 0;
}
