/* Optional, read-only native campaign import. No pointer is retained. */
#ifndef COD1_PROGRAM_CONTROLS_H
#define COD1_PROGRAM_CONTROLS_H

/* Offer on GAME_COD1_STATE_ABI independently of the snapshot ABI. An
 * older module returns -1 for this pair and uses its original imports. */
#define G_COD1_PROGRAM_CONTROLS 1051
#define COD1_PROGRAM_CONTROLS_API 0x43504301
#define COD1_PROGRAM_CONTROLS_TREES 514

/* V1 remains unchanged. V2 can be offered independently after V1.
 * Only a successful complete comparison publishes a private reply.
 * Integers are the live record fields, including zero on a miss. */
#define G_COD1_PROGRAM_VALUES 1053
#define COD1_PROGRAM_VALUES_API 0x43504302
typedef struct cod1ProgramValues_s {
    int bytes, developer, save;
} cod1ProgramValues_t;

int Cvar_Cod1ProgramValues(const char *developer, const char *save, const char *map,
                          const char *randomFloat, const char *trees, cod1ProgramValues_t *out, int bytes);
int G_Cod1AcceptProgramValues(int valueBytes, int treeBytes, int resultBytes);
int G_Cod1ProgramValuesActive(void);
int trap_Cod1ProgramValues(const char *developer, const char *save, const char *map,
                          const char *randomFloat, const char *trees, cod1ProgramValues_t *out, int bytes);

int Cvar_Cod1ProgramControls(const char *developer, const char *save, const char *map,
                             const char *randomFloat, const char *trees);
void G_Cod1AcceptProgramControls(int enabled);
int G_Cod1ProgramControlsActive(void);
int trap_Cod1ProgramControls(const char *developer, const char *save, const char *map,
                             const char *randomFloat, const char *trees);

#endif
