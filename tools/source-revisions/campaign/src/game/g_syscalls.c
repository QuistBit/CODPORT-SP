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

// Copyright (C) 1999-2000 Id Software, Inc.
//
#include "g_local.h"
#include "../qcommon/cod1_program_controls.h"
#include "../qcommon/cod1_program_input.h"
#include "../qcommon/cod1_capsule_read.h"
#include "../qcommon/cod1_registration_read.h"
#include "../qcommon/cod1_sound_catalog.h"
#include "../qcommon/cod1_shared_dobj.h"
#include "../qcommon/cod1_model_configstring_r50.h"

// this file is only included when building a dll
// g_syscalls.asm is included instead when building a qvm

static int ( QDECL * syscall )( int arg, ... ) = ( int ( QDECL * )( int, ... ) ) - 1;

#if defined( __MACOS__ )
#pragma export on
#endif
static int cod1ProgramControls;
static int cod1ProgramValues;
#if defined(COD1_PROGRAM_INPUT_API)
/* Only the sealed campaign declaration asks for this input. GAME has no
 * ENGINE Cvar pointer. All other imports fence the input before handing
 * control back to the engine, even if they can enter a nested VM. */
static struct {
    int accepted,open,ready;
    unsigned uses,nested,version;
    uint64_t identity;
    cod1ProgramInput_t packet;
    char expected[5][COD1_PROGRAM_CONTROLS_TREES];
} cod1ProgramInput;
/* No reset, rebind, DLL gateway reset or map change can resurrect
 * a packet. Saturation permanently selects exact public string checks. */
static uint64_t cod1ProgramInputSequence;

static void G_Cod1ResetProgramInput(void) {
    cod1ProgramInput.accepted=cod1ProgramInput.open=cod1ProgramInput.ready=0;
    cod1ProgramInput.uses=cod1ProgramInput.nested=0;
    ++cod1ProgramInput.version;
}

void G_Cod1ProgramInputFence(void) {
    unsigned order=cod1ProgramInput.packet.order, uses=cod1ProgramInput.uses;
    if(!cod1ProgramInput.ready)return;
    cod1ProgramInput.ready=0;
    cod1ProgramInput.uses=0;
    if(order && syscall(G_COD1_PROGRAM_ACCOUNT,order,uses)!=1)G_Cod1ResetProgramInput();
}

void G_Cod1ProgramInputEnd(void) {
    cod1ProgramInput.open=0;
    G_Cod1ProgramInputFence();
    ++cod1ProgramInput.version;
}
void G_Cod1ProgramInputBegin(void) {
    G_Cod1ProgramInputEnd();
    cod1ProgramInput.open=cod1ProgramInput.accepted&&G_Cod1ProgramValuesActive()&&!cod1ProgramInput.nested;
}
int G_Cod1AcceptProgramInput(int width,int trees,int bytes) {
    G_Cod1ResetProgramInput();
    cod1ProgramInput.accepted=G_Cod1ProgramValuesActive() && width==MAX_CVAR_VALUE_STRING &&
        trees==COD1_PROGRAM_CONTROLS_TREES && bytes==sizeof(cod1ProgramInput_t);
    return cod1ProgramInput.accepted ? COD1_PROGRAM_INPUT_API : -1;
}

/* Neither pointer identity nor the presence of a prior owner proves
 * that the public arguments still have the same spellings. Only copy
 * the effective prefix including its terminator after a full match. */
static int G_Cod1InputText(int capture,const char *a,const char *b,const char *c,
                           const char *d,const char *e){
    const char *args[5]={a,b,c,d,e};
    unsigned i,j;
    for(i=0;i<5;i++){
        unsigned limit=i==4?COD1_PROGRAM_CONTROLS_TREES:MAX_CVAR_VALUE_STRING;
        char *entry=cod1ProgramInput.expected[i];
        if(!args[i])return 0;
        for(j=0;j<limit;j++){
            char byte=args[i][j];
            if(capture)entry[j]=byte;
            else if(entry[j]!=byte)return 0;
            if(!byte)break;
        }
        if(j==limit)return 0;
    }
    return 1;
}
void G_Cod1ProgramInputCommit(void){
    if(cod1ProgramInput.ready==1)cod1ProgramInput.ready=2;
}
uint64_t G_Cod1ProgramInputIdentity(void){
    return cod1ProgramInput.open&&!cod1ProgramInput.nested&&cod1ProgramInput.ready?
           cod1ProgramInput.identity:0;
}
static int G_Cod1ProgramInputUse(cod1ProgramValues_t *out){
    ++cod1ProgramInput.uses;
    *out=cod1ProgramInput.packet.live;
    return 1;
}
int G_Cod1ProgramInputObserve(uint64_t identity,cod1ProgramValues_t *out){
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
    (void)identity;(void)out;
#else
    if(identity && identity==G_Cod1ProgramInputIdentity() && out &&
       cod1ProgramInput.ready==2 && cod1ProgramInput.uses!=~0u){
        return G_Cod1ProgramInputUse(out);
    }
#endif
    return 0;
}
int G_Cod1ProgramInput(const char *developer,const char *save,const char *map,
                       const char *randomFloat,const char *trees,cod1ProgramValues_t *out) {
    unsigned version;
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
    int verify=0;
    cod1ProgramValues_t observed={0};
#endif
    cod1ProgramInput_t packet={0};
    int result;
    if(!cod1ProgramInput.open || cod1ProgramInput.nested || !out)return -1;
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
    if(cod1ProgramInput.ready==2 && cod1ProgramInput.uses!=~0u &&
       G_Cod1InputText(0,developer,save,map,randomFloat,trees)){
        /* Retire the last read and perform the full original comparison.
         * The genuine resolver advances its own lookup state this time. */
        observed=cod1ProgramInput.packet.live;
        verify=1;
    }
#else
    if(cod1ProgramInput.ready==2 && cod1ProgramInput.uses!=~0u &&
       G_Cod1InputText(0,developer,save,map,randomFloat,trees))return G_Cod1ProgramInputUse(out);
#endif
    G_Cod1ProgramInputFence();
    if(!cod1ProgramInput.open)return -1;
    version=cod1ProgramInput.version;
    result=syscall(G_COD1_PROGRAM_INPUT,developer,save,map,randomFloat,trees,&packet,sizeof(packet));
#if defined(COD1_VERIFY_PROGRAM_INPUT) && COD1_VERIFY_PROGRAM_INPUT
    if(verify && (result!=C1PI_READ || observed.bytes!=packet.live.bytes ||
       observed.save!=packet.live.save || observed.developer!=packet.live.developer)){
        G_Cod1ResetProgramInput();
        trap_Error("campaign program input disagrees with fresh ENGINE controls");
        return 0;
    }
#endif
    if(result<0){G_Cod1ResetProgramInput();return -1;}
    if((result!=C1PI_SINGLE && result!=C1PI_READ) || packet.live.bytes!=sizeof(packet.live) ||
       version!=cod1ProgramInput.version || !cod1ProgramInput.open)return 0;
    if(result==C1PI_READ){
        cod1ProgramInput.packet=packet;
        cod1ProgramInput.identity=0;
        cod1ProgramInput.ready=1;
        if(!G_Cod1InputText(1,developer,save,map,randomFloat,trees)){
            G_Cod1ProgramInputFence();return 0;
        }
        if(cod1ProgramInputSequence!=UINT64_MAX)cod1ProgramInput.identity=++cod1ProgramInputSequence;
    }
    *out=packet.live;
    return 1;
}
#endif
static int cod1ModelReads,cod1CapsuleReads;
static int cod1AliasCatalogActive;
static int cod1RegistrationReads,cod1DropRegistrationReads;
void dllEntry( int ( QDECL *syscallptr )( int arg,... ) ) {
#if defined( __MACOS__ )
#pragma export off
#endif
#if defined(COD1_PROGRAM_INPUT_API)
    G_Cod1ResetProgramInput();
#endif
	cod1ProgramControls = 0;
	cod1ProgramValues = 0;
	cod1ModelReads = cod1CapsuleReads = 0;
	cod1AliasCatalogActive = 0;
	cod1RegistrationReads = cod1DropRegistrationReads = 0;
	syscall = syscallptr;
}

