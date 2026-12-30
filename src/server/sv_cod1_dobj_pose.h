#ifndef SV_COD1_DOBJ_POSE_H
#define SV_COD1_DOBJ_POSE_H

#include "../game/cod1_dobj_physical_pose.h"

void SV_Cod1SetDObjPoseSupport(int supported);
int SV_Cod1DObjPoseBridge(const cod1DObjPoseRequest_t *borrowed,
    const cod1DObjPoseRequest_t *snapshot,const float (*rows)[16]);

#endif
