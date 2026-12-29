/*
===========================================================================

Return to Castle Wolfenstein single player GPL Source Code
Copyright (C) 1999-2010 id Software LLC, a ZeniMax Media company. 

This file is part of the Return to Castle Wolfenstein single player GPL Source Code (RTCW SP Source Code).  

RTCW SP Source Code is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

RTCW SP Source Code is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with RTCW SP Source Code.  If not, see <http://www.gnu.org/licenses/>.

In addition, the RTCW SP Source Code is also subject to certain additional terms. You should have received a copy of these additional terms immediately following the terms and conditions of the GNU General Public License which accompanied the RTCW SP Source Code.  If not, please request a copy in writing from id Software at the address below.

If you have questions concerning this license or the applicable additional terms, you may contact in writing id Software LLC, c/o ZeniMax Media Inc., Suite 120, Rockville, Maryland 20850 USA.

===========================================================================
*/

// cvar.c -- dynamic variable tracking

#include "../game/q_shared.h"
#include "qcommon.h"

cvar_t      *cvar_vars;
cvar_t      *cvar_cheats;
int cvar_modifiedFlags;

#define MAX_CVARS   1024
cvar_t cvar_indexes[MAX_CVARS];
int cvar_numIndexes;

#define FILE_HASH_SIZE      256
static cvar_t*     hashTable[FILE_HASH_SIZE];

cvar_t *Cvar_Set2( const char *var_name, const char *value, qboolean force );

/*
================
return a hash value for the filename
================
*/
static long generateHashValue( const char *fname ) {
	int i;
	long hash;
	char letter;

	if ( !fname ) {
		Com_Error( ERR_DROP, "null name in generateHashValue" );       //gjd
	}
	hash = 0;
	i = 0;
	while ( fname[i] != '\0' ) {
		/* ASCII lower-case names, digits and underscore are already
		 * unchanged by the fold. Use the original locale rule otherwise. */
		letter = fname[i];
		if ((unsigned)(letter - 'a') >= 26u && letter != '_' &&
		    (unsigned)(letter - '0') >= 10u)
			letter = tolower( letter );
		hash += (long)( letter ) * ( i + 119 );
		i++;
	}
	hash &= ( FILE_HASH_SIZE - 1 );
	return hash;
}

/*
============
Cvar_ValidateString
============
*/
static qboolean Cvar_ValidateString( const char *s ) {
	if ( !s ) {
		return qfalse;
	}
	if ( strchr( s, '\\' ) ) {
		return qfalse;
	}
	if ( strchr( s, '\"' ) ) {
		return qfalse;
	}
	if ( strchr( s, ';' ) ) {
		return qfalse;
	}
	return qtrue;
}

/*
============
Cvar_FindRecord
============
*/
/* A spelling is only a way to recompute the bucket. Never retain
 * absence, a value or a chain pointer here. Even on a spelling hit the
 * chain below must be consulted in full, in its current order. */
typedef struct { char name[256]; long hash, pending; } cvarReadHash_t;
/* Keep the serial checks visible to the x86 compiler even with /Ob1.
 * Each control still resolves its own current name, record and live text. */
#if defined(_MSC_VER) && defined(_M_IX86) && !defined(__clang__)
#define CVAR_READ_INLINE __forceinline
#else
#define CVAR_READ_INLINE ID_INLINE
#endif

/* x86 /Ob1 otherwise expands the hot spelling comparisons into byte
 * loops. Use the CRT for identity only. Both inputs are live strings. */
#if defined(_MSC_VER) && defined(_M_IX86) && !defined(__clang__)
#pragma function(strcmp)
#endif
static ID_INLINE int Cvar_IdenticalName( const char *a, const char *b ) {
	return !strcmp( a, b );
}
#if defined(_MSC_VER) && defined(_M_IX86) && !defined(__clang__)
#pragma intrinsic(strcmp)
#endif