/* A module loaded by an older engine never issues the new syscall. */
void G_Cod1AcceptProgramControls(int enabled) {
#if defined(COD1_PROGRAM_INPUT_API)
    G_Cod1ResetProgramInput();
#endif
    cod1ProgramControls = enabled == 1;
    cod1ProgramValues = 0;
}
int G_Cod1ProgramControlsActive(void) {
    return cod1ProgramControls;
}
int trap_Cod1ProgramControls(const char *developer, const char *save, const char *map,
                             const char *randomFloat, const char *trees) {
    if (!cod1ProgramControls) return -1;
#if defined(COD1_PROGRAM_INPUT_API)
    G_Cod1ProgramInputFence();
#endif
    return syscall(G_COD1_PROGRAM_CONTROLS, developer, save, map, randomFloat, trees);
}

int G_Cod1AcceptProgramValues(int valueBytes, int treeBytes, int resultBytes) {
#if defined(COD1_PROGRAM_INPUT_API)
    G_Cod1ResetProgramInput();
#endif
    cod1ProgramValues = cod1ProgramControls && valueBytes == MAX_CVAR_VALUE_STRING &&
        treeBytes == COD1_PROGRAM_CONTROLS_TREES && resultBytes == sizeof(cod1ProgramValues_t);
    return cod1ProgramValues ? COD1_PROGRAM_VALUES_API : -1;
}
int G_Cod1ProgramValuesActive(void) {
    return cod1ProgramControls && cod1ProgramValues;
}
int trap_Cod1ProgramValues(const char *developer, const char *save, const char *map,
                          const char *randomFloat, const char *trees, cod1ProgramValues_t *out, int bytes) {
    if (!G_Cod1ProgramValuesActive() || !out || bytes != sizeof(*out)) return -1;
#if defined(COD1_PROGRAM_INPUT_API)
    G_Cod1ProgramInputFence();
#endif
    return syscall(G_COD1_PROGRAM_VALUES, developer, save, map, randomFloat, trees, out, bytes);
}

int PASSFLOAT( float x ) {
	float floatTemp;
	floatTemp = x;
	return *(int *)&floatTemp;
}

#if defined(COD1_PROGRAM_INPUT_API)
static ID_INLINE void G_Cod1ProgramImportBegin(void){
    if(cod1ProgramInput.open || cod1ProgramInput.nested){
        /* A direct nested trap also invalidates a read still in flight. */
        ++cod1ProgramInput.version;
        ++cod1ProgramInput.nested;
        if(cod1ProgramInput.ready)G_Cod1ProgramInputFence();
    }
}
static ID_INLINE int G_Cod1ProgramImportEnd(int result){
    if(cod1ProgramInput.nested)--cod1ProgramInput.nested;
    return result;
}
/* Do not keep an input across *any* other ENGINE service. Nested game
 * entries disarm the outer read. Parenthesizing syscall keeps the actual
 * QDECL varargs call, including its original argument layout. */
#define syscall(...) (G_Cod1ProgramImportBegin(),G_Cod1ProgramImportEnd((syscall)(__VA_ARGS__)))
#endif


void    trap_Printf( const char *fmt ) {
	syscall( G_PRINT, fmt );
}

void    trap_Error( const char *fmt ) {
	syscall( G_ERROR, fmt );
}

void    trap_Endgame( void ) {
	syscall( G_ENDGAME );
}

int     trap_Milliseconds( void ) {
	return syscall( G_MILLISECONDS );
}
int     trap_Argc( void ) {
	return syscall( G_ARGC );
}

void    trap_Argv( int n, char *buffer, int bufferLength ) {
	syscall( G_ARGV, n, buffer, bufferLength );
}

int     trap_FS_FOpenFile( const char *qpath, fileHandle_t *f, fsMode_t mode ) {
	return syscall( G_FS_FOPEN_FILE, qpath, f, mode );
}

int trap_FS_ReadCount( void *buffer, int len, fileHandle_t f ) {
 return syscall( G_FS_READ, buffer, len, f );
}

void    trap_FS_Read( void *buffer, int len, fileHandle_t f ) {
	syscall( G_FS_READ, buffer, len, f );
}

int     trap_FS_Write( const void *buffer, int len, fileHandle_t f ) {
	return syscall( G_FS_WRITE, buffer, len, f );
}

int     trap_FS_Rename( const char *from, const char *to ) {
	return syscall( G_FS_RENAME, from, to );
}

void    trap_FS_FCloseFile( fileHandle_t f ) {
	syscall( G_FS_FCLOSE_FILE, f );
}

void    trap_FS_CopyFile( char *from, char *to ) {  //DAJ
	syscall( G_FS_COPY_FILE, from, to );
}

int trap_FS_GetFileList(  const char *path, const char *extension, char *listbuf, int bufsize ) {
	return syscall( G_FS_GETFILELIST, path, extension, listbuf, bufsize );
}

void    trap_SendConsoleCommand( int exec_when, const char *text ) {
	syscall( G_SEND_CONSOLE_COMMAND, exec_when, text );
}

void    trap_Cvar_Register( vmCvar_t *cvar, const char *var_name, const char *value, int flags ) {
	syscall( G_CVAR_REGISTER, cvar, var_name, value, flags );
}

void    trap_Cvar_Update( vmCvar_t *cvar ) {
	syscall( G_CVAR_UPDATE, cvar );
}

void trap_Cvar_Set( const char *var_name, const char *value ) {
	syscall( G_CVAR_SET, var_name, value );
}

int trap_Cvar_VariableIntegerValue( const char *var_name ) {
	return syscall( G_CVAR_VARIABLE_INTEGER_VALUE, var_name );
}

void trap_Cvar_VariableStringBuffer( const char *var_name, char *buffer, int bufsize ) {
	syscall( G_CVAR_VARIABLE_STRING_BUFFER, var_name, buffer, bufsize );
}


void trap_LocateGameData( gentity_t *gEnts, int numGEntities, int sizeofGEntity_t,
						  playerState_t *clients, int sizeofGClient ) {
	syscall( G_LOCATE_GAME_DATA, gEnts, numGEntities, sizeofGEntity_t, clients, sizeofGClient );
}

void trap_DropClient( int clientNum, const char *reason ) {
	syscall( G_DROP_CLIENT, clientNum, reason );
}

void trap_SendServerCommand( int clientNum, const char *text ) {
	syscall( G_SEND_SERVER_COMMAND, clientNum, text );
}

qboolean trap_Cod1TrySendServerCommand( int clientNum, const char *text ) {
	return syscall( G_COD1_TRY_SEND_SERVER_COMMAND, clientNum, text ) ? qtrue : qfalse;
}

