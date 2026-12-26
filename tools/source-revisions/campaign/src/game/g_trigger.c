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

#include "g_local.h"
#include "g_cod1_gsc_test.h"
#include "g_cod1_campaign_api47.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_path_entity_host.h"
#include "g_cod1_gsc_event_payload.h"
#include "g_cod1_native_grenade.h"
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "../qcommon/cod1_bsp.h"
#include <limits.h>
#include <math.h>
#endif

void G_Cod1TriggerMultipleTouch( gentity_t *self, gentity_t *other, trace_t *trace );
void G_Cod1TriggerUse( gentity_t *self, gentity_t *other, gentity_t *activator );
void InitTrigger( gentity_t *self );

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* R86 TOUCH and R87 USE are opt-in bridges, not the original mission runtime.
 * USE retains flags zero. TOUCH uses the native channel mask. The model count
 * comes from the same IBSP59 header contract as COD1_BSP_Parse: lump 27 has
 * 48-byte records. No inline-count syscall is available to the game DLL. */
static uint64_t cod1TriggerModelEpoch;
static int cod1TriggerModelCount;
static const char *cod1TriggerModelFailure;
static int cod1TriggerDiagnostics;
static int cod1TriggerAdmissions;
static int cod1TriggerUseDiagnostics;
static int cod1TriggerUseAdmissions;

static void G_Cod1TriggerCacheEpoch( uint64_t epoch ) {
	if ( cod1TriggerModelEpoch != epoch ) {
		cod1TriggerModelEpoch = epoch;
		cod1TriggerModelCount = 0;
		cod1TriggerModelFailure = "BSP header unavailable";
		cod1TriggerDiagnostics = 0;
		cod1TriggerAdmissions = 0;
		cod1TriggerUseDiagnostics = 0;
		cod1TriggerUseAdmissions = 0;
	}
}

static uint32_t G_Cod1TriggerReadLE32( const byte *p ) {
	return (uint32_t)p[0] | ( (uint32_t)p[1] << 8 ) |
		( (uint32_t)p[2] << 16 ) | ( (uint32_t)p[3] << 24 );
}

static int G_Cod1TriggerInlineIndex( const char *name ) {
	int index = 0;
	const char *p;
	if ( !name || name[0] != '*' || !name[1] ) {
		return 0;
	}
	for ( p = name + 1; *p; ++p ) {
		int digit = *p - '0';
		if ( digit < 0 || digit > 9 || index > ( INT_MAX - digit ) / 10 ) {
			return 0;
		}
		index = index * 10 + digit;
	}
	return index;
}

static int G_Cod1TriggerModelCount( const GscEntityRef *ref ) {
	byte header[COD1_BSP_HEADER_SIZE];
	char mapname[MAX_QPATH], filename[MAX_QPATH + 16];
	fileHandle_t file = 0;
	int length, i, count = -1;
	const char *failure = "BSP header unavailable";

	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return 0;
	}
	G_Cod1TriggerCacheEpoch( ref->epoch );
	if ( cod1TriggerModelCount ) {
		return cod1TriggerModelCount;
	}
	memset( mapname, 0, sizeof(mapname) );
	trap_Cvar_VariableStringBuffer( "mapname", mapname, sizeof(mapname) );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return 0;
	}
	mapname[sizeof(mapname) - 1] = '\0';
	if ( !mapname[0] ) {
		goto cache;
	}
	Com_sprintf( filename, sizeof(filename), "maps/%s.bsp", mapname );
	length = trap_FS_FOpenFile( filename, &file, FS_READ );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		if ( file ) {
			trap_FS_FCloseFile( file );
		}
		return 0;
	}
	if ( !file || length < COD1_BSP_HEADER_SIZE ) {
		if ( file ) {
			trap_FS_FCloseFile( file );
			if ( !G_Cod1EntitySameAllocation( ref ) ) {
				return 0;
			}
		}
		goto cache;
	}
	memset( header, 0, sizeof(header) );
	trap_FS_Read( header, sizeof(header), file );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		trap_FS_FCloseFile( file );
		return 0;
	}
	trap_FS_FCloseFile( file );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return 0;
	}
	failure = "unsupported or malformed BSP header";
	if ( memcmp( header, "IBSP", 4 ) ||
		 G_Cod1TriggerReadLE32( header + 4 ) != COD1_BSP_VERSION ) {
		goto cache;
	}
	for ( i = 0; i < COD1_BSP_LUMP_COUNT; ++i ) {
		uint32_t filelen = G_Cod1TriggerReadLE32( header + 8 + i * 8 );
		uint32_t fileofs = G_Cod1TriggerReadLE32( header + 12 + i * 8 );
		if ( !filelen && !fileofs ) {
			continue;
		}
		if ( filelen > INT_MAX || fileofs < COD1_BSP_HEADER_SIZE ||
			 fileofs > (uint32_t)length || filelen > (uint32_t)length - fileofs ) {
			goto cache;
		}
	}
	{
		uint32_t modelBytes = G_Cod1TriggerReadLE32( header + 8 + COD1_BSP_LUMP_MODELS * 8 );
		failure = "invalid BSP model count";
		if ( !modelBytes || modelBytes % COD1_BSP_MODEL_STRIDE ) {
			goto cache;
		}
		count = (int)( modelBytes / COD1_BSP_MODEL_STRIDE );
		/* CM_LoadMap's BSP59 adapter exposes this count without truncation
		 * and rejects a map above the shared engine handle limit. */
		if ( count > MAX_INLINE_MODELS ) {
			count = -1;
			goto cache;
		}
	}
cache:
	/* A trap may end the map or reuse the slot. Never populate a new map's
	 * cache, or continue initialization, on behalf of the old allocation. */
	if ( !G_Cod1EntitySameAllocation( ref ) || G_Cod1EntityMapEpoch() != ref->epoch ) {
		return 0;
	}
	cod1TriggerModelCount = count;
	cod1TriggerModelFailure = failure;
	return count;
}

static void G_Cod1TriggerInert( gentity_t *ent ) {
	ent->touch = NULL;
	ent->use = NULL;
	ent->r.contents = 0;
	ent->r.svFlags |= SVF_NOCLIENT;
	ent->s.eType = ET_INVISIBLE;
}

static void G_Cod1TriggerRejected( gentity_t *ent, const GscEntityRef *ref, const char *reason, qboolean useBridge ) {
	int *diagnostics;
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return;
	}
	G_Cod1TriggerCacheEpoch( ref->epoch );
	diagnostics = useBridge ? &cod1TriggerUseDiagnostics : &cod1TriggerDiagnostics;
	/* Bounded map diagnostics; rejection itself never touches CM or targets. */
	if ( *diagnostics < 8 ) {
		++*diagnostics;
		G_Printf( "CoD1 %s %s inert: entity=%d class=%.64s targetname=%.96s model=%.96s flags=%d reason=%s\n",
			useBridge ? "R87" : "R86", useBridge ? "USE" : "TOUCH",
			ent->s.number, ent->classname ? ent->classname : "<NULL>",
			ent->targetname ? ent->targetname : "<NULL>",
			ent->model ? ent->model : "<NULL>", ent->spawnflags, reason );
	} else if ( *diagnostics == 8 ) {
		++*diagnostics;
		G_Printf( "CoD1 %s %s: further inert-trigger diagnostics suppressed for this map\n",
			useBridge ? "R87" : "R86", useBridge ? "USE" : "TOUCH" );
	}
}