static cvar_t *Cvar_FindRecord( const char *var_name, cvarReadHash_t *key ) {
	cvar_t  *var;
	long hash;

	if ( key && key->name[0] && var_name && !strcmp( var_name, key->name ) ) {
		hash = key->hash;
		key = NULL;
	} else {
		hash = generateHashValue( var_name );
	}

	for ( var = hashTable[hash] ; var ; var = var->hashNext ) {
		/* Q_stricmp only folds ASCII letters. A different first
		 * byte outside the case bit cannot match. */
		if ( var->name && (((unsigned char)var_name[0] ^ (unsigned char)var->name[0]) & 0xdfu) ) continue;
		if ( !Q_stricmp( var_name, var->name ) ) {
			return var;
		}
	}

	/* Cold misses should not copy a key or rescan a long name.
	 * A repeated bucket only permits considering a spelling for
	 * admission. It never suffices to reuse the bucket itself. */
	if ( key && key->pending != hash+1 ) {
		/* Do not rescan an ineligible spelling on every other miss
		 * in the same bucket. A different hash rearms admission. */
		if ( key->pending != -(hash+1) ) key->pending = hash+1;
		return NULL;
	}
	if ( key ) {
		key->pending = -(hash+1);
		/* Cache only short names for which generateHashValue never
		 * calls tolower. The caller may reuse a mutable buffer. */
		size_t i;
		for ( i = 0 ; i < sizeof(key->name) ; ++i ) {
			unsigned c = (unsigned char)var_name[i];
			if ( !c ) {
				if ( i ) {
					memcpy( key->name, var_name, i+1 );
					key->hash = hash;
					key->pending = 0;
				}
				break;
			}
			if ( c-'a' >= 26u && c!='_' && c-'0' >= 10u ) break;
		}
	}
	return NULL;
}

static cvar_t *Cvar_FindVar( const char *var_name ) {
	return Cvar_FindRecord( var_name, NULL );
}

/*
============
Cvar_VariableValue
============
*/
float Cvar_VariableValue( const char *var_name ) {
	cvar_t  *var;

	var = Cvar_FindVar( var_name );
	if ( !var ) {
		return 0;
	}
	return var->value;
}


/*
============
Cvar_VariableIntegerValue
============
*/
/* Repeated game syscalls commonly use a literal name. Cache its resolved
 * record, never its value. The caller's name may be mutable or
 * reused at the same address, so confirm its current spelling on every hit. */
typedef struct {
    size_t queryAddress;
    cvar_t *record;
} cvarReadLookup_t;
/* Four independent literal addresses may share a bucket. In particular
 * developer_script and g_cod1GscMoveDelta collide in the actor game DLL.
 * Cache only the record lookup; validate spelling and read the live value
 * every time. Existing creation/restart invalidation clears whole buckets. */
typedef struct { cvarReadLookup_t ways[4]; unsigned next; } cvarReadBucket_t;
static cvarReadBucket_t cvarReadLookups[256];
/* Kept separate so ordinary hits and whole-table invalidation keep their
 * previous working set. A key never depends on registration lifetime. */
static cvarReadHash_t cvarReadHashes[16];
static unsigned cvarOpenProgramOrder;

static CVAR_READ_INLINE cvar_t *Cvar_QueryRecord( const char *var_name, int program ) {
 cvar_t *var;unsigned i;size_t address=(size_t)var_name;
 unsigned index=((address>>2)^(address>>10))&255;
 cvarReadBucket_t *bucket=&cvarReadLookups[index];
 cvarReadLookup_t *entry;
 if(cvarOpenProgramOrder)cvarOpenProgramOrder=0;
 for(i=0;i<4;i++){
  entry=bucket->ways+i;
  if(entry->record && entry->queryAddress==address && (program ? Cvar_IdenticalName(var_name,entry->record->name) : !strcmp(var_name,entry->record->name)))
   return entry->record;
 }
 var=Cvar_FindRecord(var_name,cvarReadHashes+(index&15));
 /* A failed query must still advance the original replacement order. */
 entry=bucket->ways+(bucket->next++&3);
 entry->queryAddress=address;entry->record=var;
 return var;
}

static cvar_t *Cvar_FindReadVar( const char *var_name ) {
	return Cvar_QueryRecord( var_name, 0 );
}

int Cvar_VariableIntegerValue( const char *var_name ) {
 cvar_t *var = Cvar_FindReadVar( var_name );
 return var ? var->integer : 0;
}

/*
============
Cvar_VariableString
============
*/
char *Cvar_VariableString( const char *var_name ) {
	cvar_t *var;

	var = Cvar_FindVar( var_name );
	if ( !var ) {
		return "";
	}
	return var->string;
}


/*
============
Cvar_VariableStringBuffer
============
*/
void Cvar_VariableStringBuffer( const char *var_name, char *buffer, int bufsize ) {
	cvar_t *var;

	var = Cvar_FindReadVar( var_name );
	if ( !var ) {
		*buffer = 0;
	} else {
		/* GAME reads short live settings into large buffers on every VM
		 * ownership check. Q_strncpyz zero-fills all remaining bytes.
		 * Keep that behavior, including the final terminator, without
		 * asking strncpy to pad the tail one byte at a time. */
		if ( var->string && bufsize >= 64 ) {
			int length = 0;
			while ( length < 32 && var->string[length] ) {
				++length;
			}
			if ( length < 32 ) {
				if ( length ) {
					memmove( buffer, var->string, length );
				}
				memset( buffer + length, 0, bufsize - length );
				return;
			}
		}
		Q_strncpyz( buffer, var->string, bufsize );
	}
}

