/* Shared only by the two GAME adapters. No pointers or client ABI. */
#ifndef G_COD1_ACTOR_TAG_FX_H
#define G_COD1_ACTOR_TAG_FX_H
#include "../bg_cod1_tag_pose.h"

typedef struct {
    uint64_t session,early,program,operation,topology,lease,epoch;
    uint64_t frame,tree,record,identity,bank,initTask,initRevision;
    uint64_t deathSelection,deathRevision;
    int deathMode;
    unsigned slot,generation,actorIndex,models,bones;
    int index,logical,now,gameFrame,poseTime,poseFrame,partial;
    float origin[3],angles[3];
} C1ActorTagFxPin;

int G_Cod1ActorTagFxBind(C1ActorTagFxPin *,const GscTagFxQuery *,uint64_t,int);
int G_Cod1ActorDeathFxModel(C1ActorTagFxPin *,GscTagFxQuery *,uint64_t,int);
int G_Cod1ActorTagFxCurrent(const C1ActorTagFxPin *,const GscTagFxQuery *);
int G_Cod1ActorTagFxBone(const C1ActorTagFxPin *,GscTagFxQuery *);
int G_Cod1ActorTagFxSample(const C1ActorTagFxPin *,const GscTagFxQuery *,
                           int (*)(void *),void *,cod1TagPose_t *);
#endif