/* 43A60 -> 43890 -> 43910, after the inline model has been bound.
 * Bit 3 removes the player channel. Bits 0..2 and 4 are independent.
 * A zero mask is possible and still denotes a linked brush. */
uint32_t G_Cod1TriggerMultipleContents(int f){
 return ((f&8)?0u:0x40000000u)|((uint32_t)(f&7)<<18)|((f&16)?8u:0u);
}
static qboolean G_Cod1TriggerHasAbsentModelKey( const gentity_t *self );
typedef struct {gentity_t body;char model[MAX_QPATH];} C1MultipleInput;
static int Cod1MultipleClass(const gentity_t*e){
 return e->classname&&(!strcmp(e->classname,"trigger_multiple")||!strcmp(e->classname,"trigger_once")||
        (!strcmp(e->classname,"trigger_friendlychain")&&e->target&&*e->target));
}
static int Cod1BrushInputClass(const gentity_t*e){
 return Cod1MultipleClass(e)||(e->classname&&!strcmp(e->classname,"trigger_hurt")&&e->model);
}
static int Cod1MultipleCapture(C1MultipleInput*b,const gentity_t*e){
 size_t n;
 if(!Cod1BrushInputClass(e)||
    e->client||e->r.linked||!VectorCompare(e->s.angles,vec3_origin))return 0;
 /* R50B: a missing BSP key leaves the initial index at zero. An
  * explicit bad string or a lost value must not take this path. */
 if(!e->model){
  if(e->s.modelindex||!strcmp(e->classname,"trigger_friendlychain")||
     !G_Cod1TriggerHasAbsentModelKey(e))return 0;
  b->body=*e;b->model[0]=0;return 1;
 }
 n=strlen(e->model);if(!n||n>=sizeof(b->model))return 0;
 b->body=*e;memcpy(b->model,e->model,n+1);return 1;
}
static int Cod1MultipleSame(const C1MultipleInput*b,const GscEntityRef*ref,
                            const gentity_t*e,int stage,int index){
 gentity_t now;int i;
 if(!G_Cod1EntitySameAllocation(ref)||e!=g_entities+ref->slot||
    !Cod1BrushInputClass(e)||
    (b->model[0]?(!e->model||strcmp(e->model,b->model)):
     (e->s.modelindex||!G_Cod1TriggerHasAbsentModelKey(e))))return 0;
 now=*e;
 if(stage){
  /* SV_SetBrushModel binds the checked index, obtains CM bounds and calls
   * SV_LinkEntity. The final explicit link may change only link-owned data. */
  if(!e->r.bmodel||e->s.modelindex!=index)return 0;
  if(stage==1){
   for(i=0;i<3;i++)if(!isfinite(e->r.mins[i])||!isfinite(e->r.maxs[i])||e->r.mins[i]>e->r.maxs[i])return 0;
   now.s.modelindex=b->body.s.modelindex;now.r.bmodel=b->body.r.bmodel;
   VectorCopy(b->body.r.mins,now.r.mins);VectorCopy(b->body.r.maxs,now.r.maxs);
   if(now.r.contents!=CONTENTS_TRIGGER||now.r.svFlags!=SVF_NOCLIENT)return 0;
   now.r.contents=b->body.r.contents;now.r.svFlags=b->body.r.svFlags;
  }else if(!e->r.linked)return 0;
  now.s.solid=b->body.s.solid;now.r.linked=b->body.r.linked;now.r.linkcount=b->body.r.linkcount;
  VectorCopy(b->body.r.absmin,now.r.absmin);VectorCopy(b->body.r.absmax,now.r.absmax);
 }
 return !memcmp(&now,&b->body,sizeof(now));
}
static void G_Cod1SpawnEventTrigger( gentity_t *ent, const GscEntityRef *ref, qboolean useBridge ) {
	int index, count;
	int *admissions;
    C1MultipleInput input;int profile=0;
    const int once=!useBridge&&ent->classname&&!strcmp(ent->classname,"trigger_once");
    const int chain=!useBridge&&ent->classname&&!strcmp(ent->classname,"trigger_friendlychain");
    G_Cod1TriggerInert(ent);
    if(!useBridge){
        if(!Cod1MultipleClass(ent)||!Cod1MultipleCapture(&input,ent)){G_Cod1TriggerRejected(ent,ref,"invalid multiple input",0);return;}
        if(ent->spawnflags&&ent->spawnflags!=24){
            profile=G_Cod1GscFeature47(C1CP47_F_MODE);
            if(!Cod1MultipleSame(&input,ref,ent,0,0))return;
        }
    }
    if((useBridge&&ent->spawnflags)||(!useBridge&&
       ((unsigned)ent->spawnflags>31u||(ent->spawnflags&&ent->spawnflags!=24&&(profile<40||profile>43))))){
        G_Cod1TriggerRejected(ent,ref,"unsupported spawnflags",useBridge);
        return;
    }
	index = G_Cod1TriggerInlineIndex( ent->model );
	if ( index <= 0 && (useBridge || input.model[0]) ) {
		G_Cod1TriggerRejected( ent, ref, "invalid explicit inline model", useBridge );
		return;
	}
	count = G_Cod1TriggerModelCount( ref );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return;
	}
	if ( count <= 0 || index >= count ) {
		G_Cod1TriggerRejected( ent, ref, count <= 0 ? cod1TriggerModelFailure : "inline model out of range", useBridge );
		return;
	}
    if(useBridge){
        ent->use=G_Cod1TriggerUse;
    }else{
        if(!Cod1MultipleSame(&input,ref,ent,0,index))return;
        /* 43D90 uses the same contact channels and activation as 43A60,
         * with a fixed one-shot wait. Neither delay key is parsed here. */
        if(once)ent->wait=-1.0f;
        else if(!chain){
            G_SpawnFloat("wait","0.5",&ent->wait);
            G_SpawnFloat("random","0",&ent->random);
            if(!isfinite(ent->wait)||!isfinite(ent->random))return;
            if(ent->random>=ent->wait&&ent->wait>=0){
                ent->random=ent->wait-100.0f;
                input.body=*ent;G_Printf("trigger_multiple has random >= wait\n");
                if(!Cod1MultipleSame(&input,ref,ent,0,index))return;
            }
        }
        ent->touch=G_Cod1TriggerMultipleTouch;
        input.body=*ent;
    }
    InitTrigger(ent);
    if(!G_Cod1EntitySameAllocation(ref))return;
    if(!useBridge){
        if(!Cod1MultipleSame(&input,ref,ent,1,index))return;
        ent->r.contents=(int)G_Cod1TriggerMultipleContents(ent->spawnflags);
        /* Non-player channels never enter the player callback. Vehicle
         * dispatch retains its own checked overlap and action boundary. */
        if(ent->spawnflags&8)ent->touch=NULL;
        input.body=*ent;
    }
    trap_LinkEntity(ent);
    if(!G_Cod1EntitySameAllocation(ref))return;
    if(!useBridge){
        if(!Cod1MultipleSame(&input,ref,ent,2,index))return;
        G_Cod1PathTriggerMultipleBorn(ent,ref);
    }
	if ( useBridge && ent->use == G_Cod1TriggerUse && !ent->touch ) {
		G_Cod1PathTriggerProjectedBorn( ent, ref, 3 );
	}
	admissions = useBridge ? &cod1TriggerUseAdmissions : &cod1TriggerAdmissions;
	if ( *admissions < 16 ) {
		++*admissions;
		G_Printf( "CoD1 %s %s admitted: entity=%d class=%.64s targetname=%.96s inline=%d flags=%d\n",
			useBridge ? "R87" : "R86", useBridge ? "USE" : "TOUCH",
			ent->s.number, ent->classname ? ent->classname : "<NULL>",
			ent->targetname ? ent->targetname : "<NULL>", ent->s.modelindex, ent->spawnflags );
	} else if ( *admissions == 16 ) {
		++*admissions;
		G_Printf( "CoD1 %s %s: further admission diagnostics suppressed for this map\n",
			useBridge ? "R87" : "R86", useBridge ? "USE" : "TOUCH" );
	}
}