float trap_Cod1CvarValue( const char *name ) {
	union { int i; float f; } result;
	result.i = syscall( G_COD1_CVAR_VALUE, name );
	return result.f;
}

qboolean trap_Cod1LocalizedAcquire(char*out,int cap){return syscall(G_COD1_LOCALIZED_ACQUIRE,out,cap)?qtrue:qfalse;}
qboolean trap_Cod1LocalizedRelease(const char*owner){return syscall(G_COD1_LOCALIZED_RELEASE,owner)?qtrue:qfalse;}
qboolean trap_Cod1LocalizedStartup(const cod1LocalizedStartup_t*q){return syscall(G_COD1_LOCALIZED_STARTUP,q)?qtrue:qfalse;}
int trap_Cod1EntityParseRewind(void){return (int)syscall(G_COD1_ENTITY_PARSE_REWIND);}
int trap_Cod1NavigationResource(const cod1NavigationRequest_t*q,cod1NavigationResource_t*out,void*buffer,uint32_t capacity){return (int)syscall(G_COD1_NAVIGATION_RESOURCE,q,out,buffer,capacity);}

qboolean trap_Cod1TrySetLocalizedConfigstring( int index, const char *text, const char *expected, const char *owner ) {
	return syscall( G_COD1_TRY_SET_LOCALIZED_CONFIGSTRING, index, text, expected, owner ) ? qtrue : qfalse;
}

qboolean trap_Cod1TrySetHudMarker( const char *value, const char *expected ) {
	return syscall( G_COD1_TRY_SET_HUD_MARKER, value, expected ) ? qtrue : qfalse;
}

qboolean trap_Cod1KeyBindingQuery( cod1KeyBindingQuery_t *query ) {
	uint64_t pointer = (uint64_t)(uintptr_t)query;
	return syscall( G_COD1_KEYBINDING_QUERY, (int)(uint32_t)pointer, (int)(uint32_t)(pointer >> 32) ) ? qtrue : qfalse;
}

void trap_SetConfigstring( int num, const char *string ) {
	syscall( G_SET_CONFIGSTRING, num, string );
}

int G_Cod1AcceptCapsuleReads(int version,int queryBytes,int resultBytes) {
    cod1CapsuleReads=version==COD1_SPATIAL_VERSION &&
        queryBytes==sizeof(cod1SpatialTraceQuery_t) && resultBytes==sizeof(trace_t);
    return cod1CapsuleReads ? COD1_CAPSULE_READ_API : -1;
}
int G_Cod1CapsuleReadsActive(void) {
    /* The world replay can read the current weapon model names. */
    return cod1CapsuleReads && cod1ModelReads;
}
int trap_Cod1NavigationCapsule(const cod1SpatialTraceQuery_t *query,trace_t *result) {
    if(!G_Cod1CapsuleReadsActive())return COD1_SPATIAL_UNAVAILABLE;
    return syscall(G_COD1_NAVIGATION_CAPSULE,query,result);
}

int G_Cod1AcceptAliasCatalog(int marker, int tables, int waves) {
    cod1AliasCatalogActive = marker == G_COD1_ALIAS_TABLES &&
        tables == sizeof(cod1AliasCatalog_t) && waves == sizeof(cod1AliasWaves_t);
    return cod1AliasCatalogActive ? COD1_SOUND_CATALOG_API : -1;
}
int G_Cod1AliasCatalogActive(void) {
    return cod1AliasCatalogActive;
}
int trap_Cod1AliasTables(cod1AliasCatalog_t *out, int bytes) {
    if (!cod1AliasCatalogActive || !out || bytes != sizeof(*out)) return 0;
    return syscall(G_COD1_ALIAS_TABLES, out, bytes) == 1;
}
int trap_Cod1AliasWaves(const cod1AliasWaves_t *in, int bytes) {
    if (!cod1AliasCatalogActive || !in || bytes != sizeof(*in)) return 0;
    return syscall(G_COD1_ALIAS_WAVES, in, bytes) == 1;
}

int G_Cod1AcceptRegistrationReads(int marker, int version, int bytes) {
    cod1RegistrationReads = marker == CS_COD1_ITEM_PRECACHE &&
        version == COD1_MODEL_RESOURCE_REFERENCE_VERSION &&
        bytes == sizeof(cod1ModelResourceReference_t);
    if (!cod1RegistrationReads) cod1DropRegistrationReads = 0;
    return cod1RegistrationReads ? COD1_REGISTRATION_READ_API : -1;
}
int G_Cod1RegistrationReadsActive(void) {
    return cod1RegistrationReads && G_Cod1ModelReadsActive();
}

int G_Cod1AcceptDropRegistrationReads(int version,int bytes,int width) {
    cod1DropRegistrationReads = G_Cod1RegistrationReadsActive() &&
        version == COD1_MODEL_RESOURCE_REFERENCE_VERSION &&
        bytes == sizeof(cod1ModelResourceReference_t) && width == MAX_STRING_CHARS;
    return cod1DropRegistrationReads ? COD1_DROP_REGISTRATION_API : -1;
}

int G_Cod1DropRegistrationReadsActive(void) {
    return cod1DropRegistrationReads && G_Cod1RegistrationReadsActive();
}

int G_Cod1AcceptModelReads(int base, int count, int width) {
    cod1ModelReads = base == CS_MODELS && count == MAX_MODELS && width == MAX_QPATH;
    if (!cod1ModelReads) cod1DropRegistrationReads = 0;
    return cod1ModelReads ? COD1_MODEL_READ_API : -1;
}

int G_Cod1ModelReadsActive(void) {
    return cod1ModelReads;
}

void trap_GetConfigstring( int num, char *buffer, int bufferSize ) {
	syscall( G_GET_CONFIGSTRING, num, buffer, bufferSize );
}

int trap_Cod1FindModelConfigstringR50(const char *name){
	return syscall(G_COD1_FIND_MODEL_CONFIGSTRING_R50,name);
}

void trap_GetUserinfo( int num, char *buffer, int bufferSize ) {
	syscall( G_GET_USERINFO, num, buffer, bufferSize );
}

void trap_SetUserinfo( int num, const char *buffer ) {
	syscall( G_SET_USERINFO, num, buffer );
}

void trap_GetServerinfo( char *buffer, int bufferSize ) {
	syscall( G_GET_SERVERINFO, buffer, bufferSize );
}

/* BSP59_BRUSH_BIND_DIAG_R1: error-path evidence only. The server still
 * receives the unchanged pointer and retains its SV_SetBrushModel guard.
 * G_Printf has a legacy 1024-byte buffer: keep each text chunk bounded.
 * field is always a constant literal supplied below, never a format string.
 */
static void G_Cod1BrushBindTraceText( const char *field, int pair, const char *text ) {
	int offset, length;

	if ( !text ) {
		G_Printf( "CoD1 brush bind text: field=%s pair=%d value=<NULL>\n", field, pair );
		return;
	}
	length = (int)strlen( text );
	if ( !length ) {
		G_Printf( "CoD1 brush bind text: field=%s pair=%d length=0 value=\"\"\n", field, pair );
		return;
	}
	for ( offset = 0; offset < length; offset += 384 ) {
		G_Printf( "CoD1 brush bind text: field=%s pair=%d offset=%d length=%d value=\"%.*s\"\n",
			field, pair, offset, length, 384, text + offset );
	}
}

