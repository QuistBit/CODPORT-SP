#ifndef G_COD1_ACTOR_READ_PHASE_H
#define G_COD1_ACTOR_READ_PHASE_H
#include <stdint.h>
/* GAME-private data receipt. This does not execute or advance a VM/actor. */
typedef struct {
 const void *instance;
 uint64_t epoch,session,generation;
 int64_t origin;
 int now,previousTime,gameFrame,logical,nativeStage;
 /* Nonzero only within one prediction on a selected map death MAIN. */
 uint64_t actorSerial,treeIdentity,selection,selectedFrame;
} cod1ActorReadPhase_t;
int G_Cod1ScriptFrameEntered(void);
int G_Cod1ActorReserveSettled(void);
struct GscActorMethodRequest;
/* Private synchronous prediction input. The stamp never contains graph pointers. */
struct GscSession;
typedef struct { uint64_t receipt,revision,registry,incarnation; } C1PredictionStamp;
typedef struct { C1PredictionStamp stamp; unsigned count; float xyz[64][3]; } C1PredictionNodes;
int G_Cod1GamePredictionLive(const struct GscActorMethodRequest *,uint64_t,void *,const C1PredictionStamp *);
C1PredictionNodes G_Cod1GamePredictionNodes(const struct GscActorMethodRequest *,uint64_t,void *,const float *);
int G_Cod1GamePredictionBound(struct GscSession *,uint64_t,const struct GscActorMethodRequest *);
C1PredictionNodes G_Cod1NodePredictionQuery(struct GscSession *,uint64_t,const struct GscActorMethodRequest *,const float *);
int G_Cod1NodePredictionStamp(struct GscSession *,uint64_t,const struct GscActorMethodRequest *,const C1PredictionStamp *);

int G_Cod1GamePredictionCurrent(const struct GscActorMethodRequest *,uint64_t,void *);
int G_Cod1GamePredictionGround(const struct GscActorMethodRequest *q,uint64_t frame,void *context,int commit);
int G_Cod1GamePredictionNote(const struct GscActorMethodRequest *,uint64_t,void *,unsigned,const char *,const char *);
struct GscActorMethodReply;
const char *G_Cod1ActorPredictionInvoke(const struct GscActorMethodRequest *,uint64_t,void *,struct GscActorMethodReply *);
int G_Cod1GscReservePhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t *out);
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*);
#endif