/* GAME 43B50 binds a target and the ordinary brush channels. It does
 * not parse trigger_multiple delays. The touch has its own chain action. */
void SP_trigger_friendlychain(gentity_t *ent){
    GscEntityRef ref;
    gentity_t dispatch;
    if(!G_Cod1MapEntities()||g_gametype.integer!=GT_SINGLE_PLAYER||
       !level.spawning||!G_Cod1EntityCapture(ent,&ref))return;
    dispatch=*ent;
    if(!G_Cod1GscTestEntityEventsEnabled()||!G_Cod1EntitySameAllocation(&ref)||
       memcmp(ent,&dispatch,sizeof(dispatch)))return;
    if(!ent->target||!*ent->target){
        G_Error("trigger_friendlychain %d has no target",ent->s.number);
        return;
    }
    G_Cod1SpawnEventTrigger(ent,&ref,qfalse);
}
#endif

/* A save-scannable public callback. Contact comes from the actual
 * G_TouchTriggers capsule/brush dispatcher; no fake contact is generated. */
void G_Cod1TriggerMultipleTouch( gentity_t *self, gentity_t *other, trace_t *trace ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	GscEntityRef selfRef, otherRef;
	int selected;
	if ( !G_Cod1EntityCapture( self, &selfRef ) ||
		 !G_Cod1EntityCapture( other, &otherRef ) ) {
		return;
	}
	selected = G_Cod1GscTestEntityEventsEnabled();
	if ( !selected || !G_Cod1EntitySameAllocation( &selfRef ) ||
		 !G_Cod1EntitySameAllocation( &otherRef ) ) {
		return;
	}
	if ( self->touch != G_Cod1TriggerMultipleTouch || (self->spawnflags&8) ||
         !G_Cod1PathTriggerMultipleCurrent(&selfRef) ||
		 !self->r.linked || !self->r.bmodel || !( self->r.contents & CONTENTS_TRIGGER ) ||
		 !other->client || other->client->ps.stats[STAT_HEALTH] <= 0 ||
		 other->aiCharacter || other->client->noclip || other->client->sess.sessionTeam == TEAM_SPECTATOR ) {
		return;
	}
	/* The host distinguishes the chain action from an ordinary trigger.
	 * The next normal frame advances any awakened VM threads. */
	G_Cod1GscTestEntityTouchEvent( self, other );
#else
	(void)self;
	(void)other;
#endif
	(void)trace;
}

/* Pure target qualification for the root's checked first-hit activation ray.
 * A callback sentinel denotes admission by the shared bounded brush spawner;
 * an ordinary trigger or another class cannot acquire this path by its name. */
int G_Cod1TriggerUseEligible( const gentity_t *ent ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	return ent && ent->inuse && ent->classname && !strcmp( ent->classname, "trigger_use" ) &&
		ent->use == G_Cod1TriggerUse && !ent->touch && !ent->spawnflags &&
		ent->r.linked && ent->r.bmodel && ( ent->r.contents & CONTENTS_TRIGGER ) &&
		ent->s.modelindex > 0 && ent->s.eType == ET_INVISIBLE && ( ent->r.svFlags & SVF_NOCLIENT );
#else
	(void)ent;
	return 0;
#endif
}

/* R87 bounded USE policy: only the checked command ray invokes this public
 * engine-signature callback. No retail USE selector/hold/cooldown is claimed. */
void G_Cod1TriggerUse( gentity_t *self, gentity_t *other, gentity_t *activator ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	GscEntityRef selfRef, playerRef;
	int selected;
	if ( other != activator || !G_Cod1EntityCapture( self, &selfRef ) ||
		 !G_Cod1EntityCapture( activator, &playerRef ) ) {
		return;
	}
	selected = G_Cod1GscTestEntityEventsEnabled();
	if ( !selected || !G_Cod1EntitySameAllocation( &selfRef ) ||
		 !G_Cod1EntitySameAllocation( &playerRef ) || !G_Cod1TriggerUseEligible( self ) ) {
		return;
	}
	if ( !activator->client || activator->health <= 0 ||
		 activator->client->ps.stats[STAT_HEALTH] <= 0 ||
		 activator->client->sess.sessionTeam == TEAM_SPECTATOR ||
		 ( activator->client->ps.pm_flags & PMF_LIMBO ) || activator->aiCharacter ||
		 activator->client->ps.aiChar || ( activator->r.svFlags & SVF_CASTAI ) ||
		 activator->client->noclip || activator->active || activator->melee ||
		 activator->client->ps.persistant[PERS_HWEAPON_USE] ) {
		return;
	}
	/* The existing owner-event bridge only wakes matching waits. Effects run
	 * on the normal VM advance, never through targets or this collision path. */
	G_Cod1GscTestEntityUseEvent( self, activator );
#else
	(void)self;
	(void)other;
	(void)activator;
#endif
}


