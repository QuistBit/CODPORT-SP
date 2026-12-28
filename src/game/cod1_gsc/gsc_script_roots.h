#ifndef GSC_SCRIPT_ROOTS_H
#define GSC_SCRIPT_ROOTS_H

#include <stdint.h>

/* Original GAME2FE20 order. Fixed loader roots, never replacements for bodies. */
#define GSC_GLOBAL_SCRIPT_ROOT_COUNT 21
static const char*const gsc_global_script_names[GSC_GLOBAL_SCRIPT_ROOT_COUNT]={
 "combat",
 "concealment_crouch",
 "concealment_prone",
 "concealment_stand",
 "cover_crouch",
 "cover_left",
 "cover_prone",
 "cover_right",
 "cover_stand",
 "cover_wide_left",
 "cover_wide_right",
 "death",
 "grenade_return_throw",
 "init",
 "pain",
 "reacquire",
 "run",
 "scripted",
 "stop",
 "grenade_cower",
 "walk"
};

struct GscProgram;
int gsc_program_global_roots_match(const struct GscProgram *,const uint32_t *,unsigned);

#endif