static void G_Cod1BrushBindTraceNull( const gentity_t *ent ) {
	char mapname[MAX_QPATH];
	int i;

	memset( mapname, 0, sizeof(mapname) );
	trap_Cvar_VariableStringBuffer( "mapname", mapname, sizeof(mapname) );
	mapname[sizeof(mapname) - 1] = '\0';
	G_Printf( "CoD1 BSP59_BRUSH_BIND_DIAG_R1: argument=NULL map=%.63s entity=%d spawning=%d rawPairs=%d\n",
		mapname, ent ? ent->s.number : -1, level.spawning, level.numSpawnVars );
	if ( ent ) {
		G_Printf( "CoD1 brush bind entity: inuse=%d type=%d flags=%d origin=(%.9g %.9g %.9g) angles=(%.9g %.9g %.9g)\n",
			ent->inuse, ent->s.eType, ent->spawnflags,
			ent->s.origin[0], ent->s.origin[1], ent->s.origin[2],
			ent->s.angles[0], ent->s.angles[1], ent->s.angles[2] );
		G_Cod1BrushBindTraceText( "classname", -1, ent->classname );
		G_Cod1BrushBindTraceText( "entity-model", -1, ent->model );
		G_Cod1BrushBindTraceText( "entity-model2", -1, ent->model2 );
		G_Cod1BrushBindTraceText( "targetname", -1, ent->targetname );
		G_Cod1BrushBindTraceText( "target", -1, ent->target );
		G_Cod1BrushBindTraceText( "scriptName", -1, ent->scriptName );
	}
	/* These are the active spawn context, not necessarily the same object:
	 * a spawn callback may itself create and bind a child entity. Do not dump
	 * stale spawnVars during runtime/save restoration or index past bounds.
	 */
	if ( level.spawning && level.numSpawnVars >= 0 && level.numSpawnVars <= MAX_SPAWN_VARS ) {
		G_Printf( "CoD1 brush bind source: active-spawnVars; caller-context-only\n" );
		for ( i = 0; i < level.numSpawnVars; ++i ) {
			G_Cod1BrushBindTraceText( "spawn-key", i, level.spawnVars[i][0] );
			G_Cod1BrushBindTraceText( "spawn-value", i, level.spawnVars[i][1] );
		}
	} else {
		G_Printf( "CoD1 brush bind source: inactive-or-invalid-count; no raw pairs read\n" );
	}
	G_Printf( "CoD1 brush bind diagnostic end: forwarding unchanged NULL to server; no entity skipped\n" );
}

void trap_SetBrushModel( gentity_t *ent, const char *name ) {
	if ( !name && G_Cod1MapEntities() ) {
		G_Cod1BrushBindTraceNull( ent );
	}
	syscall( G_SET_BRUSH_MODEL, ent, name );
}

void trap_Trace( trace_t *results, const vec3_t start, const vec3_t mins, const vec3_t maxs, const vec3_t end, int passEntityNum, int contentmask ) {
	syscall( G_TRACE, results, start, mins, maxs, end, passEntityNum, contentmask );
}

/* Private port extension; engine and game DLL must be rebuilt together. */
void trap_TraceUseEntity(trace_t *results, const vec3_t start, const vec3_t end, int entityNum) {
	syscall(G_TRACE_USE_ENTITY, results, start, end, entityNum);
}

/* R103 private native-only imports. Request pointers are decoded by VMA in
 * the paired engine; original contents/flags remain typed request data. */
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *query, trace_t *results) {
	return syscall(G_COD1_SPATIAL_CAPSULE_TRACE, query, results);
}

int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *query, trace_t *results) {
 return syscall(G_COD1_SPATIAL_BOX_TRACE, query, results);
}

int trap_Cod1SpatialPointTrace(const cod1SpatialTraceQuery_t *query, trace_t *results) {
	return syscall(G_COD1_SPATIAL_POINT_TRACE, query, results);
}

int trap_Cod1SpatialArea(const cod1SpatialAreaQuery_t *query, int *slots, int capacity, int *count) {
	return syscall(G_COD1_SPATIAL_AREA, query, slots, capacity, count);
}

int trap_Cod1SpatialSight(const cod1SpatialSightQuery_t *query, int *blocked) {
	return syscall(G_COD1_SPATIAL_SIGHT, query, blocked);
}

int trap_Cod1SpatialActorLink(const cod1SpatialActorLink_t *request) {
	return syscall(G_COD1_SPATIAL_ACTOR_LINK, request);
}

int trap_Cod1SpatialActorUnlink(const cod1SpatialActorUnlink_t *request) {
	return syscall(G_COD1_SPATIAL_ACTOR_UNLINK, request);
}

int trap_Cod1PathSight(const cod1PathSightQuery_t*q,int*out){return syscall(G_COD1_PATH_SIGHT,q,out);}
int trap_Cod1PathWorldSight(const cod1SpatialTraceQuery_t*q,int*out){return syscall(G_COD1_PATH_WORLD_SIGHT,q,out);}
int trap_Cod1InlineBrushModel(int model){return syscall(G_COD1_INLINE_BRUSH_MODEL,model);}

int trap_Cod1SpatialPointSight(const cod1SpatialTraceQuery_t *query, int previous, int *result) {
	return syscall(G_COD1_SPATIAL_POINT_SIGHT, query, previous, result);
}
int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t *query, int *blocked) {
    return syscall(G_COD1_SPATIAL_BOX_SIGHT, query, blocked);
}
int trap_Cod1SpatialActorContents(const cod1SpatialActorContents_t *request) {
	return syscall(G_COD1_SPATIAL_ACTOR_CONTENTS, request);
}

int trap_Cod1SpatialSceneReset(const cod1SpatialSceneReset_t *request) {
	return syscall(G_COD1_SPATIAL_SCENE_RESET, request);
}

int trap_C1SP_Put(const c1spObject_t *object, const c1spRow_t *rows) {
    return syscall(G_C1SP_PUT, object, rows);
}

int trap_Cod1DObjTree(const cod1TreeSelect_t *request, cod1TreeResult_t *out) {
    return syscall(G_COD1_DOBJ_TREE, request, out);
}

int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t *in,cod1ScriptTagResult_t *out) {
    return syscall(G_COD1_DOBJ_SCRIPT_TAG,in,out);
}

int trap_Cod1DObjPlayback(const cod1PlayRequest_t *input,const cod1PlayLayout_t *layout,
                          cod1PlayResult_t *out,cod1PlayBatch_t *batch) {
    return syscall(G_COD1_DOBJ_PLAYBACK,input,layout,out,batch);
}

int trap_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *request, cod1ScriptModelResult_t *out) {
    return syscall(G_COD1_DOBJ_SCRIPT_MODEL, request, out);
}

int trap_Cod1DObjBuild(const cod1DObjBuild_t *request, cod1DObjSummary_t *out) {
	return syscall(G_COD1_DOBJ_BUILD, request, out);
}

int trap_Cod1DObjFree(const cod1DObjFree_t *request) {
	return syscall(G_COD1_DOBJ_FREE, request);
}

int trap_Cod1DObjSceneReset(const cod1DObjSceneReset_t *request) {
	return syscall(G_COD1_DOBJ_SCENE_RESET, request);
}