/* R50B: the original CoD trigger initializer (gamex86 0x20043890)
 * calls syscall 0x31 with the entity, not a model-name string. CoDSP 0x449470
 * uses the initialized unsigned model index at entity + 0x0c; index zero is
 * valid. An absent map key therefore leaves the zero-initialized index in
 * place. See docs/BSP59_SHIP_TRIGGER_BIND_R50B_20260929_RU.md for binary hashes.
 *
 * Translate that numeric contract at the retained RTCW string-ABI boundary.
 * Do not write an invented model key into the entity/BSP, skip the entity, or
 * weaken SV_SetBrushModel. Limit this bridge to authored CoD spawn data whose
 * model key is really absent. A lost parsed value, runtime NULL or invalid
 * spawn context must still reach the existing error and diagnostic.
 */
static qboolean G_Cod1TriggerHasAbsentModelKey( const gentity_t *self ) {
	int i;

	if ( self->model || !G_Cod1MapEntities() || !level.spawning ||
		 level.numSpawnVars < 1 || level.numSpawnVars > MAX_SPAWN_VARS ) {
		return qfalse;
	}
	for ( i = 0; i < level.numSpawnVars; ++i ) {
		if ( !level.spawnVars[i][0] || !level.spawnVars[i][1] ||
			 !Q_stricmp( level.spawnVars[i][0], "model" ) ) {
			return qfalse;
		}
	}
	return qtrue;
}

void InitTrigger( gentity_t *self ) {
	char inlineName[32];
	const char *bindName = self->model;
	qboolean nativeIndexBind = G_Cod1TriggerHasAbsentModelKey( self );
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	GscEntityRef checkedRef;
	qboolean checkedEvent = self->touch == G_Cod1TriggerMultipleTouch || self->use == G_Cod1TriggerUse ||
        (self->classname && !strcmp(self->classname,"trigger_hurt") && G_Cod1MapEntities());
	if ( checkedEvent && !G_Cod1EntityCapture( self, &checkedRef ) ) {
		return;
	}
#endif

	if ( !VectorCompare( self->s.angles, vec3_origin ) ) {
		G_SetMovedir( self->s.angles, self->movedir );
	}

	if ( nativeIndexBind ) {
		/* The index is not guessed here. Preserve the entity's initialized
		 * index and let the existing CM_InlineModel check its range. */
		Com_sprintf( inlineName, sizeof(inlineName), "*%d", self->s.modelindex );
		bindName = inlineName;
	}
	trap_SetBrushModel( self, bindName );
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	if ( checkedEvent && !G_Cod1EntitySameAllocation( &checkedRef ) ) {
		return;
	}
#endif

	self->r.contents = CONTENTS_TRIGGER;        // replaces the -1 from trap_SetBrushModel
	self->r.svFlags = SVF_NOCLIENT;
	if ( nativeIndexBind ) {
		G_Printf( "CoD1 BSP59_TRIGGER_BIND_R50B: entity=%d class=%.64s targetname=%.96s source=absent-model-key inline=%d originalModel=NULL bmodel=%d\n",
			self->s.number, self->classname ? self->classname : "<NULL>",
			self->targetname ? self->targetname : "<NULL>",
			self->s.modelindex, self->r.bmodel );
	}
}


// the wait time has passed, so set back up for another activation
void multi_wait( gentity_t *ent ) {
	ent->nextthink = 0;
}


// the trigger was just activated
// ent->activator should be set to the activator so it can be held through a delay
// so wait for the delay time before firing
void multi_trigger( gentity_t *ent, gentity_t *activator ) {
	ent->activator = activator;
	if ( ent->nextthink ) {
		return;     // can't retrigger until the wait is over
	}

	G_UseTargets( ent, ent->activator );

	if ( ent->wait > 0 ) {
		ent->think = multi_wait;
		ent->nextthink = level.time + ( ent->wait + ent->random * crandom() ) * 1000;
	} else {
		// we can't just remove (self) here, because this is a touch function
		// called while looping through area links...
		ent->touch = 0;
		ent->nextthink = level.time + FRAMETIME;
		ent->think = G_FreeEntity;
	}
}

void Use_Multi( gentity_t *ent, gentity_t *other, gentity_t *activator ) {
	multi_trigger( ent, activator );
}

void Touch_Multi( gentity_t *self, gentity_t *other, trace_t *trace ) {
	if ( !other->client ) {
		return;
	}

	if ( !( self->spawnflags & 1 ) ) { // denotes AI_Touch flag
		if ( other->aiCharacter ) {
			return;
		}
	}
	multi_trigger( self, other );
}

void Enable_Trigger_Touch( gentity_t *ent ) {
	gentity_t *targ;
	gentity_t *daent;
	trace_t tr;
	int mask = MASK_SHOT;
	int targTemp1, targTemp2;
	int entTemp1, entTemp2;
	vec3_t dir, forward, kvel;
	float angle;
	qboolean thisone = qfalse;


	// ent->touch = Touch_Multi;


	// find the client number that uses this entity
	targ = AICast_FindEntityForName( ent->aiName );
	if ( !targ ) {
		return;
	} else
	{
		// bail if GIBFLAG and targ has been jibbed
		if ( targ->health <= GIB_HEALTH  && ( ent->spawnflags & 2 ) ) {
			return;
		}

		// need to make the ent solid since it is a trigger

		entTemp1 = ent->clipmask;
		entTemp2 = ent->r.contents;

		ent->clipmask   = CONTENTS_SOLID;
		ent->r.contents = CONTENTS_SOLID;

		trap_LinkEntity( ent );

		// same with targ cause targ is dead

		targTemp1 = targ->clipmask;
		targTemp2 = targ->r.contents;

		targ->clipmask   = CONTENTS_SOLID;
		targ->r.contents = CONTENTS_SOLID;

		trap_LinkEntity( targ );

		trap_Trace( &tr, targ->client->ps.origin, targ->r.mins, targ->r.maxs, targ->client->ps.origin, targ->s.number, mask );

		if ( tr.startsolid ) {
			daent = &g_entities[ tr.entityNum ];

			if ( daent == ent ) { // wooo hooo
				multi_trigger( ent, targ );
				thisone = qtrue;
			}
		}

		// ok were done set it contents back

		ent->clipmask = entTemp1;
		ent->r.contents = entTemp2;

		trap_LinkEntity( ent );

		targ->clipmask = targTemp1;
		targ->r.contents = targTemp2;

		trap_LinkEntity( targ );

		if ( ent->s.angles2[YAW] && thisone ) {
			angle = ent->s.angles2[YAW];

			VectorClear( dir );
			VectorClear( targ->client->ps.velocity );

			dir[YAW] = angle;
			AngleVectors( dir, forward, NULL, NULL );

			VectorScale( forward, 32, kvel );
			VectorAdd( targ->client->ps.velocity, kvel, targ->client->ps.velocity );
		}
	}

}

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static int Cod1DispatchMultiple(gentity_t *ent){
    GscEntityRef ref;
    int selected;
    gentity_t dispatch;
    if(!G_Cod1MapEntities()||g_gametype.integer!=GT_SINGLE_PLAYER)return 0;
    if(!G_Cod1EntityCapture(ent,&ref))return 1;
    dispatch=*ent;
    selected=G_Cod1GscTestEntityEventsEnabled();
    if(!G_Cod1EntitySameAllocation(&ref)||memcmp(ent,&dispatch,sizeof(dispatch)))return 1;
    if(!selected)return 0;
    G_Cod1SpawnEventTrigger(ent,&ref,qfalse);
    return 1;
}
#endif

