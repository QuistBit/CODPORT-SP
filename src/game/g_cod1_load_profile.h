/* GAME uses the same load profiler and cvar as the engine. */
#ifndef G_COD1_LOAD_PROFILE_H
#define G_COD1_LOAD_PROFILE_H

#define C1LP_ENABLED() (trap_Cvar_VariableIntegerValue( "com_cod1LoadProfile" ) != 0)
#define C1LP_NOW() trap_Milliseconds()
#define C1LP_PRINT G_Printf
#include "../qcommon/cod1_load_profile.h"
#undef C1LP_ENABLED
#undef C1LP_NOW
#undef C1LP_PRINT

#endif
