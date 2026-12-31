#include "../../qcommon/cod1_actor_mounted_pose14.h"

/* A flagged knob can immediately follow SetTurretAnim in the same VM
 * slice, before the next physical fit. Capture the selected mount, sample
 * its gun privately and validate the same inputs again after the callback. */
typedef struct {
 GscEntityRef gun;
 uint64_t tree;
 unsigned group;
 float tag[16],height,increment;
} C1MapMountRestart;

static int ActorMapRestartSample(const C1ActorMapCommand*m,C1MapMountRestart*out){
 const cod1ActorLease_t*l=&m->lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const GscActorAnimationRequest*q=m->q;
 C1TRecord*gun,copy;
 C1TARecord animation;
 float phases[3],weights[3];
 unsigned k;
 if(cod1TurretFitBusyEpoch||cod1TurretMountedBusyEpoch||cod1TurretAnimationOperation.busy||
    !ActorMapMountedPhysical(l)||!GscMapTurretSource(a->scriptedController.currentSource)||
    a->scriptedController.currentSource!=a->mapPath.source||
    a->turretAnimRuntime!=q->runtime_identity||a->turretAnimCatalog!=q->catalog_identity||
    a->turretAnim11B4!=q->animation[0].ordinal||m->now!=level.time||
    !(gun=TurretFind(&a->turretMount.occupiedGun)))return 0;
 animation=cod1TurretAnimations[gun-cod1Turrets];
 if(!animation.gunActive||!animation.treeSerial||!TurretAnimationLive(&animation,gun,m->now)||
    animation.lease.serial!=l->serial||animation.lease.actorIndex!=l->actorIndex||
    animation.runtime!=q->runtime_identity||animation.catalog!=q->catalog_identity||
    !TurretAnimationAdvance(&animation,m->now))return 0;
 for(k=0;k<3;k++){
  phases[k]=animation.gunNode[k].phase;
  weights[k]=animation.gunNode[k].currentWeight;
 }
 copy=*gun;
 if(!TurretGunPose(gun->controls,1,phases,weights,&copy.pose)||
    !TurretMountedTag(&copy,"tag_weapon",out->tag))return 0;
 out->gun=gun->owner;out->tree=animation.treeSerial;out->group=a->turretAnim11B4;
 out->height=a->turretMount.relativeOrigin[2]-out->tag[14];
 out->increment=gun->placed.weapon.animHorRotateIncrement;
 return 1;
}

static int ActorMapRestartCurrent(const C1ActorMapCommand*m,const C1MapMountRestart*fit){
 C1MapMountRestart now;
 return !fit->group||(ActorMapRestartSample(m,&now)&&ActorRefEqual(&fit->gun,&now.gun)&&
    fit->tree==now.tree&&fit->group==now.group&&fit->height==now.height&&
    fit->increment==now.increment&&!memcmp(fit->tag,now.tag,sizeof(fit->tag)));
}

static int ActorMapRestartChildren(const C1ActorMapCommand*m,c1XAnimTxn_t*tx,C1MapMountRestart*fit){
 const GscActorAnimationRequest*q=m->q;
 const cod1ActorRecord_t*a=cod1Actors+m->lease.actorIndex;
 const c1ar14Root_t*bank[21]={0};
 c1amp14Group_t g;
 c1att14Selection_t pose;
 unsigned family,k;
 float yaw,scalars[3];
 if(!a->turretMount.mounted||!q->notify[0]||
    (q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&q->method!=GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART)||
    a->turretAnim11B4!=q->animation[0].ordinal)return 1;
 family=ActorGenericOrdinal("turret_ai");
 if(!ActorMapRestartSample(m,fit)||!C1AMP14_Group(tx->tree,family,fit->group,&g))return 0;
 for(k=0;k<3*g.width;k++){
  C1MapClipRead clip;
  unsigned n=g.node[4+k];
  if(!ActorMapClipRead(n,m->lease.entity.epoch,&clip))return 0;
  bank[k]=cod1LocoResources.leaf[n].root;
 }
 yaw=C1TM_Degrees(atan2((double)fit->tag[1],(double)fit->tag[0]));
 memcpy(scalars,q->scalar_bits,sizeof(scalars));
 return C1AMP14_Select(tx,family,&g,bank,yaw,fit->increment,fit->height,scalars,&pose);
}

/* The sparse owner has just processed the original weapon MAIN and its
 * children. Capture the gun tags and selection under that completed visit.
 * Keep using the keyed map DObj when fitting the actor to the floor. */
typedef struct {
 C1MapPoseCall *visit;
 cod1TurretMountFitSample_t sample;
 unsigned group;
} C1MapMountedFit;

