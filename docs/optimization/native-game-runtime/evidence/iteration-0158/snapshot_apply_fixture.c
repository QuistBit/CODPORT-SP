/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "cg_snapshot.c"
snapshot_t*C1SnapshotReadFixture(void){return CG_ReadNextSnapshot();}
int C1SnapshotInitialFixture(snapshot_t*s){return CG_SetInitialSnapshot(s);}
int C1SnapshotNextFixture(snapshot_t*s){return CG_SetNextSnap(s);}
void C1SnapshotTransitionFixture(void){CG_TransitionSnapshot();}
void C1SnapshotResetFixture(centity_t*c){CG_ResetEntity(c);}
unsigned C1SnapshotStorageBytes(void){return sizeof(cnsBank)+sizeof(cnsOwner);}