static int cod1LocationImportSupport;
void G_Cod1LocationImportSupport(int supported) {
    cod1LocationImportSupport=supported;
}
int G_Cod1LocationImportReady(void) {
    return cod1LocationImportSupport;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t *request,cod1LocationTraceResult_t *result) {
    if (!cod1LocationImportSupport)
        return COD1_SPATIAL_UNAVAILABLE;
    return syscall(G_COD1_LOCATION_TRACE,request,result);
}

int trap_Cod1LocationPoint(const cod1LocationPointRequest_t *request,uint32_t *contents) {
    if (!cod1LocationImportSupport)
        return COD1_SPATIAL_UNAVAILABLE;
    return syscall(G_COD1_LOCATION_POINT,request,contents);
}

int trap_Cod1DObjPhysicalPose(const cod1DObjPoseRequest_t *borrowed,
    const cod1DObjPoseRequest_t *snapshot,const float (*rows)[16]) {
    return syscall(G_COD1_DOBJ_PHYSICAL_POSE,borrowed,snapshot,rows);
}

int trap_Cod1DObjQuery(const cod1DObjQuery_t *request, cod1DObjQueryResult_t *out) {
	return syscall(G_COD1_DOBJ_QUERY, request, out);
}

void trap_TraceCapsule( trace_t *results, const vec3_t start, const vec3_t mins, const vec3_t maxs, const vec3_t end, int passEntityNum, int contentmask ) {
	syscall( G_TRACECAPSULE, results, start, mins, maxs, end, passEntityNum, contentmask );
}

int trap_PointContents( const vec3_t point, int passEntityNum ) {
	return syscall( G_POINT_CONTENTS, point, passEntityNum );
}


qboolean trap_InPVS( const vec3_t p1, const vec3_t p2 ) {
	return syscall( G_IN_PVS, p1, p2 );
}

qboolean trap_InPVSIgnorePortals( const vec3_t p1, const vec3_t p2 ) {
	return syscall( G_IN_PVS_IGNORE_PORTALS, p1, p2 );
}

void trap_AdjustAreaPortalState( gentity_t *ent, qboolean open ) {
	syscall( G_ADJUST_AREA_PORTAL_STATE, ent, open );
}

qboolean trap_AreasConnected( int area1, int area2 ) {
	return syscall( G_AREAS_CONNECTED, area1, area2 );
}

void trap_LinkEntity( gentity_t *ent ) {
	syscall( G_LINKENTITY, ent );
}

void trap_UnlinkEntity( gentity_t *ent ) {
	syscall( G_UNLINKENTITY, ent );
}


int trap_EntitiesInBox( const vec3_t mins, const vec3_t maxs, int *list, int maxcount ) {
	return syscall( G_ENTITIES_IN_BOX, mins, maxs, list, maxcount );
}

qboolean trap_EntityContact( const vec3_t mins, const vec3_t maxs, const gentity_t *ent ) {
	return syscall( G_ENTITY_CONTACT, mins, maxs, ent );
}

qboolean trap_EntityContactCapsule( const vec3_t mins, const vec3_t maxs, const gentity_t *ent ) {
	return syscall( G_ENTITY_CONTACTCAPSULE, mins, maxs, ent );
}

int trap_BotAllocateClient( void ) {
	return syscall( G_BOT_ALLOCATE_CLIENT );
}

void trap_BotFreeClient( int clientNum ) {
	syscall( G_BOT_FREE_CLIENT, clientNum );
}

void trap_GetUsercmd( int clientNum, usercmd_t *cmd ) {
	syscall( G_GET_USERCMD, clientNum, cmd );
}

qboolean trap_GetEntityToken( char *buffer, int bufferSize ) {
	return syscall( G_GET_ENTITY_TOKEN, buffer, bufferSize );
}

int trap_DebugPolygonCreate( int color, int numPoints, vec3_t *points ) {
	return syscall( G_DEBUG_POLYGON_CREATE, color, numPoints, points );
}

void trap_DebugPolygonDelete( int id ) {
	syscall( G_DEBUG_POLYGON_DELETE, id );
}

int trap_RealTime( qtime_t *qtime ) {
	return syscall( G_REAL_TIME, qtime );
}

void trap_SnapVector( float *v ) {
	syscall( G_SNAPVECTOR, v );
	return;
}

qboolean trap_GetTag( int clientNum, char *tagName, orientation_t *or ) {
	return syscall( G_GETTAG, clientNum, tagName, or );
}

// BotLib traps start here
int trap_BotLibSetup( void ) {
	return syscall( BOTLIB_SETUP );
}

int trap_BotLibShutdown( void ) {
	return syscall( BOTLIB_SHUTDOWN );
}

int trap_BotLibVarSet( char *var_name, char *value ) {
	return syscall( BOTLIB_LIBVAR_SET, var_name, value );
}

int trap_BotLibVarGet( char *var_name, char *value, int size ) {
	return syscall( BOTLIB_LIBVAR_GET, var_name, value, size );
}

int trap_BotLibDefine( char *string ) {
	return syscall( BOTLIB_PC_ADD_GLOBAL_DEFINE, string );
}

int trap_BotLibStartFrame( float time ) {
	return syscall( BOTLIB_START_FRAME, PASSFLOAT( time ) );
}

int trap_BotLibLoadMap( const char *mapname ) {
	return syscall( BOTLIB_LOAD_MAP, mapname );
}

int trap_BotLibUpdateEntity( int ent, void /* struct bot_updateentity_s */ *bue ) {
	return syscall( BOTLIB_UPDATENTITY, ent, bue );
}

int trap_BotLibTest( int parm0, char *parm1, vec3_t parm2, vec3_t parm3 ) {
	return syscall( BOTLIB_TEST, parm0, parm1, parm2, parm3 );
}

int trap_BotGetSnapshotEntity( int clientNum, int sequence ) {
	return syscall( BOTLIB_GET_SNAPSHOT_ENTITY, clientNum, sequence );
}

int trap_BotGetServerCommand( int clientNum, char *message, int size ) {
	return syscall( BOTLIB_GET_CONSOLE_MESSAGE, clientNum, message, size );
}

void trap_BotUserCommand( int clientNum, usercmd_t *ucmd ) {
	syscall( BOTLIB_USER_COMMAND, clientNum, ucmd );
}

void trap_AAS_EntityInfo( int entnum, void /* struct aas_entityinfo_s */ *info ) {
	syscall( BOTLIB_AAS_ENTITY_INFO, entnum, info );
}

int trap_AAS_Initialized( void ) {
	return syscall( BOTLIB_AAS_INITIALIZED );
}

void trap_AAS_PresenceTypeBoundingBox( int presencetype, vec3_t mins, vec3_t maxs ) {
	syscall( BOTLIB_AAS_PRESENCE_TYPE_BOUNDING_BOX, presencetype, mins, maxs );
}

float trap_AAS_Time( void ) {
	int temp;
	temp = syscall( BOTLIB_AAS_TIME );
	return ( *(float*)&temp );
}

// Ridah, multiple AAS files
void trap_AAS_SetCurrentWorld( int index ) {
	syscall( BOTLIB_AAS_SETCURRENTWORLD, index );
}
// done.

int trap_AAS_PointAreaNum( vec3_t point ) {
	return syscall( BOTLIB_AAS_POINT_AREA_NUM, point );
}

int trap_AAS_TraceAreas( vec3_t start, vec3_t end, int *areas, vec3_t *points, int maxareas ) {
	return syscall( BOTLIB_AAS_TRACE_AREAS, start, end, areas, points, maxareas );
}

