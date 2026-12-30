#ifndef G_COD1_ACTOR_POSE_READ_H
#define G_COD1_ACTOR_POSE_READ_H
/* Include after the private generic record. Authority is passed explicitly
 * down one synchronous getter, never installed as an ambient clock policy. */
#include "../g_cod1_actor_read_phase.h"
typedef struct {
 cod1ActorReadPhase_t phase;
 C1GARecord header;
 GscEntityRef occupiedGun;
 uint64_t identity,frame;
 int gameFrame,scripted,pendingMuzzle;
} C1ActorPoseRead;
static int ActorGenericReadOwnerCurrent(const C1GARecord*,const C1GARecord*,uint64_t);
static int ActorPoseReadBegin(const GscEntityRef*,int,C1ActorPoseRead*);
static int ActorPoseReadAllowed(const C1GARecord*,int,const C1ActorPoseRead*);
static int ActorFaceUnmountedSampleRead(const GscEntityRef*,int,float[98],float[2][21],int(*)(void*),void*,const C1ActorPoseRead*);
static int ActorScriptedSampleFullRead(const GscEntityRef*,int,float[98],float[2][21],float[2][25],int(*)(void*),void*,const C1ActorPoseRead*);
static int ActorFaceTagMatrixRead(const GscEntityRef*,const char*,int,float[16],int(*)(void*),void*,const C1ActorPoseRead*);
#endif