/*QUAKED trigger_multiple (.5 .5 .5) ? AI_Touch
"wait" : Seconds between triggerings, 0.5 default, -1 = one time only.
"random"	wait variance, default is 0
Variable sized repeatable trigger.  Must be targeted at one or more entities.
so, the basic time between firing is a random time between
(wait - random) and (wait + random)
*/
void SP_trigger_multiple( gentity_t *ent ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(Cod1DispatchMultiple(ent))return;
#endif
	G_SpawnFloat( "wait", "0.5", &ent->wait );
	G_SpawnFloat( "random", "0", &ent->random );

	if ( ent->random >= ent->wait && ent->wait >= 0 ) {
		ent->random = ent->wait - FRAMETIME;
		G_Printf( "trigger_multiple has random >= wait\n" );
	}

	ent->touch = Touch_Multi;
	ent->use = Use_Multi;

	InitTrigger( ent );
	trap_LinkEntity( ent );
}

/* CoD-only registry entry supplied by the root under the GSC feature guard.
 * Older modes retain the former unknown-class absence; no legacy USE fallback. */
#if defined(COD1_GSC_R216_GAMEPLAY_WIP) && COD1_GSC_R216_GAMEPLAY_WIP
#include "g_cod1_trigger_damage.inc"
#include "g_cod1_trigger_lookat.inc"
#endif
void SP_trigger_use( gentity_t *ent ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
	GscEntityRef ref;
	int selected;
	if ( !G_Cod1MapEntities() || g_gametype.integer != GT_SINGLE_PLAYER ) {
		G_FreeEntity( ent );
		return;
	}
	if ( !G_Cod1EntityCapture( ent, &ref ) ) {
		return;
	}
	selected = G_Cod1GscTestEntityEventsEnabled();
	if ( !G_Cod1EntitySameAllocation( &ref ) ) {
		return;
	}
	if ( !selected ) {
		G_FreeEntity( ent );
		return;
	}
	G_Cod1SpawnEventTrigger( ent, &ref, qtrue );
#else
	G_FreeEntity( ent );
#endif
}



/*
==============================================================================

trigger_always

==============================================================================
*/

void trigger_always_think( gentity_t *ent ) {
	G_UseTargets( ent, ent );
	G_FreeEntity( ent );
}

/*QUAKED trigger_always (.5 .5 .5) (-8 -8 -8) (8 8 8)
This trigger will always fire.  It is activated by the world.
*/
void SP_trigger_always( gentity_t *ent ) {
	// we must have some delay to make sure our use targets are present
	ent->nextthink = level.time + 300;
	ent->think = trigger_always_think;
}


/*
==============================================================================

trigger_push

==============================================================================
*/

void trigger_push_touch( gentity_t *self, gentity_t *other, trace_t *trace ) {

	if ( ( self->spawnflags & 4 ) && other->r.svFlags & SVF_CASTAI ) {
		return;
	}

	if ( !other->client ) {
		return;
	}

	if ( other->client->ps.pm_type != PM_NORMAL ) {
		return;
	}
	if ( other->client->ps.powerups[PW_FLIGHT] ) {
		return;
	}

//----(SA) commented out as we have no hook
//	if (other->client && other->client->hook)
//		Weapon_HookFree(other->client->hook);

	if ( other->client->ps.velocity[2] < 100 ) {
		// don't play the event sound again if we are in a fat trigger
		G_AddPredictableEvent( other, EV_JUMP_PAD, 0 );
	}
	VectorCopy( self->s.origin2, other->client->ps.velocity );

	if ( self->spawnflags & 2 ) {
		G_FreeEntity( self );
	}
}


/*
=================
AimAtTarget

Calculate origin2 so the target apogee will be hit
=================
*/
void AimAtTarget( gentity_t *self ) {
	gentity_t   *ent;
	vec3_t origin;
	float height, gravity, time, forward;
	float dist;

	VectorAdd( self->r.absmin, self->r.absmax, origin );
	VectorScale( origin, 0.5, origin );

	ent = G_PickTarget( self->target );
	if ( !ent ) {
		G_FreeEntity( self );
		return;
	}

	height = ent->s.origin[2] - origin[2];
	gravity = g_gravity.value;
	time = sqrt( fabs( height / ( 0.5f * gravity ) ) );
	if ( !time ) {
		G_FreeEntity( self );
		return;
	}

	// set s.origin2 to the push velocity
	VectorSubtract( ent->s.origin, origin, self->s.origin2 );
	self->s.origin2[2] = 0;
	dist = VectorNormalize( self->s.origin2 );

	forward = dist / time;
	VectorScale( self->s.origin2, forward, self->s.origin2 );

	self->s.origin2[2] = time * gravity;
}

void trigger_push_use( gentity_t *self, gentity_t *other, gentity_t *activator ) {
	self->touch = trigger_push_touch;
	trap_LinkEntity( self );
}

/*QUAKED trigger_push (.5 .5 .5) ? TOGGLE REMOVEAFTERTOUCH PUSHPLAYERONLY
Must point at a target_position, which will be the apex of the leap.
This will be client side predicted, unlike target_push
*/
void SP_trigger_push( gentity_t *self ) {
//	InitTrigger (self);

// init trigger
	if ( !VectorCompare( self->s.angles, vec3_origin ) ) {
		G_SetMovedir( self->s.angles, self->movedir );
	}

	trap_SetBrushModel( self, self->model );

	self->r.contents = CONTENTS_TRIGGER;        // replaces the -1 from trap_SetBrushModel
	self->r.svFlags = SVF_NOCLIENT;
//----(SA)	end

	// unlike other triggers, we need to send this one to the client
//	self->r.svFlags &= ~SVF_NOCLIENT;

	// make sure the client precaches this sound
	//G_SoundIndex("sound/world/jumppad.wav");

	if ( !( self->spawnflags & 1 ) ) { // toggle
		self->s.eType = ET_PUSH_TRIGGER;
	}

	self->touch = trigger_push_touch;
	self->think = AimAtTarget;

	if ( self->spawnflags & 1 ) { // toggle
		self->use = trigger_push_use;
		self->touch = NULL;
		trap_UnlinkEntity( self );
	} else {
		trap_LinkEntity( self );
	}

	self->nextthink = level.time + FRAMETIME;
//	trap_LinkEntity (self);
}