/* The five inputs have the same limits and order as the string traps in
 * GscNativeProgramCurrent. Compare the effective bytes through the first
 * terminator or the truncation boundary. Cvar_FindReadVar revalidates the
 * record and reads its current string. No setting value survives this call.
 * No update, callback, script or other GAME code can run inside this read. */
#include "cod1_program_controls.h"
static CVAR_READ_INLINE int Cvar_ProgramTextMatches(const char *name, const char *expected, int capacity, int *integer, cvar_t **selected) {
    cvar_t *cv;
    const char *s;
    int i;
    if (!expected) return 0;
    cv = Cvar_QueryRecord(name, 1);
    if (selected) *selected = cv;
    if (integer) *integer = cv ? cv->integer : 0;
    if (!cv) return !expected[0];
    s = cv->string;
    if (!s) return 0;
    for (i = 0; i < capacity - 1; ++i) {
        if (s[i] != expected[i]) return 0;
        if (!s[i]) return 1;
    }
    return !expected[i];
}
#undef CVAR_READ_INLINE
static int Cvar_Cod1ProgramControlRead(const char *developer, const char *save, const char *map,
                                       const char *randomFloat, const char *trees, cod1ProgramValues_t *out,
                                       const char *const **spelling, cvar_t **selected) {
    static const char *const names[5] = {
        "developer_script", "savegame_loading", "mapname",
        "g_cod1GscFloat32RandomFloat", "g_cod1GscDeclarationTrees"
    };
    cod1ProgramValues_t value={0};
    if (!Cvar_ProgramTextMatches(names[0], developer, MAX_CVAR_VALUE_STRING, out ? &value.developer : NULL, selected ? selected+0 : NULL) ||
        !Cvar_ProgramTextMatches(names[1], save, MAX_CVAR_VALUE_STRING, out ? &value.save : NULL, selected ? selected+1 : NULL) ||
        !Cvar_ProgramTextMatches(names[2], map, MAX_CVAR_VALUE_STRING, NULL, selected ? selected+2 : NULL) ||
        !Cvar_ProgramTextMatches(names[3], randomFloat, MAX_CVAR_VALUE_STRING, NULL, selected ? selected+3 : NULL) ||
        !Cvar_ProgramTextMatches(names[4], trees, COD1_PROGRAM_CONTROLS_TREES, NULL, selected ? selected+4 : NULL)) return 0;
    if (out) {
        value.bytes = sizeof(value);
        memcpy(out, &value, sizeof(value));
    }
    if (spelling) *spelling = names;
    return 1;
}
int Cvar_Cod1ProgramValues(const char *developer, const char *save, const char *map,
                          const char *randomFloat, const char *trees, cod1ProgramValues_t *out, int bytes) {
    if (!out || bytes != sizeof(*out)) return -1;
    return Cvar_Cod1ProgramControlRead(developer, save, map, randomFloat, trees, out, NULL, NULL);
}
int Cvar_Cod1ProgramControls(const char *developer, const char *save, const char *map,
                             const char *randomFloat, const char *trees) {
    return Cvar_Cod1ProgramControlRead(developer, save, map, randomFloat, trees, NULL, NULL, NULL);
}

#include "cod1_program_input.h"

/* A read normally changes the four-way replacement order on a miss.
 * A synchronous group must leave exactly those same cache bytes at the
 * next ENGINE boundary, even when the next caller reuses a spelling or
 * an address. The only possible change we combine is repeated writes of
 * one identical empty entry to its own bucket, with a warm spelling.
 * Every other shape still reads the real engine once per consumer. */
static struct {
    unsigned serial, next, index;
    size_t address;
} cvarProgramOrder;

static unsigned Cvar_ProgramBucket(const char *name) {
    size_t address=(size_t)name;
    return ((address>>2)^(address>>10))&255;
}

