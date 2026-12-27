/* Optional, read-only native campaign import. No pointer is retained. */
#ifndef COD1_PROGRAM_CONTROLS_H
#define COD1_PROGRAM_CONTROLS_H

/* Offer on GAME_COD1_STATE_ABI independently of the snapshot ABI. An
 * older module returns -1 for this pair and uses its original imports. */
#define G_COD1_PROGRAM_CONTROLS 1051
#define COD1_PROGRAM_CONTROLS_API 0x43504301
#define COD1_PROGRAM_CONTROLS_TREES 514

int Cvar_Cod1ProgramControls(const char *developer, const char *save, const char *map,
                             const char *randomFloat, const char *trees);
void G_Cod1AcceptProgramControls(int enabled);
int G_Cod1ProgramControlsActive(void);
int trap_Cod1ProgramControls(const char *developer, const char *save, const char *map,
                             const char *randomFloat, const char *trees);

#endif