void Use_target_push( gentity_t *self, gentity_t *other, gentity_t *activator ) {
	if ( !activator->client ) {
		return;
	}

	if ( activator->client->ps.pm_type != PM_NORMAL ) {
		return;
	}
	if ( activator->client->ps.powerups[PW_FLIGHT] ) {
		return;
	}

	VectorCopy( self->s.origin2, activator->client->ps.velocity );

	// play fly sound every 1.5 seconds
	if ( activator->fly_sound_debounce_time < level.time ) {
		activator->fly_sound_debounce_time = level.time + 1500;
		G_Sound( activator, self->noise_index );
	}
}

/*QUAKED target_push (.5 .5 .5) (-8 -8 -8) (8 8 8) bouncepad
Pushes the activator in the direction.of angle, or towards a target apex.
"speed"		defaults to 1000
if "bouncepad", play bounce noise instead of windfly
*/
void SP_target_push( gentity_t *self ) {
	if ( !self->speed ) {
		self->speed = 1000;
	}
	G_SetMovedir( self->s.angles, self->s.origin2 );
	VectorScale( self->s.origin2, self->speed, self->s.origin2 );

	if ( self->spawnflags & 1 ) {
		//self->noise_index = G_SoundIndex("sound/world/jumppad.wav");
	} else {
		self->noise_index = G_SoundIndex( "sound/misc/windfly.wav" );
	}
	if ( self->target ) {
		VectorCopy( self->s.origin, self->r.absmin );
		VectorCopy( self->s.origin, self->r.absmax );
		self->think = AimAtTarget;
		self->nextthink = level.time + FRAMETIME;
	}
	self->use = Use_target_push;
}

/*
==============================================================================

trigger_teleport

==============================================================================
*/

void trigger_teleporter_touch( gentity_t *self, gentity_t *other, trace_t *trace ) {
	gentity_t   *dest;

	if ( !other->client ) {
		return;
	}
	if ( other->client->ps.pm_type == PM_DEAD ) {
		return;
	}

	dest =  G_PickTarget( self->target );
	if ( !dest ) {
		G_Printf( "Couldn't find teleporter destination\n" );
		return;
	}

	TeleportPlayer( other, dest->s.origin, dest->s.angles );
}


/*QUAKED trigger_teleport (.5 .5 .5) ?
Allows client side prediction of teleportation events.
Must point at a target_position, which will be the teleport destination.
*/
void SP_trigger_teleport( gentity_t *self ) {
	InitTrigger( self );

	// unlike other triggers, we need to send this one to the client
	self->r.svFlags &= ~SVF_NOCLIENT;

	// make sure the client precaches this sound
	//G_SoundIndex("sound/world/jumppad.wav");

	self->s.eType = ET_TELEPORT_TRIGGER;
	self->touch = trigger_teleporter_touch;

	trap_LinkEntity( self );
}



/*
==============================================================================

trigger_hurt

==============================================================================
*/

/*QUAKED trigger_hurt (.5 .5 .5) ? START_OFF PLAYER_ONLY SILENT NO_PROTECTION SLOW ONCE
Any entity that touches this will be hurt.
It does dmg points of damage each server frame
Targeting the trigger will toggle its on / off state.

PLAYER_ONLY   - only damages the player
SILENT        - supresses playing the sound
NO_PROTECTION - *nothing* stops the damage
SLOW          - changes the damage rate to once per second

"dmg"			default 5 (whole numbers only)

"life"	time this brush will exist if value is zero will live for ever ei 0.5 sec 2.sec
default is zero

the entity must be used first before it will count down its life
*/
void hurt_touch( gentity_t *self, gentity_t *other, trace_t *trace ) {
	int dflags;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    /* Actor and vehicle contacts originate in their own capsule passes. */
    if((unsigned)self->r.contents==0x405c0008u&&G_Cod1MapEntities()&&
       g_gametype.integer==GT_SINGLE_PLAYER){
        if(other->client&&!G_Cod1GscTestHurtPlayer(self,other))
            G_Error("CoD trigger_hurt player contact lost its brush or event owner");
        return;
    }
#endif

	if ( !other->takedamage ) {
		return;
	}

//----(SA)	player damage only
	if ( self->spawnflags & 2 ) {
		if ( other->aiCharacter ) {
			return;
		}
	}
//----(SA)	end

	if ( self->timestamp > level.time ) {
		return;
	}

	if ( self->spawnflags & 16 ) {
		self->timestamp = level.time + 1000;
	} else {
		self->timestamp = level.time + FRAMETIME;
	}

	// play sound
	if ( !( self->spawnflags & 4 ) ) {
		G_Sound( other, self->noise_index );
	}

	if ( self->spawnflags & 8 ) {
		dflags = DAMAGE_NO_PROTECTION;
	} else {
		dflags = 0;
	}
	G_Damage( other, self, self, NULL, NULL, self->damage, dflags, MOD_TRIGGER_HURT );

	if ( self->spawnflags & 32 ) {
		self->touch = NULL;
	}
}

void hurt_think( gentity_t *ent ) {
	ent->nextthink = level.time + FRAMETIME;

	if ( ent->wait < level.time ) {
		G_FreeEntity( ent );
	}

}

void hurt_use( gentity_t *self, gentity_t *other, gentity_t *activator ) {
	if ( self->touch ) {
		self->touch = NULL;
	} else {
		self->touch = hurt_touch;
	}

	if ( self->delay ) {
		self->nextthink = level.time + 50;
		self->think = hurt_think;
		self->wait = level.time + ( self->delay * 1000 );
	}
}

/*
==============
SP_trigger_hurt
==============
*/
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* GAME 43d00. Bind the real *N before exposing its native touch mask.
 * The noise and life belong to this brush, including when started off. */
static int Cod1SpawnHurt(gentity_t *e,const GscEntityRef *q){
    C1MultipleInput input;int index,count,noise;
    float life;
    if(!level.spawning||!G_Cod1EntitySameAllocation(q)||e!=g_entities+q->slot||
       !e->classname||strcmp(e->classname,"trigger_hurt")||!e->model||
       (unsigned)e->spawnflags>63u||e->think||e->nextthink||e->timestamp)return 0;
    G_Cod1TriggerInert(e);
    if(!Cod1MultipleCapture(&input,e)||(index=G_Cod1TriggerInlineIndex(input.model))<=0)return 0;
    count=G_Cod1TriggerModelCount(q);
    if(count<=index||!Cod1MultipleSame(&input,q,e,0,index))return 0;
    InitTrigger(e);
    if(!Cod1MultipleSame(&input,q,e,1,index))return 0;
    input.body=*e;
    noise=G_SoundIndex("world_hurt_me");
    if(noise<=0||noise>=MAX_SOUNDS||!Cod1MultipleSame(&input,q,e,0,index))return 0;
    G_SpawnFloat("life","0",&life);
    if(!isfinite(life)||!Cod1MultipleSame(&input,q,e,0,index))return 0;
    e->noise_index=noise;e->delay=life;
    if(!e->damage)e->damage=5;
    e->use=hurt_use;if(!(e->spawnflags&1))e->touch=hurt_touch;
    e->r.contents=(int)0x405c0008u;input.body=*e;
    trap_LinkEntity(e);
    return Cod1MultipleSame(&input,q,e,2,index)&&G_Cod1PathTriggerHurtBorn(e,q);
}
#endif
void SP_trigger_hurt( gentity_t *self ) {

	char    *life;
	float dalife;

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&level.spawning){
        GscEntityRef ref;
        gentity_t dispatch=*self;
        if(!G_Cod1EntityCapture(self,&ref))return;
        if(G_Cod1GscTestEntityEventsEnabled()){
            if(!G_Cod1EntitySameAllocation(&ref)||memcmp(self,&dispatch,sizeof(dispatch))||
               !Cod1SpawnHurt(self,&ref))
                G_Error("CoD trigger_hurt constructor lost inline brush or owner at slot %u",ref.slot);
            return;
        }
        if(!G_Cod1EntitySameAllocation(&ref)||memcmp(self,&dispatch,sizeof(dispatch)))return;
    }