static int Cvar_ProgramInputOrder(const char *const *names,cvar_t *const *selected,unsigned *order) {
    int empty = -1;
    unsigned n, index = 0;
    for(n=0;n<5;n++){
        const unsigned k=Cvar_ProgramBucket(names[n]);
        const cvarReadBucket_t *bucket=cvarReadLookups+k;
        const cvarReadLookup_t *last;
        unsigned i;
        for(i=0;i<4;i++){
            const cvarReadLookup_t *way=bucket->ways+i;
            if(way->record && way->queryAddress==(size_t)names[n] &&
               way->record->name && Cvar_IdenticalName(names[n],way->record->name))break;
        }
        /* A later miss in this batch can evict an earlier hit. A
         * second record may now match the same name and address,
         * including an old name restored through a retained cvar_t.
         * Require the first hit in the final bucket to be the exact
         * record consumed at its turn, including a real NULL miss. */
        if(i<4){
            if(bucket->ways[i].record!=selected[n])return C1PI_SINGLE;
            continue;
        }
        if(selected[n])return C1PI_SINGLE;
        last=bucket->ways+((bucket->next-1u)&3u);
        if(empty>=0 || last->record || last->queryAddress!=(size_t)names[n] ||
           strcmp(names[n],cvarReadHashes[k&15].name))return C1PI_SINGLE;
        empty=(int)n;index=k;
    }
    if(empty<0)return C1PI_READ;
    for(n=0;n<5;n++)if((int)n!=empty && Cvar_ProgramBucket(names[n])==index)
        return C1PI_SINGLE;
    if(cvarProgramOrder.serial==~0u)return C1PI_SINGLE;
    cvarProgramOrder.index=index;
    cvarProgramOrder.next=cvarReadLookups[index].next;
    cvarProgramOrder.address=(size_t)names[empty];
    *order=cvarOpenProgramOrder=++cvarProgramOrder.serial;
    return C1PI_READ;
}

int Cvar_Cod1ProgramInput(const char *developer,const char *save,const char *map,
                          const char *randomFloat,const char *trees,cod1ProgramInput_t *out,int bytes) {
    const char *const *names;
    cod1ProgramInput_t reply={0};
    cvar_t *selected[5];
    int result;
    cvarOpenProgramOrder=0;
    if(!out || bytes!=sizeof(*out))return -1;
    if(!Cvar_Cod1ProgramControlRead(developer,save,map,randomFloat,trees,&reply.live,&names,selected))return 0;
    result=Cvar_ProgramInputOrder(names,selected,&reply.order);
    memcpy(out,&reply,sizeof(reply));
    return result;
}

int Cvar_Cod1ProgramAccount(unsigned order,unsigned uses) {
    cvarReadBucket_t *bucket;
    unsigned i;
    if(!order || order!=cvarOpenProgramOrder)return 0;
    cvarOpenProgramOrder=0;
    bucket=cvarReadLookups+cvarProgramOrder.index;
    if(bucket->next!=cvarProgramOrder.next)return 0;
    for(i=0;i<4 && i<uses;i++){
        cvarReadLookup_t *way=bucket->ways+((bucket->next+i)&3u);
        way->queryAddress=cvarProgramOrder.address;
        way->record=NULL;
    }
    bucket->next+=uses;
    return 1;
}



/*
============
Cvar_CommandCompletion
============
*/
void    Cvar_CommandCompletion( void ( *callback )(const char *s) ) {
	cvar_t      *cvar;

	for ( cvar = cvar_vars ; cvar ; cvar = cvar->next ) {
		callback( cvar->name );
	}
}


/*
============
Cvar_Get

If the variable already exists, the value will not be set unless CVAR_ROM
The flags will be or'ed in if the variable exists.
============
*/
cvar_t *Cvar_Get( const char *var_name, const char *var_value, int flags ) {
	cvarOpenProgramOrder = 0;
	cvar_t  *var;
	long hash;

	if ( !var_name || !var_value ) {
		Com_Error( ERR_FATAL, "Cvar_Get: NULL parameter" );
	}

	if ( !Cvar_ValidateString( var_name ) ) {
		Com_Printf( "invalid cvar name string: %s\n", var_name );
		var_name = "BADNAME";
	}

#if 0       // FIXME: values with backslash happen
	if ( !Cvar_ValidateString( var_value ) ) {
		Com_Printf( "invalid cvar value string: %s\n", var_value );
		var_value = "BADVALUE";
	}
#endif

	var = Cvar_FindVar( var_name );
	if ( var ) {
		// if the C code is now specifying a variable that the user already
		// set a value for, take the new value as the reset value
		if ( ( var->flags & CVAR_USER_CREATED ) && !( flags & CVAR_USER_CREATED )
			 && var_value[0] ) {
			var->flags &= ~CVAR_USER_CREATED;
			Z_Free( var->resetString );
			var->resetString = CopyString( var_value );

			// ZOID--needs to be set so that cvars the game sets as
			// SERVERINFO get sent to clients
			cvar_modifiedFlags |= flags;
		}

		var->flags |= flags;
		// only allow one non-empty reset string without a warning
		if ( !var->resetString[0] ) {
			// we don't have a reset string yet
			Z_Free( var->resetString );
			var->resetString = CopyString( var_value );
		} else if ( var_value[0] && strcmp( var->resetString, var_value ) ) {
			Com_DPrintf( "Warning: cvar \"%s\" given initial values: \"%s\" and \"%s\"\n",
						 var_name, var->resetString, var_value );
		}
		// if we have a latched string, take that value now
		if ( var->latchedString ) {
			char *s;

			s = var->latchedString;
			var->latchedString = NULL;  // otherwise cvar_set2 would free it
			Cvar_Set2( var_name, s, qtrue );
			Z_Free( s );
		}

// use a CVAR_SET for rom sets, get won't override
#if 0
		// CVAR_ROM always overrides
		if ( flags & CVAR_ROM ) {
			Cvar_Set2( var_name, var_value, qtrue );
		}
#endif
		return var;
	}

	//
	// allocate a new cvar
	//
	if ( cvar_numIndexes >= MAX_CVARS ) {
		Com_Error( ERR_FATAL, "MAX_CVARS" );
	}
	var = &cvar_indexes[cvar_numIndexes];
	cvar_numIndexes++;
	var->name = CopyString( var_name );
	var->string = CopyString( var_value );
	var->modified = qtrue;
	var->modificationCount = 1;
	var->value = atof( var->string );
	var->integer = atoi( var->string );
	var->resetString = CopyString( var_value );

	// link the variable in
	var->next = cvar_vars;
	cvar_vars = var;

	var->flags = flags;

	hash = generateHashValue( var_name );
	var->hashNext = hashTable[hash];
	hashTable[hash] = var;
	memset( cvarReadLookups, 0, sizeof(cvarReadLookups) );

	return var;
}

