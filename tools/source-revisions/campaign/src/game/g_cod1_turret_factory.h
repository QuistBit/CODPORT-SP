#ifndef G_COD1_TURRET_FACTORY_H
#define G_COD1_TURRET_FACTORY_H
#include "cod1_gsc/gsc_fixture.h"
int G_Cod1TurretFactoryMapCleanup(void);
int G_Cod1TurretFactoryBeforeFree(const GscEntityRef*);
int G_Cod1TurretFactoryThreadRead(const GscEntityRef*,GscEntityExecutionCertificate*);
int G_Cod1TurretFactoryPrivate(const void*,size_t);
/* -1: not this factory's allocation; 0: owned but refused; 1: assigned.
 * Registration is not a DObj/current-pose receipt. */
int G_Cod1TurretFactorySetModel(const GscEntityRef*,const char*,char*,size_t);
/* Pure calculation. A committed allocation is required to store the word. */
int G_Cod1TurretScriptWord(const GscTurretRequest*,uint32_t,int,uint32_t*,GscTurretReply*,char*,size_t);
int G_Cod1TurretTrackedEntity(uint64_t,uint32_t,int,uint64_t,GscEntityRef*);
int G_Cod1TurretPlacedSlotBusy(unsigned);
int G_Cod1TurretPlacedOwner(const GscEntityRef*);
int G_Cod1TurretFactoryOwns(const GscEntityRef*);
int G_Cod1TurretFactoryDeleteStage(const GscEntityRef*,uint64_t,int);
int G_Cod1TurretFactoryFiring(const GscEntityRef*,unsigned);
int G_Cod1MapPlacedGunFiring(const GscEntityRef*);
uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*);
int G_Cod1TurretFactoryMovable(const GscEntityRef*);
/* 38980 writes only position and relinks the already-linked body. */
int G_Cod1TurretFactorySetOrigin(const GscEntityRef*,const float[3]);
/* A NULL origin is an angles write. Full poses come from the link owner. */
int G_Cod1TurretFactoryMove(const GscEntityRef*,const float*,const float*,int);
/* -1 only for an absent factory allocation, 0 on refusal, 1 on commit. */
int G_Cod1TurretFactoryScript(void*,const GscTurretRequest*,GscTurretReply*,char*,size_t,int(*)(void*),void*);
#endif