#endif
	InitTrigger( self );

	self->noise_index = G_SoundIndex( "sound/world/hurt_me.wav" );

	if ( !self->damage ) {
		self->damage = 5;
	}

	self->r.contents = CONTENTS_TRIGGER;

	self->use = hurt_use;

	// link in to the world if starting active
	if ( !( self->spawnflags & 1 ) ) {
		//----(SA)	any reason this needs to be linked? (predicted?)
//		trap_LinkEntity (self);
		self->touch = hurt_touch;
	}

	G_SpawnString( "life", "0", &life );
	dalife = atof( life );
	self->delay = dalife;

}


/*
==============================================================================

timer

==============================================================================
*/


/*QUAKED func_timer (0.3 0.1 0.6) (-8 -8 -8) (8 8 8) START_ON
This should be renamed trigger_timer...
Repeatedly fires its targets.
Can be turned on or off by using.

"wait"			base time between triggering all targets, default is 1
"random"		wait variance, default is 0
so, the basic time between firing is a random time between
(wait - random) and (wait + random)

*/
void func_timer_think( gentity_t *self ) {
	G_UseTargets( self, self->activator );
	// set time before next firing
	self->nextthink = level.time + 1000 * ( self->wait + crandom() * self->random );
}

void func_timer_use( gentity_t *self, gentity_t *other, gentity_t *activator ) {
	self->activator = activator;

	// if on, turn it off
	if ( self->nextthink ) {
		self->nextthink = 0;
		return;
	}

	// turn it on
	func_timer_think( self );
}

void SP_func_timer( gentity_t *self ) {
	G_SpawnFloat( "random", "1", &self->random );
	G_SpawnFloat( "wait", "1", &self->wait );

	self->use = func_timer_use;
	self->think = func_timer_think;

	if ( self->random >= self->wait ) {
		self->random = self->wait - FRAMETIME;
		G_Printf( "func_timer at %s has random >= wait\n", vtos( self->s.origin ) );
	}

	if ( self->spawnflags & 1 ) {
		self->nextthink = level.time + FRAMETIME;
		self->activator = self;
	}

	self->r.svFlags = SVF_NOCLIENT;
}




//---- (SA) Wolf triggers


/*QUAKED trigger_once (.5 .5 .5) ? AI_Touch
Must be targeted at one or more entities.
Once triggered, this entity is destroyed
(you can actually do the same thing with trigger_multiple with a wait of -1)
*/
void SP_trigger_once( gentity_t *ent ) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(Cod1DispatchMultiple(ent))return;
#endif
	ent->wait   = -1;           // this will remove itself after one use
	ent->touch  = Touch_Multi;
	ent->use    = Use_Multi;

	InitTrigger( ent );
	trap_LinkEntity( ent );
}

//---- end

/*QUAKED trigger_deathCheck (.5 .5 .5) ? - GIBFLAG
GIBFLAG entity will never fire its target(s) if aiName entity was gibbed
aiName entity making alertentity call

this entity will test if aiName is in its volume

Must be targeted at one or more entities.
Once triggered, this entity is destroyed
*/
void SP_trigger_deathCheck( gentity_t *ent ) {
	VectorCopy( ent->s.angles, ent->s.angles2 );

	if ( !( ent->aiName ) ) {
		G_Error( "trigger_once_enabledeath does not have an aiName \n" );
	}

	ent->wait   = -1;           // this will remove itself after one use
	ent->AIScript_AlertEntity = Enable_Trigger_Touch;
	ent->use    = Use_Multi;

	InitTrigger( ent );

	trap_LinkEntity( ent );
}


/*QUAKED trigger_aidoor (.5 .5 .5) ?
These entities must be placed on all doors one for each side of the door
this will enable ai's to operate the door and help in preventing ai's and
the player from getting stuck when the door is deciding which way to open
*/

void trigger_aidoor_stayopen( gentity_t * ent, gentity_t * other, trace_t * trace ) {
	gentity_t *door;

	if ( other->client && other->health > 0 ) {
		if ( !ent->target || !( strlen( ent->target ) ) ) {
			// ent->target of "" will crash game in Q_stricmp()
			G_Printf( "trigger_aidoor at loc %s does not have a target\n", vtos( ent->s.origin ) );
			return;
		}

		door = G_Find( NULL, FOFS( targetname ), ent->target );

		if ( !door ) {
			G_Printf( "trigger_aidoor at loc %s cannot find target '%s'\n", vtos( ent->s.origin ), ent->target );
			return;
		}

		if ( door->moverState == MOVER_POS2ROTATE ) {     // door is in open state waiting to close keep it open
			door->nextthink = level.time + door->wait + 3000;
		}

//----(SA)	added
		if ( door->moverState == MOVER_POS2 ) {   // door is in open state waiting to close keep it open
			door->nextthink = level.time + door->wait + 3000;
		}
//----(SA)	end

		// Ridah, door isn't ready, find a free ai_marker, and wait there until it's open
		if ( other->r.svFlags & SVF_CASTAI ) {

			// we dont have keys, so assume we are not trying to get through this door
			if ( door->key > KEY_NONE /*&& door->key < KEY_NUM_KEYS*/ ) {  // door requires key
				return;
			}

			G_Activate( door, other );

			// if the door isn't currently opening for us, we should move out the way
			// Ridah, had to change this, since it was causing AI to wait at door when the door is open, and won't close because they are sitting on the aidoor brush
			// TTimo: gcc: suggest parentheses around && within ||
			//   woa this test gets a nasty look
			if (
				( door->grenadeFired > level.time ) ||
				(
					!(
						( door->activator == other ) &&
						( door->moverState != MOVER_POS1 ) &&
						( door->moverState != MOVER_POS1ROTATE )
						)
					&& ( door->moverState != MOVER_POS2ROTATE )
					&& ( door->moverState != MOVER_POS2 )
				)
				) {
				// if we aren't already heading for an ai_marker, look for one we can go to
				AICast_AIDoor_Touch( other, ent, door );
			}
		}
	}

}