int trap_AAS_PointContents( vec3_t point ) {
	return syscall( BOTLIB_AAS_POINT_CONTENTS, point );
}

int trap_AAS_NextBSPEntity( int ent ) {
	return syscall( BOTLIB_AAS_NEXT_BSP_ENTITY, ent );
}

int trap_AAS_ValueForBSPEpairKey( int ent, char *key, char *value, int size ) {
	return syscall( BOTLIB_AAS_VALUE_FOR_BSP_EPAIR_KEY, ent, key, value, size );
}

int trap_AAS_VectorForBSPEpairKey( int ent, char *key, vec3_t v ) {
	return syscall( BOTLIB_AAS_VECTOR_FOR_BSP_EPAIR_KEY, ent, key, v );
}

int trap_AAS_FloatForBSPEpairKey( int ent, char *key, float *value ) {
	return syscall( BOTLIB_AAS_FLOAT_FOR_BSP_EPAIR_KEY, ent, key, value );
}

int trap_AAS_IntForBSPEpairKey( int ent, char *key, int *value ) {
	return syscall( BOTLIB_AAS_INT_FOR_BSP_EPAIR_KEY, ent, key, value );
}

int trap_AAS_AreaReachability( int areanum ) {
	return syscall( BOTLIB_AAS_AREA_REACHABILITY, areanum );
}

int trap_AAS_AreaTravelTimeToGoalArea( int areanum, vec3_t origin, int goalareanum, int travelflags ) {
	return syscall( BOTLIB_AAS_AREA_TRAVEL_TIME_TO_GOAL_AREA, areanum, origin, goalareanum, travelflags );
}

int trap_AAS_Swimming( vec3_t origin ) {
	return syscall( BOTLIB_AAS_SWIMMING, origin );
}

int trap_AAS_PredictClientMovement( void /* struct aas_clientmove_s */ *move, int entnum, vec3_t origin, int presencetype, int onground, vec3_t velocity, vec3_t cmdmove, int cmdframes, int maxframes, float frametime, int stopevent, int stopareanum, int visualize ) {
	return syscall( BOTLIB_AAS_PREDICT_CLIENT_MOVEMENT, move, entnum, origin, presencetype, onground, velocity, cmdmove, cmdframes, maxframes, PASSFLOAT( frametime ), stopevent, stopareanum, visualize );
}

// Ridah, route-tables
void trap_AAS_RT_ShowRoute( vec3_t srcpos, int srcnum, int destnum ) {
	syscall( BOTLIB_AAS_RT_SHOWROUTE, srcpos, srcnum, destnum );
}

qboolean trap_AAS_RT_GetHidePos( vec3_t srcpos, int srcnum, int srcarea, vec3_t destpos, int destnum, int destarea, vec3_t returnPos ) {
	return syscall( BOTLIB_AAS_RT_GETHIDEPOS, srcpos, srcnum, srcarea, destpos, destnum, destarea, returnPos );
}

int trap_AAS_FindAttackSpotWithinRange( int srcnum, int rangenum, int enemynum, float rangedist, int travelflags, float *outpos ) {
	return syscall( BOTLIB_AAS_FINDATTACKSPOTWITHINRANGE, srcnum, rangenum, enemynum, PASSFLOAT( rangedist ), travelflags, outpos );
}

qboolean trap_AAS_GetRouteFirstVisPos( vec3_t srcpos, vec3_t destpos, int travelflags, vec3_t retpos ) {
	return syscall( BOTLIB_AAS_GETROUTEFIRSTVISPOS, srcpos, destpos, travelflags, retpos );
}

void trap_AAS_SetAASBlockingEntity( vec3_t absmin, vec3_t absmax, qboolean blocking ) {
	syscall( BOTLIB_AAS_SETAASBLOCKINGENTITY, absmin, absmax, blocking );
}
// done.

void trap_EA_Say( int client, char *str ) {
	syscall( BOTLIB_EA_SAY, client, str );
}

void trap_EA_SayTeam( int client, char *str ) {
	syscall( BOTLIB_EA_SAY_TEAM, client, str );
}

void trap_EA_UseItem( int client, char *it ) {
	syscall( BOTLIB_EA_USE_ITEM, client, it );
}

void trap_EA_DropItem( int client, char *it ) {
	syscall( BOTLIB_EA_DROP_ITEM, client, it );
}

void trap_EA_UseInv( int client, char *inv ) {
	syscall( BOTLIB_EA_USE_INV, client, inv );
}

void trap_EA_DropInv( int client, char *inv ) {
	syscall( BOTLIB_EA_DROP_INV, client, inv );
}

void trap_EA_Gesture( int client ) {
	syscall( BOTLIB_EA_GESTURE, client );
}

void trap_EA_Command( int client, char *command ) {
	syscall( BOTLIB_EA_COMMAND, client, command );
}

void trap_EA_SelectWeapon( int client, int weapon ) {
	syscall( BOTLIB_EA_SELECT_WEAPON, client, weapon );
}

void trap_EA_Talk( int client ) {
	syscall( BOTLIB_EA_TALK, client );
}

void trap_EA_Attack( int client ) {
	syscall( BOTLIB_EA_ATTACK, client );
}

void trap_EA_Reload( int client ) {
	syscall( BOTLIB_EA_RELOAD, client );
}

void trap_EA_Use( int client ) {
	syscall( BOTLIB_EA_USE, client );
}

void trap_EA_Respawn( int client ) {
	syscall( BOTLIB_EA_RESPAWN, client );
}

void trap_EA_Jump( int client ) {
	syscall( BOTLIB_EA_JUMP, client );
}

void trap_EA_DelayedJump( int client ) {
	syscall( BOTLIB_EA_DELAYED_JUMP, client );
}

void trap_EA_Crouch( int client ) {
	syscall( BOTLIB_EA_CROUCH, client );
}

void trap_EA_MoveUp( int client ) {
	syscall( BOTLIB_EA_MOVE_UP, client );
}

void trap_EA_MoveDown( int client ) {
	syscall( BOTLIB_EA_MOVE_DOWN, client );
}

void trap_EA_MoveForward( int client ) {
	syscall( BOTLIB_EA_MOVE_FORWARD, client );
}

void trap_EA_MoveBack( int client ) {
	syscall( BOTLIB_EA_MOVE_BACK, client );
}

void trap_EA_MoveLeft( int client ) {
	syscall( BOTLIB_EA_MOVE_LEFT, client );
}

void trap_EA_MoveRight( int client ) {
	syscall( BOTLIB_EA_MOVE_RIGHT, client );
}

void trap_EA_Move( int client, vec3_t dir, float speed ) {
	syscall( BOTLIB_EA_MOVE, client, dir, PASSFLOAT( speed ) );
}

void trap_EA_View( int client, vec3_t viewangles ) {
	syscall( BOTLIB_EA_VIEW, client, viewangles );
}

void trap_EA_EndRegular( int client, float thinktime ) {
	syscall( BOTLIB_EA_END_REGULAR, client, PASSFLOAT( thinktime ) );
}

void trap_EA_GetInput( int client, float thinktime, void /* struct bot_input_s */ *input ) {
	syscall( BOTLIB_EA_GET_INPUT, client, PASSFLOAT( thinktime ), input );
}

void trap_EA_ResetInput( int client, void *init ) {
	syscall( BOTLIB_EA_RESET_INPUT, client, init );
}

int trap_BotLoadCharacter( char *charfile, int skill ) {
	return syscall( BOTLIB_AI_LOAD_CHARACTER, charfile, skill );
}