/*
============
Cvar_Set2
============
*/
cvar_t *Cvar_Set2( const char *var_name, const char *value, qboolean force ) {
	cvarOpenProgramOrder = 0;
	cvar_t  *var;

	Com_DPrintf( "Cvar_Set2: %s %s\n", var_name, value );

	if ( !Cvar_ValidateString( var_name ) ) {
		Com_Printf( "invalid cvar name string: %s\n", var_name );
		var_name = "BADNAME";
	}

#if 0   // FIXME
	if ( value && !Cvar_ValidateString( value ) ) {
		Com_Printf( "invalid cvar value string: %s\n", value );
		var_value = "BADVALUE";
	}
#endif

	var = Cvar_FindVar( var_name );
	if ( !var ) {
		if ( !value ) {
			return NULL;
		}
		// create it
		if ( !force ) {
			return Cvar_Get( var_name, value, CVAR_USER_CREATED );
		} else {
			return Cvar_Get( var_name, value, 0 );
		}
	}

	if ( !value ) {
		value = var->resetString;
	}

	if ( !strcmp( value,var->string ) ) {
		return var;
	}
	// note what types of cvars have been modified (userinfo, archive, serverinfo, systeminfo)
	cvar_modifiedFlags |= var->flags;

	if ( !force ) {
		if ( var->flags & CVAR_ROM ) {
			Com_Printf( "%s is read only.\n", var_name );
			return var;
		}

		if ( var->flags & CVAR_INIT ) {
			Com_Printf( "%s is write protected.\n", var_name );
			return var;
		}

		if ( var->flags & CVAR_LATCH ) {
			if ( var->latchedString ) {
				if ( strcmp( value, var->latchedString ) == 0 ) {
					return var;
				}
				Z_Free( var->latchedString );
			} else
			{
				if ( strcmp( value, var->string ) == 0 ) {
					return var;
				}
			}

			Com_Printf( "%s will be changed upon restarting.\n", var_name );
			var->latchedString = CopyString( value );
			var->modified = qtrue;
			var->modificationCount++;
			return var;
		}

		if ( ( var->flags & CVAR_CHEAT ) && !cvar_cheats->integer ) {
			Com_Printf( "%s is cheat protected.\n", var_name );
			return var;
		}

	} else
	{
		if ( var->latchedString ) {
			Z_Free( var->latchedString );
			var->latchedString = NULL;
		}
	}

	if ( !strcmp( value, var->string ) ) {
		return var;     // not changed

	}
	var->modified = qtrue;
	var->modificationCount++;

	Z_Free( var->string );   // free the old value string

	var->string = CopyString( value );
	var->value = atof( var->string );
	var->integer = atoi( var->string );

	return var;
}

/*
============
Cvar_Set
============
*/
void Cvar_Set( const char *var_name, const char *value ) {
	Cvar_Set2( var_name, value, qtrue );
}

/*
============
Cvar_SetLatched
============
*/
void Cvar_SetLatched( const char *var_name, const char *value ) {
	Cvar_Set2( var_name, value, qfalse );
}

