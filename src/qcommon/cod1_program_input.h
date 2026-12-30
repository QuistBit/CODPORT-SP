/* One native GAME calculation between two ENGINE calls. No Cvar
 * pointer, GAME address or control result outlives that calculation. */
#ifndef COD1_PROGRAM_INPUT_H
#define COD1_PROGRAM_INPUT_H
#include <stdint.h>
#include "cod1_program_controls.h"
#define COD1_PROGRAM_INPUT_API 0x43504303
#define G_COD1_PROGRAM_INPUT 1056
#define G_COD1_PROGRAM_ACCOUNT 1057
enum { C1PI_SINGLE = 1, C1PI_READ = 2 };
typedef struct {
    cod1ProgramValues_t live;
    unsigned order;
} cod1ProgramInput_t;
int Cvar_Cod1ProgramInput(const char *,const char *,const char *,const char *,const char *,
                          cod1ProgramInput_t *,int);
int Cvar_Cod1ProgramAccount(unsigned,unsigned);
int G_Cod1AcceptProgramInput(int,int,int);
void G_Cod1ProgramInputCommit(void);
void G_Cod1ProgramInputBegin(void);
void G_Cod1ProgramInputEnd(void);
void G_Cod1ProgramInputFence(void);
/* Internal to GAME. A number describes exactly one import reply.
 * Zero is never reusable. The normal owner and commit checks still apply. */
uint64_t G_Cod1ProgramInputIdentity(void);
int G_Cod1ProgramInputObserve(uint64_t,cod1ProgramValues_t *);
int G_Cod1ProgramInput(const char *,const char *,const char *,const char *,const char *,
                       cod1ProgramValues_t *);
#endif