void trap_BotFreeCharacter( int character ) {
	syscall( BOTLIB_AI_FREE_CHARACTER, character );
}

float trap_Characteristic_Float( int character, int index ) {
	int temp;
	temp = syscall( BOTLIB_AI_CHARACTERISTIC_FLOAT, character, index );
	return ( *(float*)&temp );
}

float trap_Characteristic_BFloat( int character, int index, float min, float max ) {
	int temp;
	temp = syscall( BOTLIB_AI_CHARACTERISTIC_BFLOAT, character, index, PASSFLOAT( min ), PASSFLOAT( max ) );
	return ( *(float*)&temp );
}

int trap_Characteristic_Integer( int character, int index ) {
	return syscall( BOTLIB_AI_CHARACTERISTIC_INTEGER, character, index );
}

int trap_Characteristic_BInteger( int character, int index, int min, int max ) {
	return syscall( BOTLIB_AI_CHARACTERISTIC_BINTEGER, character, index, min, max );
}

void trap_Characteristic_String( int character, int index, char *buf, int size ) {
	syscall( BOTLIB_AI_CHARACTERISTIC_STRING, character, index, buf, size );
}

int trap_BotAllocChatState( void ) {
	return syscall( BOTLIB_AI_ALLOC_CHAT_STATE );
}

void trap_BotFreeChatState( int handle ) {
	syscall( BOTLIB_AI_FREE_CHAT_STATE, handle );
}

void trap_BotQueueConsoleMessage( int chatstate, int type, char *message ) {
	syscall( BOTLIB_AI_QUEUE_CONSOLE_MESSAGE, chatstate, type, message );
}

void trap_BotRemoveConsoleMessage( int chatstate, int handle ) {
	syscall( BOTLIB_AI_REMOVE_CONSOLE_MESSAGE, chatstate, handle );
}

int trap_BotNextConsoleMessage( int chatstate, void /* struct bot_consolemessage_s */ *cm ) {
	return syscall( BOTLIB_AI_NEXT_CONSOLE_MESSAGE, chatstate, cm );
}

int trap_BotNumConsoleMessages( int chatstate ) {
	return syscall( BOTLIB_AI_NUM_CONSOLE_MESSAGE, chatstate );
}

void trap_BotInitialChat( int chatstate, char *type, int mcontext, char *var0, char *var1, char *var2, char *var3, char *var4, char *var5, char *var6, char *var7 ) {
	syscall( BOTLIB_AI_INITIAL_CHAT, chatstate, type, mcontext, var0, var1, var2, var3, var4, var5, var6, var7 );
}

int trap_BotNumInitialChats( int chatstate, char *type ) {
	return syscall( BOTLIB_AI_NUM_INITIAL_CHATS, chatstate, type );
}

int trap_BotReplyChat( int chatstate, char *message, int mcontext, int vcontext, char *var0, char *var1, char *var2, char *var3, char *var4, char *var5, char *var6, char *var7 ) {
	return syscall( BOTLIB_AI_REPLY_CHAT, chatstate, message, mcontext, vcontext, var0, var1, var2, var3, var4, var5, var6, var7 );
}

int trap_BotChatLength( int chatstate ) {
	return syscall( BOTLIB_AI_CHAT_LENGTH, chatstate );
}

void trap_BotEnterChat( int chatstate, int client, int sendto ) {
	syscall( BOTLIB_AI_ENTER_CHAT, chatstate, client, sendto );
}

void trap_BotGetChatMessage( int chatstate, char *buf, int size ) {
	syscall( BOTLIB_AI_GET_CHAT_MESSAGE, chatstate, buf, size );
}

int trap_StringContains( char *str1, char *str2, int casesensitive ) {
	return syscall( BOTLIB_AI_STRING_CONTAINS, str1, str2, casesensitive );
}

int trap_BotFindMatch( char *str, void /* struct bot_match_s */ *match, unsigned long int context ) {
	return syscall( BOTLIB_AI_FIND_MATCH, str, match, context );
}

void trap_BotMatchVariable( void /* struct bot_match_s */ *match, int variable, char *buf, int size ) {
	syscall( BOTLIB_AI_MATCH_VARIABLE, match, variable, buf, size );
}

void trap_UnifyWhiteSpaces( char *string ) {
	syscall( BOTLIB_AI_UNIFY_WHITE_SPACES, string );
}

void trap_BotReplaceSynonyms( char *string, unsigned long int context ) {
	syscall( BOTLIB_AI_REPLACE_SYNONYMS, string, context );
}

int trap_BotLoadChatFile( int chatstate, char *chatfile, char *chatname ) {
	return syscall( BOTLIB_AI_LOAD_CHAT_FILE, chatstate, chatfile, chatname );
}

void trap_BotSetChatGender( int chatstate, int gender ) {
	syscall( BOTLIB_AI_SET_CHAT_GENDER, chatstate, gender );
}

void trap_BotSetChatName( int chatstate, char *name ) {
	syscall( BOTLIB_AI_SET_CHAT_NAME, chatstate, name );
}

void trap_BotResetGoalState( int goalstate ) {
	syscall( BOTLIB_AI_RESET_GOAL_STATE, goalstate );
}

void trap_BotResetAvoidGoals( int goalstate ) {
	syscall( BOTLIB_AI_RESET_AVOID_GOALS, goalstate );
}

void trap_BotRemoveFromAvoidGoals( int goalstate, int number ) {
	syscall( BOTLIB_AI_REMOVE_FROM_AVOID_GOALS, goalstate, number );
}

void trap_BotPushGoal( int goalstate, void /* struct bot_goal_s */ *goal ) {
	syscall( BOTLIB_AI_PUSH_GOAL, goalstate, goal );
}

void trap_BotPopGoal( int goalstate ) {
	syscall( BOTLIB_AI_POP_GOAL, goalstate );
}

void trap_BotEmptyGoalStack( int goalstate ) {
	syscall( BOTLIB_AI_EMPTY_GOAL_STACK, goalstate );
}

void trap_BotDumpAvoidGoals( int goalstate ) {
	syscall( BOTLIB_AI_DUMP_AVOID_GOALS, goalstate );
}

void trap_BotDumpGoalStack( int goalstate ) {
	syscall( BOTLIB_AI_DUMP_GOAL_STACK, goalstate );
}

void trap_BotGoalName( int number, char *name, int size ) {
	syscall( BOTLIB_AI_GOAL_NAME, number, name, size );
}

int trap_BotGetTopGoal( int goalstate, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_GET_TOP_GOAL, goalstate, goal );
}

int trap_BotGetSecondGoal( int goalstate, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_GET_SECOND_GOAL, goalstate, goal );
}

int trap_BotChooseLTGItem( int goalstate, vec3_t origin, int *inventory, int travelflags ) {
	return syscall( BOTLIB_AI_CHOOSE_LTG_ITEM, goalstate, origin, inventory, travelflags );
}

int trap_BotChooseNBGItem( int goalstate, vec3_t origin, int *inventory, int travelflags, void /* struct bot_goal_s */ *ltg, float maxtime ) {
	return syscall( BOTLIB_AI_CHOOSE_NBG_ITEM, goalstate, origin, inventory, travelflags, ltg, PASSFLOAT( maxtime ) );
}

int trap_BotTouchingGoal( vec3_t origin, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_TOUCHING_GOAL, origin, goal );
}

