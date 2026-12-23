/* Port-internal script-model discriminator in the existing snapshot field.
 * This is not the original CoD network ABI. entityState_t.density already
 * has a 10-bit NETF in msg.c; no structure, enum, or wire layout changes. */
#ifndef BG_COD1_SCRIPT_ENTITY_H
#define BG_COD1_SCRIPT_ENTITY_H

#define COD1_SCRIPT_MODEL_NET_MARKER 678
#define COD1_VEHICLE_NET_MARKER 679

/* GAME 384E0, 38070 and 380B0. The flags belong to entityState, not
 * to the actor owner. A drone remains a script_model even before setModel.
 * Common shape for GAME gentity_t and server sharedEntity_t. Pass a stable
 * pointer only. The caller separately verifies the allocation and class. */
#define C1SM_FAKE_AI         0x10
#define C1SM_LOCK_LIGHT_VIS  0x10000
#define C1SM_MODEL_CONTENTS  0x2080u
#define C1SM_DRONE_CONTENTS  (C1SM_MODEL_CONTENTS | 0x8000u)
#define C1SM_DroneShape(e) ( \
    (e)->s.eType==ET_GENERAL && (e)->s.density==COD1_SCRIPT_MODEL_NET_MARKER && \
    ((e)->s.eFlags&C1SM_FAKE_AI) && !(e)->r.bmodel && !(e)->s.solid && \
    !((e)->r.svFlags & (SVF_BOT|SVF_CASTAI)) && (e)->r.contents==C1SM_DRONE_CONTENTS && \
    (e)->r.mins[0]==-15 && (e)->r.mins[1]==-15 && (e)->r.mins[2]==0 && \
    (e)->r.maxs[0]==15 && (e)->r.maxs[1]==15 && (e)->r.maxs[2]==72 )
#define C1SM_ScriptHull(e) ( \
    (!(e)->r.contents && !((e)->s.eFlags&C1SM_FAKE_AI)) || C1SM_DroneShape(e) )

#endif