/*
============
Cvar_SetValue
============
*/
void Cvar_SetValue( const char *var_name, float value ) {
	char val[32];

	if ( value == (int)value ) {
		Com_sprintf( val, sizeof( val ), "%i",(int)value );
	} else {
		Com_sprintf( val, sizeof( val ), "%f",value );
	}
	Cvar_Set( var_name, val );
}


/*
============
Cvar_Reset
============
*/
void Cvar_Reset( const char *var_name ) {
	Cvar_Set2( var_name, NULL, qfalse );
}


/*
============
Cvar_SetCheatState

Any testing variables will be reset to the safe values
============
*/
void Cvar_SetCheatState( void ) {
	cvar_t  *var;

	// set all default vars to the safe value
	for ( var = cvar_vars ; var ; var = var->next ) {
		if ( var->flags & CVAR_CHEAT ) {
			if ( strcmp( var->resetString,var->string ) ) {
				Cvar_Set( var->name, var->resetString );
			}
		}
	}
}

/*
============
Cvar_Command

Handles variable inspection and changing from the console
============
*/
qboolean Cvar_Command( void ) {
	cvar_t          *v;

	// check variables
	v = Cvar_FindVar( Cmd_Argv( 0 ) );
	if ( !v ) {
		return qfalse;
	}

	// perform a variable print or set
	if ( Cmd_Argc() == 1 ) {
		Com_Printf( "\"%s\" is:\"%s" S_COLOR_WHITE "\" default:\"%s" S_COLOR_WHITE "\"\n", v->name, v->string, v->resetString );
		if ( v->latchedString ) {
			Com_Printf( "latched: \"%s\"\n", v->latchedString );
		}
		return qtrue;
	}

	// set the value if forcing isn't required
	Cvar_Set2( v->name, Cmd_Argv( 1 ), qfalse );
	return qtrue;
}


/*
============
Cvar_Toggle_f

Toggles a cvar for easy single key binding
============
*/
void Cvar_Toggle_f( void ) {
	int v;

	if ( Cmd_Argc() != 2 ) {
		Com_Printf( "usage: toggle <variable>\n" );
		return;
	}

	v = Cvar_VariableValue( Cmd_Argv( 1 ) );
	v = !v;

	Cvar_Set2( Cmd_Argv( 1 ), va( "%i", v ), qfalse );
}

/*
============
Cvar_Set_f

Allows setting and defining of arbitrary cvars from console, even if they
weren't declared in C code.
============
*/
void Cvar_Set_f( void ) {
	int i, c, l, len;
	char combined[MAX_STRING_TOKENS];

	c = Cmd_Argc();
	if ( c < 3 ) {
		Com_Printf( "usage: set <variable> <value>\n" );
		return;
	}

	combined[0] = 0;
	l = 0;
	for ( i = 2 ; i < c ; i++ ) {
		len = strlen( Cmd_Argv( i ) + 1 );
		if ( l + len >= MAX_STRING_TOKENS - 2 ) {
			break;
		}
		strcat( combined, Cmd_Argv( i ) );
		if ( i != c - 1 ) {
			strcat( combined, " " );
		}
		l += len;
	}
	Cvar_Set2( Cmd_Argv( 1 ), combined, qfalse );
}

/*
============
Cvar_SetU_f

As Cvar_Set, but also flags it as userinfo
============
*/
/* CoD menu compatibility: copy a value through the normal protected setter.
 * Do not execute/reparse the value as console text (provider names contain spaces).
 * A missing source is an error, not an instruction to erase the destination. */
static void Cvar_SetFromCvar_f( void ) {
	cvar_t *source;
	if ( Cmd_Argc() != 3 ) {
		Com_Printf( "usage: setfromcvar <destination> <source>\n" );
		return;
	}
	source = Cvar_FindVar( Cmd_Argv( 2 ) );
	if ( !source ) {
		Com_Printf( "setfromcvar: source %s does not exist\n", Cmd_Argv( 2 ) );
		return;
	}
	Cvar_Set2( Cmd_Argv( 1 ), source->string, qfalse );
}

void Cvar_SetU_f( void ) {
	cvar_t  *v;

	if ( Cmd_Argc() != 3 ) {
		Com_Printf( "usage: setu <variable> <value>\n" );
		return;
	}
	Cvar_Set_f();
	v = Cvar_FindVar( Cmd_Argv( 1 ) );
	if ( !v ) {
		return;
	}
	v->flags |= CVAR_USERINFO;
}

/*
============
Cvar_SetS_f

As Cvar_Set, but also flags it as userinfo
============
*/
void Cvar_SetS_f( void ) {
	cvar_t  *v;

	if ( Cmd_Argc() != 3 ) {
		Com_Printf( "usage: sets <variable> <value>\n" );
		return;
	}
	Cvar_Set_f();
	v = Cvar_FindVar( Cmd_Argv( 1 ) );
	if ( !v ) {
		return;
	}
	v->flags |= CVAR_SERVERINFO;
}

