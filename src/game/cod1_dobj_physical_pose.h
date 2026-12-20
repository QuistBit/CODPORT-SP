/* Paired native ENGINE/GAME request. Matrices stay with GAME and can only
 * be visited synchronously while the exact pending request is current. */
#ifndef COD1_DOBJ_PHYSICAL_POSE_H
#define COD1_DOBJ_PHYSICAL_POSE_H

#include "cod1_spatial.h"

#define COD1_DOBJ_POSE_VERSION 1u
#define COD1_DOBJ_POSE_API 0x44500101
#define COD1_DOBJ_POSE_MAX_BONES 128u

/* Optional native extension, independent of the historical import enum. */
enum { G_COD1_DOBJ_PHYSICAL_POSE = 1040, GAME_COD1_DOBJ_PHYSICAL_POSE = 40 };

typedef struct {
    uint32_t version, bytes;
    cod1SpatialActorKey_t key;
    uint64_t topology, frame, serial;
    uint32_t modelCount, boneCount;
    int32_t serverId, gameTime;
} cod1DObjPoseRequest_t;

_Static_assert(sizeof(cod1DObjPoseRequest_t)==72, "native DObj pose request size");

#endif
