/* SPDX-License-Identifier: GPL-3.0-or-later
 * Authored prepared resource-cache fixture. Actual production effect code,
 * no actual CSV/WAV registration, EFX/device rendering or audio backend. */
#include "cg_effects.c"
void C1ImpactFixture(void) {
 int i;memset(&ciState,0,sizeof(ciState));ciState.prepared=ciState.capable=1;
 ciEnabled.integer=1;ciDebug.integer=0;ceEnabled.integer=0;cg_tracerChance.value=0;
 for(i=0;i<4;++i)ciState.table.row[i][0].present=1;
 ciState.sound[0][0].count=1;ciState.sound[0][0].variant[0].handle=1401;
 ciState.sound[0][0].variant[0].native.probability=1;
 ciState.sound[0][0].variant[0].native.volumeMin=ciState.sound[0][0].variant[0].native.volumeMax=1;
 ciState.sound[0][0].variant[0].native.pitchMin=ciState.sound[0][0].variant[0].native.pitchMax=1;
}