/*
============
Cvar_SetA_f

As Cvar_Set, but also flags it as archived
============
*/
void Cvar_SetA_f( void ) {
	cvar_t  *v;

	if ( Cmd_Argc() != 3 ) {
		Com_Printf( "usage: seta <variable> <value>\n" );
		return;
	}
	Cvar_Set_f();
	v = Cvar_FindVar( Cmd_Argv( 1 ) );
	if ( !v ) {
		return;
	}
	v->flags |= CVAR_ARCHIVE;
}

/*
============
Cvar_Reset_f
============
*/
void Cvar_Reset_f( void ) {
	if ( Cmd_Argc() != 2 ) {
		Com_Printf( "usage: reset <variable>\n" );
		return;
	}
	Cvar_Reset( Cmd_Argv( 1 ) );
}

/*
============
Cvar_WriteVariables

Appends lines containing "set variable value" for all variables
with the archive flag set to qtrue.
============
*/
void Cvar_WriteVariables( fileHandle_t f ) {
	cvar_t  *var;
	char buffer[1024];

	for ( var = cvar_vars ; var ; var = var->next ) {
		if ( Q_stricmp( var->name, "cl_cdkey" ) == 0 ) {
			continue;
		}
		if ( var->flags & CVAR_ARCHIVE ) {
			// write the latched value, even if it hasn't taken effect yet
			if ( var->latchedString ) {
				Com_sprintf( buffer, sizeof( buffer ), "seta %s \"%s\"\n", var->name, var->latchedString );
			} else {
				Com_sprintf( buffer, sizeof( buffer ), "seta %s \"%s\"\n", var->name, var->string );
			}
			FS_Printf( f, "%s", buffer );
		}
	}
}

/*
============
Cvar_List_f
============
*/
void Cvar_List_f( void ) {
	cvar_t  *var;
	int i;
	char    *match;

	if ( Cmd_Argc() > 1 ) {
		match = Cmd_Argv( 1 );
	} else {
		match = NULL;
	}

	i = 0;
	for ( var = cvar_vars ; var ; var = var->next, i++ )
	{
		if ( match && !Com_Filter( match, var->name, qfalse ) ) {
			continue;
		}

		if ( var->flags & CVAR_SERVERINFO ) {
			Com_Printf( "S" );
		} else {
			Com_Printf( " " );
		}
		if ( var->flags & CVAR_USERINFO ) {
			Com_Printf( "U" );
		} else {
			Com_Printf( " " );
		}
		if ( var->flags & CVAR_ROM ) {
			Com_Printf( "R" );
		} else {
			Com_Printf( " " );
		}
		if ( var->flags & CVAR_INIT ) {
			Com_Printf( "I" );
		} else {
			Com_Printf( " " );
		}
		if ( var->flags & CVAR_ARCHIVE ) {
			Com_Printf( "A" );
		} else {
			Com_Printf( " " );
		}
		if ( var->flags & CVAR_LATCH ) {
			Com_Printf( "L" );
		} else {
			Com_Printf( " " );
		}
		if ( var->flags & CVAR_CHEAT ) {
			Com_Printf( "C" );
		} else {
			Com_Printf( " " );
		}

		Com_Printf( " %s \"%s\"\n", var->name, var->string );
	}

	Com_Printf( "\n%i total cvars\n", i );
	Com_Printf( "%i cvar indexes\n", cvar_numIndexes );
}

/*
============
Cvar_Restart_f

Resets all cvars to their hardcoded values
============
*/
void Cvar_Restart_f( void ) {
	cvarOpenProgramOrder = 0;
	cvar_t  *var;
	cvar_t  **prev;

	prev = &cvar_vars;
	while ( 1 ) {
		var = *prev;
		if ( !var ) {
			break;
		}

		// don't mess with rom values, or some inter-module
		// communication will get broken (com_cl_running, etc)
		if ( var->flags & ( CVAR_ROM | CVAR_INIT | CVAR_NORESTART ) ) {
			prev = &var->next;
			continue;
		}

		// throw out any variables the user created
		if ( var->flags & CVAR_USER_CREATED ) {
			cvar_t **link = &hashTable[generateHashValue( var->name )];
			while ( *link && *link != var ) {
				link = &(*link)->hashNext;
			}
			if ( *link == var ) {
				*link = var->hashNext;
			}
			memset( cvarReadLookups, 0, sizeof(cvarReadLookups) );
			*prev = var->next;
			if ( var->name ) {
				Z_Free( var->name );
			}
			if ( var->string ) {
				Z_Free( var->string );
			}
			if ( var->latchedString ) {
				Z_Free( var->latchedString );
			}
			if ( var->resetString ) {
				Z_Free( var->resetString );
			}
			// clear the var completely, since we
			// can't remove the index from the list
			memset( var, 0, sizeof( *var ) );
			continue;
		}

		Cvar_Set( var->name, var->resetString );

		prev = &var->next;
	}
}



