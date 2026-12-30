/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "cg_snapshot.c"
snapshot_t*C1SnapshotReadFixture(void){return CG_ReadNextSnapshot();}
int C1SnapshotNextFixture(snapshot_t*s){return CG_SetNextSnap(s);}
unsigned C1SnapshotBankBytes(void){return sizeof(cnsBank);}
void C1SnapshotTransitionFixture(centity_t*c){c->interpolate=qtrue;CG_TransitionEntity(c);}
void C1SnapshotResetFixture(centity_t*c){CG_ResetEntity(c);}
