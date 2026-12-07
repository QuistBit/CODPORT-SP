/* SPDX-License-Identifier: GPL-3.0-or-later
 * Actual complete production snapshot TU. Only outer nextState/interpolate
 * setup is authored; the real transition and reset functions execute. */
#include "cg_snapshot.c"
void C1SnapshotTransitionFixture(centity_t *cent) {
 cent->interpolate=qtrue;CG_TransitionEntity(cent);
}
void C1SnapshotResetFixture(centity_t *cent) {CG_ResetEntity(cent);}