/*
=====================
Cvar_InfoString
=====================
*/
char    *Cvar_InfoString( int bit ) {
	static char info[MAX_INFO_STRING];
	cvar_t  *var;

	info[0] = 0;

	for ( var = cvar_vars ; var ; var = var->next ) {
		if ( var->flags & bit ) {
			Info_SetValueForKey( info, var->name, var->string );
		}
	}
	return info;
}

/*
=====================
Cvar_InfoString_Big

  handles large info strings ( CS_SYSTEMINFO )
=====================
*/
char    *Cvar_InfoString_Big( int bit ) {
	static char info[BIG_INFO_STRING];
	cvar_t  *var;

	info[0] = 0;

	for ( var = cvar_vars ; var ; var = var->next ) {
		if ( var->flags & bit ) {
			Info_SetValueForKey_Big( info, var->name, var->string );
		}
	}
	return info;
}



/*
=====================
Cvar_InfoStringBuffer
=====================
*/
void Cvar_InfoStringBuffer( int bit, char* buff, int buffsize ) {
	Q_strncpyz( buff,Cvar_InfoString( bit ),buffsize );
}

/*
=====================
Cvar_Register

basically a slightly modified Cvar_Get for the interpreted modules
=====================
*/
void    Cvar_Register( vmCvar_t *vmCvar, const char *varName, const char *defaultValue, int flags ) {
	cvar_t  *cv;

	cv = Cvar_Get( varName, defaultValue, flags );
	if ( !vmCvar ) {
		return;
	}
	vmCvar->handle = cv - cvar_indexes;
	vmCvar->modificationCount = -1;
	Cvar_Update( vmCvar );
}


/*
=====================
Cvar_Update

updates an interpreted modules' version of a cvar
=====================
*/
void    Cvar_Update( vmCvar_t *vmCvar ) {
	cvar_t  *cv = NULL; // bk001129
	assert( vmCvar ); // bk

	if ( (unsigned)vmCvar->handle >= cvar_numIndexes ) {
		Com_Error( ERR_DROP, "Cvar_Update: handle out of range" );
	}

	cv = cvar_indexes + vmCvar->handle;

	if ( cv->modificationCount == vmCvar->modificationCount ) {
		return;
	}
	if ( !cv->string ) {
		return;     // variable might have been cleared by a cvar_restart
	}
	vmCvar->modificationCount = cv->modificationCount;
	// bk001129 - mismatches.
	if ( strlen( cv->string ) + 1 > MAX_CVAR_VALUE_STRING ) {
		Com_Error( ERR_DROP, "Cvar_Update: src %s length %d exceeds MAX_CVAR_VALUE_STRING",
				   cv->string,
				   strlen( cv->string ),
				   sizeof( vmCvar->string ) );
	}
	// bk001212 - Q_strncpyz guarantees zero padding and dest[MAX_CVAR_VALUE_STRING-1]==0
	// bk001129 - paranoia. Never trust the destination string.
	// bk001129 - beware, sizeof(char*) is always 4 (for cv->string).
	//            sizeof(vmCvar->string) always MAX_CVAR_VALUE_STRING
	//Q_strncpyz( vmCvar->string, cv->string, sizeof( vmCvar->string ) ); // id
	Q_strncpyz( vmCvar->string, cv->string,  MAX_CVAR_VALUE_STRING );

	vmCvar->value = cv->value;
	vmCvar->integer = cv->integer;
}


/*
============
Cvar_Init

Reads in all archived cvars
============
*/
void Cvar_Init( void ) {
	cvar_cheats = Cvar_Get( "sv_cheats", "0", CVAR_ROM | CVAR_SYSTEMINFO );

	Cmd_AddCommand( "toggle", Cvar_Toggle_f );
	Cmd_AddCommand( "set", Cvar_Set_f );
	Cmd_AddCommand( "setfromcvar", Cvar_SetFromCvar_f );
	Cmd_AddCommand( "sets", Cvar_SetS_f );
	Cmd_AddCommand( "setu", Cvar_SetU_f );
	Cmd_AddCommand( "seta", Cvar_SetA_f );
	Cmd_AddCommand( "reset", Cvar_Reset_f );
	Cmd_AddCommand( "cvarlist", Cvar_List_f );
	Cmd_AddCommand( "cvar_restart", Cvar_Restart_f );
}