int trap_BotItemGoalInVisButNotVisible( int viewer, vec3_t eye, vec3_t viewangles, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_ITEM_GOAL_IN_VIS_BUT_NOT_VISIBLE, viewer, eye, viewangles, goal );
}

int trap_BotGetLevelItemGoal( int index, char *classname, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_GET_LEVEL_ITEM_GOAL, index, classname, goal );
}

int trap_BotGetNextCampSpotGoal( int num, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_GET_NEXT_CAMP_SPOT_GOAL, num, goal );
}

int trap_BotGetMapLocationGoal( char *name, void /* struct bot_goal_s */ *goal ) {
	return syscall( BOTLIB_AI_GET_MAP_LOCATION_GOAL, name, goal );
}

float trap_BotAvoidGoalTime( int goalstate, int number ) {
	int temp;
	temp = syscall( BOTLIB_AI_AVOID_GOAL_TIME, goalstate, number );
	return ( *(float*)&temp );
}

void trap_BotInitLevelItems( void ) {
	syscall( BOTLIB_AI_INIT_LEVEL_ITEMS );
}

void trap_BotUpdateEntityItems( void ) {
	syscall( BOTLIB_AI_UPDATE_ENTITY_ITEMS );
}

int trap_BotLoadItemWeights( int goalstate, char *filename ) {
	return syscall( BOTLIB_AI_LOAD_ITEM_WEIGHTS, goalstate, filename );
}

void trap_BotFreeItemWeights( int goalstate ) {
	syscall( BOTLIB_AI_FREE_ITEM_WEIGHTS, goalstate );
}

void trap_BotInterbreedGoalFuzzyLogic( int parent1, int parent2, int child ) {
	syscall( BOTLIB_AI_INTERBREED_GOAL_FUZZY_LOGIC, parent1, parent2, child );
}

void trap_BotSaveGoalFuzzyLogic( int goalstate, char *filename ) {
	syscall( BOTLIB_AI_SAVE_GOAL_FUZZY_LOGIC, goalstate, filename );
}

void trap_BotMutateGoalFuzzyLogic( int goalstate, float range ) {
	syscall( BOTLIB_AI_MUTATE_GOAL_FUZZY_LOGIC, goalstate, range );
}

int trap_BotAllocGoalState( int state ) {
	return syscall( BOTLIB_AI_ALLOC_GOAL_STATE, state );
}

void trap_BotFreeGoalState( int handle ) {
	syscall( BOTLIB_AI_FREE_GOAL_STATE, handle );
}

void trap_BotResetMoveState( int movestate ) {
	syscall( BOTLIB_AI_RESET_MOVE_STATE, movestate );
}

void trap_BotMoveToGoal( void /* struct bot_moveresult_s */ *result, int movestate, void /* struct bot_goal_s */ *goal, int travelflags ) {
	syscall( BOTLIB_AI_MOVE_TO_GOAL, result, movestate, goal, travelflags );
}

int trap_BotMoveInDirection( int movestate, vec3_t dir, float speed, int type ) {
	return syscall( BOTLIB_AI_MOVE_IN_DIRECTION, movestate, dir, PASSFLOAT( speed ), type );
}

void trap_BotResetAvoidReach( int movestate ) {
	syscall( BOTLIB_AI_RESET_AVOID_REACH, movestate );
}

void trap_BotResetLastAvoidReach( int movestate ) {
	syscall( BOTLIB_AI_RESET_LAST_AVOID_REACH,movestate  );
}

int trap_BotReachabilityArea( vec3_t origin, int testground ) {
	return syscall( BOTLIB_AI_REACHABILITY_AREA, origin, testground );
}

int trap_BotMovementViewTarget( int movestate, void /* struct bot_goal_s */ *goal, int travelflags, float lookahead, vec3_t target ) {
	return syscall( BOTLIB_AI_MOVEMENT_VIEW_TARGET, movestate, goal, travelflags, PASSFLOAT( lookahead ), target );
}

int trap_BotPredictVisiblePosition( vec3_t origin, int areanum, void /* struct bot_goal_s */ *goal, int travelflags, vec3_t target ) {
	return syscall( BOTLIB_AI_PREDICT_VISIBLE_POSITION, origin, areanum, goal, travelflags, target );
}

int trap_BotAllocMoveState( void ) {
	return syscall( BOTLIB_AI_ALLOC_MOVE_STATE );
}

void trap_BotFreeMoveState( int handle ) {
	syscall( BOTLIB_AI_FREE_MOVE_STATE, handle );
}

void trap_BotInitMoveState( int handle, void /* struct bot_initmove_s */ *initmove ) {
	syscall( BOTLIB_AI_INIT_MOVE_STATE, handle, initmove );
}

// Ridah
void trap_BotInitAvoidReach( int handle ) {
	syscall( BOTLIB_AI_INIT_AVOID_REACH, handle );
}
// Done.

int trap_BotChooseBestFightWeapon( int weaponstate, int *inventory ) {
	return syscall( BOTLIB_AI_CHOOSE_BEST_FIGHT_WEAPON, weaponstate, inventory );
}

void trap_BotGetWeaponInfo( int weaponstate, int weapon, void /* struct weaponinfo_s */ *weaponinfo ) {
	syscall( BOTLIB_AI_GET_WEAPON_INFO, weaponstate, weapon, weaponinfo );
}

int trap_BotLoadWeaponWeights( int weaponstate, char *filename ) {
	return syscall( BOTLIB_AI_LOAD_WEAPON_WEIGHTS, weaponstate, filename );
}

int trap_BotAllocWeaponState( void ) {
	return syscall( BOTLIB_AI_ALLOC_WEAPON_STATE );
}

void trap_BotFreeWeaponState( int weaponstate ) {
	syscall( BOTLIB_AI_FREE_WEAPON_STATE, weaponstate );
}

void trap_BotResetWeaponState( int weaponstate ) {
	syscall( BOTLIB_AI_RESET_WEAPON_STATE, weaponstate );
}

int trap_GeneticParentsAndChildSelection( int numranks, float *ranks, int *parent1, int *parent2, int *child ) {
	return syscall( BOTLIB_AI_GENETIC_PARENTS_AND_CHILD_SELECTION, numranks, ranks, parent1, parent2, child );
}

int trap_Cod1ModelBounds(const cod1ModelResourceReference_t*ref,cod1ModelBounds_t*out){return syscall(G_COD1_MODEL_BOUNDS,ref,out);}
int trap_Cod1ModelPartName(const cod1ModelResourceReference_t*ref,int32_t index,cod1ModelPartNameResult_t*out){return syscall(G_COD1_MODEL_PART_NAME,ref,index,out);}
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t *request) {
	return syscall(G_COD1_RESOURCE_MODEL_PRECACHE, request);
}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t *request,
                                  cod1ModelResourceReference_t *out) {
	return syscall(G_COD1_MODEL_RESOURCE_REFERENCE, request, out);
}
int trap_Cod1ActorModelApply(const cod1ActorModelApply_t *request,
    cod1ActorModelApplyResult_t *out) {
	return syscall(G_COD1_ACTOR_MODEL_APPLY, request, out);
}
int trap_Cod1ActorRegisteredModelsApply(const cod1ActorRegisteredModelsApply_t *request,
    cod1ActorModelApplyResult_t *out) {
	return syscall(G_COD1_ACTOR_REGISTERED_MODELS_APPLY, request, out);
}