static int ActorMapFitCurrent(void*ctx){
 const C1MapMountedFit*fit=ctx;
 const C1MapPoseCall*c=fit->visit;
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 const cod1ActorRecord_t*a;
 if(!ActorMapPublishCurrent(fit->visit)||!ActorMapMountedPhysical(l))return 0;
 a=cod1Actors+l->actorIndex;
 return a->turretAnim11B4==fit->group&&a->turretAnimRuntime==a->scriptedController.runtime&&
  a->turretAnimCatalog==a->scriptedController.catalog&&
  GscMapTurretSource(a->scriptedController.currentSource)&&
  a->scriptedController.currentSource==a->mapPath.source&&a->mapPath.frame==c->request.generation&&
  c->tree==fit->sample.revision&&ActorRefEqual(&a->turretMount.occupiedGun,&fit->sample.gun)&&
  ActorRefEqual(&l->entity,&fit->sample.actor);
}
static int ActorMapFitSample(void*ctx,const GscEntityRef*gun,cod1TurretMountFitSample_t*out){
 const C1MapMountedFit*fit=ctx;
 if(!gun||!out||!ActorRefEqual(gun,&fit->sample.gun)||!ActorMapFitCurrent(ctx))return 0;
 *out=fit->sample;return 1;
}

static int ActorMapMountedPose(C1MapPoseCall*c){
 C1MapMountedFit fit={0};
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 unsigned i=l->actorIndex,k,family;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const c1ar14Root_t*bank[21]={0};
 c1amp14Group_t g;
 c1att14Selection_t pose;
 C1TRecord*gun;
 C1GARecord*r=cod1GenericActors+i;
 C1ActorXAnimCommand edit={0};
 C1MapSetReview check={0};
 float yaw,desired;
 int now=c->request.now,ok=0;
 if(!ActorMapPublishCurrent(c)||!ActorMapMountedPhysical(l)||!ActorMapFaceBound(i)||
    cod1TurretFitBusyEpoch||cod1TurretMountedBusyEpoch||cod1GenericOperation.busy||
    !G_Cod1ActorReserveSettled())return 0;
 fit.visit=c;fit.group=a->turretAnim11B4;
 fit.sample.actor=l->entity;fit.sample.gun=a->turretMount.occupiedGun;
 fit.sample.tick=now;fit.sample.revision=c->tree;
 gun=TurretFind(&fit.sample.gun);family=ActorGenericOrdinal("turret_ai");
 edit.owner=cod1ActorXAnim+i;edit.source=edit.stage=r;edit.direct=1;
 edit.identity=edit.owner->identity;edit.revision=r->revision;
 if(!gun||!ActorMapFitCurrent(&fit)||!C1AMP14_Group(&edit.owner->tree,family,fit.group,&g)||
    !TurretPrepare(gun,now)||!ActorMapFitCurrent(&fit)||
    !TurretMountedTag(gun,"tag_weapon",fit.sample.tagWeapon)||
    !TurretMountedTag(gun,"tag_aim",fit.sample.tagAim))return 0;
 for(k=0;k<3*g.width;k++){
  C1MapClipRead clip;
  unsigned n=g.node[4+k];
  if(!ActorMapClipRead(n,l->entity.epoch,&clip))return 0;
  bank[k]=cod1LocoResources.leaf[n].root;
 }
 desired=a->turretMount.relativeOrigin[2]-fit.sample.tagWeapon[14];
 yaw=C1TM_Degrees(atan2((double)fit.sample.tagWeapon[1],(double)fit.sample.tagWeapon[0]));
 check.items=check.local;check.capacity=sizeof(check.local)/sizeof(check.local[0]);
 if(!C1XAnimStart(&check.tx,&edit.owner->tree)||
    !C1AMP14_Stage(&check.tx,family,&g,bank,yaw,gun->placed.weapon.animHorRotateIncrement,desired,&pose)||
    !ActorMapReviewRows(&check,r,0)||!ActorMapFitCurrent(&fit)||!C1XAnimApply(&check.tx))goto done;
 edit.tx=check.tx;ActorXAnimPublishRows(&edit);ActorMapFaceProject(i);
 c->record=r->revision;c->tree=fit.sample.revision=edit.owner->tree.revision;
 fit.sample.endpoint=pose.endpoint;
 fit.sample.endpointRootZ=pose.rowHeight[pose.lowerRow];
 memcpy(fit.sample.rootRotation,pose.root.q2,8);
 memcpy(fit.sample.rootTranslation,pose.root.translation,12);
 ok=1;
done:
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 if(!ok||!ActorMapFitCurrent(&fit))return 0;
 return G_Cod1TurretMountFit(&fit.sample.gun,now,ActorMapFitSample,ActorMapFitCurrent,&fit)&&
        ActorMapFitCurrent(&fit);
}