void SP_trigger_aidoor( gentity_t *ent ) {
	if ( !ent->targetname ) {
		G_Printf( "trigger_aidoor at loc %s does not have a targetname for ai_marker assignments\n", vtos( ent->s.origin ) );
	}

	ent->touch = trigger_aidoor_stayopen;
	InitTrigger( ent );
	trap_LinkEntity( ent );
}


void gas_touch( gentity_t *ent, gentity_t *other, trace_t *trace ) {
	gentity_t       *traceEnt;
	trace_t tr;
	vec3_t dir;
	int damage = 1;

	if ( !other->client ) {
		return;
	}

	if ( ent->s.density == 5 ) {
		ent->touch = NULL;
		damage = 5;
	}

	trap_Trace( &tr, ent->r.currentOrigin, NULL, NULL, other->r.currentOrigin, ent->s.number, MASK_SHOT );

	if ( tr.surfaceFlags & SURF_NOIMPACT ) {
		return;
	}

	traceEnt = &g_entities[ tr.entityNum ];

	if ( traceEnt->aiSkin && strstr( traceEnt->aiSkin, "venom" ) ) {
		return;
	}

	if ( traceEnt->takedamage ) {

		VectorClear( dir );

		G_Damage( traceEnt, ent, ent, dir, tr.endpos,
				  damage, 0, MOD_POISONGAS );
	}
}

void gas_think( gentity_t *ent ) {
	gentity_t *tent;

	ent->count++;

	if ( ent->health < ent->count ) {
		ent->think = G_FreeEntity;
		if ( ent->s.density == 5 ) {
			ent->nextthink = level.time + FRAMETIME;
		} else {
			ent->nextthink = level.time + 3000;
		}
		return;
	}

	ent->r.maxs[0] = ent->r.maxs[1] = ent->r.maxs[2]++;
	ent->r.mins[0] = ent->r.mins[1] = ent->r.mins[2]--;

	ent->nextthink = level.time + FRAMETIME;

	tent = G_TempEntity( ent->r.currentOrigin, EV_SMOKE );
	VectorCopy( ent->r.currentOrigin, tent->s.origin );

	if ( ent->s.density == 5 ) {
		tent->s.time = 500;
		tent->s.time2 = 100;
		tent->s.density = 5;

		tent->s.angles2[0] = 8;
		tent->s.angles2[1] = 32;
	} else
	{
		tent->s.time = 5000;
		tent->s.time2 = 3000;
		tent->s.density = 5;

		tent->s.angles2[0] = 24;
		tent->s.angles2[1] = 96;
	}

	trap_LinkEntity( ent );
}

/*QUAKED test_gas (0 0.5 0) (-4 -4 -4) (4 4 4)
*/
void SP_gas( gentity_t *self ) {
	self->think = gas_think;
	self->nextthink = level.time + FRAMETIME;
	self->r.contents = CONTENTS_TRIGGER;
	self->touch = gas_touch;
	trap_LinkEntity( self );

	if ( !self->health ) {
		self->health = 100;
	}
}


// DHM - Nerve :: Multiplayer triggers

#define RED_FLAG 1
#define BLUE_FLAG 2

/*QUAKED trigger_flagonly (.5 .5 .5) ? RED_FLAG BLUE_FLAG
Player must be carrying the proper flag for it to trigger.
It will call the "death" function in the object's script.

"scriptName"	The object name in the script file

RED_FLAG -- only trigger if player is carrying red flag
BLUE_FLAG -- only trigger if player is carrying blue flag
*/

void Touch_flagonly( gentity_t *ent, gentity_t *other, trace_t *trace ) {

	if ( !other->client ) {
		return;
	}

	if ( ent->spawnflags & RED_FLAG && other->client->ps.powerups[ PW_REDFLAG ] ) {

		G_Script_ScriptEvent( ent, "death", "" );

		// Removes itself
		ent->touch = NULL;
		ent->nextthink = level.time + FRAMETIME;
		ent->think = G_FreeEntity;
	} else if ( ent->spawnflags & BLUE_FLAG && other->client->ps.powerups[ PW_BLUEFLAG ] )   {

		G_Script_ScriptEvent( ent, "death", "" );

		// Removes itself
		ent->touch = NULL;
		ent->nextthink = level.time + FRAMETIME;
		ent->think = G_FreeEntity;
	}
}

void SP_trigger_flagonly( gentity_t *ent ) {
	ent->touch  = Touch_flagonly;

	InitTrigger( ent );
	trap_LinkEntity( ent );
}



/*QUAKED trigger_objective_info (.5 .5 .5) ? AXIS_OBJECTIVE ALLIED_OBJECTIVE
Players in this field will see a message saying that they are near an objective.
You specify which objective it is with a number in "count"

  "count"		The objective number
  "track"		If this is specified, it will override the default message
*/
#define AXIS_OBJECTIVE      1
#define ALLIED_OBJECTIVE    2

void Touch_objective_info( gentity_t *ent, gentity_t *other, trace_t *trace ) {

	if ( other->timestamp > level.time ) {
		return;
	}

	other->timestamp = level.time + 4500;

	if ( ent->track ) {
		if ( ent->spawnflags & AXIS_OBJECTIVE ) {
			trap_SendServerCommand( other - g_entities, va( "oid 0 \"" S_COLOR_RED "You are near %s\n\"", ent->track ) );
		} else if ( ent->spawnflags & ALLIED_OBJECTIVE ) {
			trap_SendServerCommand( other - g_entities, va( "oid 1 \"" S_COLOR_BLUE "You are near %s\n\"", ent->track ) );
		} else {
			trap_SendServerCommand( other - g_entities, va( "oid -1 \"You are near %s\n\"", ent->track ) );
		}
	} else {
		if ( ent->spawnflags & AXIS_OBJECTIVE ) {
			trap_SendServerCommand( other - g_entities, va( "oid 0 \"" S_COLOR_RED "You are near objective #%i\n\"", ent->count ) );
		} else if ( ent->spawnflags & ALLIED_OBJECTIVE ) {
			trap_SendServerCommand( other - g_entities, va( "oid 1 \"" S_COLOR_BLUE "You are near objective #%i\n\"", ent->count ) );
		} else {
			trap_SendServerCommand( other - g_entities, va( "oid -1 \"You are near objective #%i\n\"", ent->count ) );
		}
	}

}

void SP_trigger_objective_info( gentity_t *ent ) {
	ent->touch  = Touch_objective_info;

	InitTrigger( ent );
	trap_LinkEntity( ent );
}


// dhm - end

int G_Cod1SignThreadCurrent(const GscEntityRef *ref,uint64_t birth) {
    return ref && birth && birth==ref->generation && !level.spawning && !level.restarted &&
           G_Cod1MapEntities() && G_Cod1EntityHost()->validate(NULL,ref) && Cod1LookAtSame(ref);
}
