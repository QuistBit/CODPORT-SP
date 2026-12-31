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

/*
 * name:		sv_init.c
 *
 * desc:
 *
*/

#include "server.h"
#include "sv_cod1_local_clock_api.h"
#include "sv_cod1_shared_api.h"
#include "../qcommon/cod1_load_profile.h"
#include <stdint.h>
#include <stdlib.h>

/*
===============
SV_SetConfigstring

===============
*/
void SV_SetConfigstring( int index, const char *val ) {
	int len, i;
	int maxChunkSize = MAX_STRING_CHARS - 24;
	client_t    *client;

	if ( index < 0 || index >= MAX_CONFIGSTRINGS ) {
		Com_Error( ERR_DROP, "SV_SetConfigstring: bad index %i\n", index );
	}

	if ( !val ) {
		val = "";
	}

	// don't bother broadcasting an update if no change
	if ( !strcmp( val, sv.configstrings[ index ] ) ) {
		return;
	}

	// change the string in sv
	Z_Free( sv.configstrings[index] );
	sv.configstrings[index] = CopyString( val );

	// send it to all the clients if we aren't
	// spawning a new server
	if ( sv.state == SS_GAME || sv.restarting ) {
//		SV_SendServerCommand( NULL, "cs %i \"%s\"\n", index, val );

		// send the data to all relevent clients
		for ( i = 0, client = svs.clients; i < sv_maxclients->integer ; i++, client++ ) {
			if ( client->state < CS_PRIMED ) {
				continue;
			}
			// do not always send server info to all clients
			if ( index == CS_SERVERINFO && client->gentity && ( client->gentity->r.svFlags & SVF_NOSERVERINFO ) ) {
				continue;
			}

			// RF, don't send to bot/AI
			if ( client->gentity && ( client->gentity->r.svFlags & SVF_CASTAI ) ) {
				continue;
			}

//			SV_SendServerCommand( client, "cs %i \"%s\"\n", index, val );

			len = strlen( val );
			if ( len >= maxChunkSize ) {
				int sent = 0;
				int remaining = len;
				char    *cmd;
				char buf[MAX_STRING_CHARS];

				while ( remaining > 0 ) {
					if ( sent == 0 ) {
						cmd = "bcs0";
					} else if ( remaining < maxChunkSize )    {
						cmd = "bcs2";
					} else {
						cmd = "bcs1";
					}
					Q_strncpyz( buf, &val[sent], maxChunkSize );

					SV_SendServerCommand( client, "%s %i \"%s\"\n", cmd, index, buf );

					sent += ( maxChunkSize - 1 );
					remaining -= ( maxChunkSize - 1 );
				}
			} else {
				// standard cs, just send it
				SV_SendServerCommand( client, "cs %i \"%s\"\n", index, val );
			}
		}
	}
}



/*
===============
SV_GetConfigstring

===============
*/
#include "sv_cod1_localized_map.inc"

#include "sv_cod1_hud_marker.inc"

void SV_GetConfigstring( int index, char *buffer, int bufferSize ) {
	if ( bufferSize < 1 ) {
		Com_Error( ERR_DROP, "SV_GetConfigstring: bufferSize == %i", bufferSize );
	}
	if ( index < 0 || index >= MAX_CONFIGSTRINGS ) {
		Com_Error( ERR_DROP, "SV_GetConfigstring: bad index %i\n", index );
	}
	if ( !sv.configstrings[index] ) {
		buffer[0] = 0;
		return;
	}

	Q_strncpyz( buffer, sv.configstrings[index], bufferSize );
}


/*
===============
SV_SetUserinfo

===============
*/
void SV_SetUserinfo( int index, const char *val ) {
	if ( index < 0 || index >= sv_maxclients->integer ) {
		Com_Error( ERR_DROP, "SV_SetUserinfo: bad index %i\n", index );
	}

	if ( !val ) {
		val = "";
	}

	Q_strncpyz( svs.clients[index].userinfo, val, sizeof( svs.clients[ index ].userinfo ) );
	Q_strncpyz( svs.clients[index].name, Info_ValueForKey( val, "name" ), sizeof( svs.clients[index].name ) );
}



/*
===============
SV_GetUserinfo

===============
*/
void SV_GetUserinfo( int index, char *buffer, int bufferSize ) {
	if ( bufferSize < 1 ) {
		Com_Error( ERR_DROP, "SV_GetUserinfo: bufferSize == %i", bufferSize );
	}
	if ( index < 0 || index >= sv_maxclients->integer ) {
		Com_Error( ERR_DROP, "SV_GetUserinfo: bad index %i\n", index );
	}
	Q_strncpyz( buffer, svs.clients[ index ].userinfo, bufferSize );
}


/*
================
SV_CreateBaseline

Entity baselines are used to compress non-delta messages
to the clients -- only the fields that differ from the
baseline will be transmitted
================
*/
void SV_CreateBaseline( void ) {
	sharedEntity_t *svent;
	int entnum;

	for ( entnum = 1; entnum < sv.num_entities ; entnum++ ) {
		svent = SV_GentityNum( entnum );
		if ( !svent->r.linked ) {
			continue;
		}
		svent->s.number = entnum;

		//
		// A server-only marker is never a snapshot member. Do not send
		// hundreds of unused positions in the mandatory SP gamestate.
		// If it becomes visible later both endpoints use the null baseline.
		if ( sv_gametype->integer == GT_SINGLE_PLAYER && (svent->r.svFlags & SVF_NOCLIENT) ) {
			Com_Memset( &sv.svEntities[entnum].baseline, 0, sizeof( entityState_t ) );
			continue;
		}
		sv.svEntities[entnum].baseline = svent->s;
	}
}


/*
===============
SV_BoundMaxClients

===============
*/
void SV_BoundMaxClients( int minimum ) {
	// get the current maxclients value
	Cvar_Get( "sv_maxclients", "8", 0 );

	sv_maxclients->modified = qfalse;

	if ( sv_maxclients->integer < minimum ) {
		Cvar_Set( "sv_maxclients", va( "%i", minimum ) );
	} else if ( sv_maxclients->integer > MAX_CLIENTS ) {
		Cvar_Set( "sv_maxclients", va( "%i", MAX_CLIENTS ) );
	}
}

/*
===============
SV_InitReliableCommandsForClient
===============
*/
void SV_InitReliableCommandsForClient( client_t *cl, int commands ) {
	if ( !commands ) {
		Com_Memset( &cl->reliableCommands, 0, sizeof( cl->reliableCommands ) );
	}
	//
	cl->reliableCommands.bufSize = commands * RELIABLE_COMMANDS_CHARS;
	cl->reliableCommands.buf = Z_Malloc( cl->reliableCommands.bufSize );
	cl->reliableCommands.commandLengths = Z_Malloc( commands * sizeof( *cl->reliableCommands.commandLengths ) );
	cl->reliableCommands.commands = Z_Malloc( commands * sizeof( *cl->reliableCommands.commands ) );
	//
	cl->reliableCommands.rover = cl->reliableCommands.buf;
}

/*
===============
SV_InitReliableCommands
===============
*/
void SV_InitReliableCommands( client_t *clients ) {
	int i;
	client_t *cl;

	if ( sv_gametype->integer == GT_SINGLE_PLAYER ) {
		// single player
		// init the actual player
		SV_InitReliableCommandsForClient( clients, MAX_SERVER_COMMANDS );
		// all others can only be bots, so are not required
		for ( i = 1, cl = &clients[1]; i < sv_maxclients->integer; i++, cl++ ) {
			SV_InitReliableCommandsForClient( cl, MAX_SERVER_COMMANDS );  // TODO, make 0's
		}
	} else {
		// multiplayer
		for ( i = 0, cl = clients; i < sv_maxclients->integer; i++, cl++ ) {
			SV_InitReliableCommandsForClient( clients, MAX_SERVER_COMMANDS );
		}
	}
}

/*
===============
SV_FreeReliableCommandsForClient
===============
*/
void SV_FreeReliableCommandsForClient( client_t *cl ) {
	if ( !cl->reliableCommands.bufSize ) {
		return;
	}
	Z_Free( cl->reliableCommands.buf );
	Z_Free( cl->reliableCommands.commandLengths );
	Z_Free( cl->reliableCommands.commands );
	//
	Com_Memset( &cl->reliableCommands, 0, sizeof( cl->reliableCommands ) );
}

/*
===============
SV_GetReliableCommand
===============
*/
char *SV_GetReliableCommand( client_t *cl, int index ) {
	static char *nullStr = "";
	if ( !cl->reliableCommands.bufSize ) {
		return nullStr;
	}
	//
	if ( !cl->reliableCommands.commandLengths[index] ) {
		return nullStr;
	}
	//
	return cl->reliableCommands.commands[index];
}

/*
===============
SV_AddReliableCommand
===============
*/
typedef struct {
	int start, end, slot;
} svReliableSpan_t;

static int QDECL SV_ReliableSpanOrder( const void *a, const void *b ) {
	const svReliableSpan_t *left = a, *right = b;
	return ( left->start > right->start ) - ( left->start < right->start );
}

/* R128: find a complete free allocation, including the terminating byte.
 * Pointer/length metadata defines occupied spans, including empty commands.
 * A failed search never moves the rover or overwrites a pending/ACK string. */
qboolean SV_AddReliableCommand( client_t *cl, int index, const char *cmd ) {
	svReliableSpan_t spans[MAX_SERVER_COMMANDS];
	int i, pass, count = 0, sorted = 1, start, chosen = -1;
	size_t length;
	uintptr_t begin, limit, pointer;
	char *old;
	int oldLength;

	if ( !cl || !cmd || index < 0 || index >= MAX_SERVER_COMMANDS ||
		 !cl->reliableCommands.buf || cl->reliableCommands.bufSize <= 0 ||
		 !cl->reliableCommands.commands || !cl->reliableCommands.commandLengths ) {
		return qfalse;
	}
	length = strlen( cmd );
	if ( length >= (size_t)cl->reliableCommands.bufSize ) {
		return qfalse;
	}
	begin = (uintptr_t)cl->reliableCommands.buf;
	if ( (uintptr_t)cl->reliableCommands.bufSize > UINTPTR_MAX - begin ) {
		return qfalse;
	}
	limit = begin + (uintptr_t)cl->reliableCommands.bufSize;
	pointer = (uintptr_t)cl->reliableCommands.rover;
	if ( pointer < begin || pointer > limit ||
		 length + 1 > UINTPTR_MAX - (uintptr_t)cmd ||
		 ( (uintptr_t)cmd < limit && begin < (uintptr_t)cmd + length + 1 ) ) {
		return qfalse;
	}
	/* Validate every stored interval before searching.  All engine allocation
	 * sites provide MAX_SERVER_COMMANDS metadata slots. */
	for ( i = 0; i < MAX_SERVER_COMMANDS; i++ ) {
		int n = cl->reliableCommands.commandLengths[i];
		pointer = (uintptr_t)cl->reliableCommands.commands[i];
		if ( !pointer ) {
			if ( n ) return qfalse;
			continue;
		}
		if ( n < 0 || pointer < begin || pointer >= limit ||
			 (uintptr_t)n >= limit - pointer ) {
			return qfalse;
		}
		spans[count].start = (int)( pointer - begin );
		spans[count].end = spans[count].start + n + 1;
		spans[count].slot = i;
		if ( count && spans[count-1].start > spans[count].start ) sorted = 0;
		count++;
	}

	/* Startup normally appends in slot order. After wrap or replacement,
	 * order only this local view. Validate the entire arena, including the
	 * replaced slot, before allowing a single byte to change. */
	if ( !sorted ) qsort( spans, count, sizeof( spans[0] ), SV_ReliableSpanOrder );
	for ( i = 1; i < count; i++ ) {
		if ( spans[i].start < spans[i-1].end ) return qfalse;
	}
	for ( pass = 0; pass < 2 && chosen < 0; pass++ ) {
		start = pass ? 0 : (int)( (uintptr_t)cl->reliableCommands.rover - begin );
		for ( i = 0; i < count; i++ ) {
			if ( spans[i].slot == index || spans[i].end <= start ) continue;
			if ( (size_t)start + length + 1 <= (size_t)spans[i].start ) break;
			start = spans[i].end;
		}
		if ( (size_t)start + length + 1 <= (size_t)cl->reliableCommands.bufSize ) chosen = start;
	}
	if ( chosen < 0 ) return qfalse;

	old = cl->reliableCommands.commands[index];
	oldLength = cl->reliableCommands.commandLengths[index];
	if ( old ) memset( old, 0, (size_t)oldLength + 1 );
	cl->reliableCommands.commands[index] = cl->reliableCommands.buf + chosen;
	memcpy( cl->reliableCommands.commands[index], cmd, length + 1 );
	cl->reliableCommands.commandLengths[index] = (int)length;
	cl->reliableCommands.rover = cl->reliableCommands.commands[index] + length + 1;
	return qtrue;
}

/*
===============
SV_FreeAcknowledgedReliableCommands
===============
*/
void SV_FreeAcknowledgedReliableCommands( client_t *cl ) {
	int ack, realAck;
	//
	if ( !cl->reliableCommands.bufSize ) {
		return;
	}
	//
	realAck = ( cl->reliableAcknowledge ) & ( MAX_SERVER_COMMANDS - 1 );
	// move backwards one command, since we need the most recently acknowledged
	// command for netchan decoding
	ack = ( cl->reliableAcknowledge - 1 ) & ( MAX_SERVER_COMMANDS - 1 );
	//
	if ( !cl->reliableCommands.commands[ack] ) {
		return; // no new commands acknowledged
	}
	//
	while ( cl->reliableCommands.commands[ack] ) {
		// clear the string
		memset( cl->reliableCommands.commands[ack], 0, cl->reliableCommands.commandLengths[ack] );
		// clear the pointer
		cl->reliableCommands.commands[ack] = NULL;
		cl->reliableCommands.commandLengths[ack] = 0;
		// move the the previous command
		ack--;
		if ( ack < 0 ) {
			ack = ( MAX_SERVER_COMMANDS - 1 );
		}
		if ( ack == realAck ) {
			// never free the actual most recently acknowledged command
			break;
		}
	}
}

/* A dense SP opening can exceed the old local ring in a single frame.
 * Retain complete states for deltas, independently of client count. */
static int SV_SnapshotEntityCapacity( void ) {
	if ( sv_gametype->integer == GT_SINGLE_PLAYER ) return 4 * MAX_GENTITIES;
	return sv_maxclients->integer * (com_dedicated->integer ? PACKET_BACKUP : 4) * 64;
}

/*
===============
SV_Startup

Called when a host starts a map when it wasn't running
one before.  Successive map or map_restart commands will
NOT cause this to be called, unless the game is exited to
the menu system first.
===============
*/
void SV_Startup( void ) {
	if ( svs.initialized ) {
		Com_Error( ERR_FATAL, "SV_Startup: svs.initialized" );
	}
	SV_BoundMaxClients( 1 );

#ifdef ZONECLIENTS
	svs.clients = Z_Malloc( sizeof( client_t ) * sv_maxclients->integer );
#else
	// RF, avoid trying to allocate large chunk on a fragmented zone
	svs.clients = calloc( sizeof( client_t ) * sv_maxclients->integer, 1 );
	if ( !svs.clients ) {
		Com_Error( ERR_FATAL, "SV_Startup: unable to allocate svs.clients" );
	}
#endif
//	SV_InitReliableCommands( svs.clients );	// RF

	svs.numSnapshotEntities = SV_SnapshotEntityCapacity();
	svs.initialized = qtrue;

	Cvar_Set( "sv_running", "1" );
}


/*
==================
SV_ChangeMaxClients
==================
*/
void SV_ChangeMaxClients( void ) {
	int oldMaxClients;
	int i;
	client_t    *oldClients;
	int count;

	// get the highest client number in use
	count = 0;
	for ( i = 0 ; i < sv_maxclients->integer ; i++ ) {
		if ( svs.clients[i].state >= CS_CONNECTED ) {
			if ( i > count ) {
				count = i;
			}
		}
	}
	count++;

	oldMaxClients = sv_maxclients->integer;
	// never go below the highest client number in use
	SV_BoundMaxClients( count );
	// if still the same
	if ( sv_maxclients->integer == oldMaxClients ) {
		return;
	}

	// RF, free reliable commands for clients outside the NEW maxclients limit
	if ( oldMaxClients > sv_maxclients->integer ) {
		for ( i = sv_maxclients->integer ; i < oldMaxClients ; i++ ) {
			SV_FreeReliableCommandsForClient( &svs.clients[i] );
		}
	}

	oldClients = Hunk_AllocateTempMemory( count * sizeof( client_t ) );
	// copy the clients to hunk memory
	for ( i = 0 ; i < count ; i++ ) {
		if ( svs.clients[i].state >= CS_CONNECTED ) {
			oldClients[i] = svs.clients[i];
		} else {
			Com_Memset( &oldClients[i], 0, sizeof( client_t ) );
		}
	}

	// free old clients arrays
#ifdef ZONECLIENTS
	Z_Free( svs.clients );
#else
	free( svs.clients );    // RF, avoid trying to allocate large chunk on a fragmented zone
#endif

	// allocate new clients
#ifdef ZONECLIENTS
	svs.clients = Z_Malloc( sv_maxclients->integer * sizeof( client_t ) );
#else
	// RF, avoid trying to allocate large chunk on a fragmented zone
	svs.clients = calloc( sizeof( client_t ) * sv_maxclients->integer, 1 );
	if ( !svs.clients ) {
		Com_Error( ERR_FATAL, "SV_Startup: unable to allocate svs.clients" );
	}
#endif

	Com_Memset( svs.clients, 0, sv_maxclients->integer * sizeof( client_t ) );

	// copy the clients over
	for ( i = 0 ; i < count ; i++ ) {
		if ( oldClients[i].state >= CS_CONNECTED ) {
			svs.clients[i] = oldClients[i];
		}
	}

	// free the old clients on the hunk
	Hunk_FreeTempMemory( oldClients );

	// allocate new snapshot entities
	svs.numSnapshotEntities = SV_SnapshotEntityCapacity();

	// RF, allocate reliable commands for newly created client slots
	if ( oldMaxClients < sv_maxclients->integer ) {
		if ( sv_gametype->integer == GT_SINGLE_PLAYER ) {
			for ( i = oldMaxClients ; i < sv_maxclients->integer ; i++ ) {
				// must be an AI slot
				SV_InitReliableCommandsForClient( &svs.clients[i], 0 );
			}
		} else {
			for ( i = oldMaxClients ; i < sv_maxclients->integer ; i++ ) {
				SV_InitReliableCommandsForClient( &svs.clients[i], MAX_SERVER_COMMANDS );
			}
		}
	}
}


/*
====================
SV_SetExpectedHunkUsage

  Sets com_expectedhunkusage, so the client knows how to draw the percentage bar
====================
*/
void SV_SetExpectedHunkUsage( char *mapname ) {
	int handle;
	char *memlistfile = "hunkusage.dat";
	char *buf;
	char *buftrav;
	char *token;
	int len;

	len = FS_FOpenFileByMode( memlistfile, &handle, FS_READ );
	if ( len >= 0 ) { // the file exists, so read it in, strip out the current entry for this map, and save it out, so we can append the new value

		buf = (char *)Z_Malloc( len + 1 );
		memset( buf, 0, len + 1 );

		FS_Read( (void *)buf, len, handle );
		FS_FCloseFile( handle );

		// now parse the file, filtering out the current map
		buftrav = buf;
		while ( ( token = COM_Parse( &buftrav ) ) && token[0] ) {
			if ( !Q_strcasecmp( token, mapname ) ) {
				// found a match
				token = COM_Parse( &buftrav );  // read the size
				if ( token && token[0] ) {
					// this is the usage
					Cvar_Set( "com_expectedhunkusage", token );
					Z_Free( buf );
					return;
				}
			}
		}

		Z_Free( buf );
	}
	// just set it to a negative number,so the cgame knows not to draw the percent bar
	Cvar_Set( "com_expectedhunkusage", "-1" );
}

/*
================
SV_ClearServer
================
*/
void SV_ClearServer( void ) {
	int i;
	SV_Cod1LocalizedClearMap();

	for ( i = 0 ; i < MAX_CONFIGSTRINGS ; i++ ) {
		if ( sv.configstrings[i] ) {
			Z_Free( sv.configstrings[i] );
		}
	}
	Com_Memset( &sv, 0, sizeof( sv ) );
}

/*
================
SV_TouchCGame

  touch the cgame.vm so that a pure client can load it if it's in a seperate pk3
================
*/
void SV_TouchCGame( void ) {
	fileHandle_t f;
	char filename[MAX_QPATH];

	Com_sprintf( filename, sizeof( filename ), "vm/%s.qvm", "cgame" );
	FS_FOpenFileRead( filename, &f, qfalse );
	if ( f ) {
		FS_FCloseFile( f );
	}
}

#ifdef SV_COD1_CAMPAIGN_HANDOFF
/* A fresh benchmark can replay the phase of a map loaded after another
 * mission. Start the server clock once, before GAME observes it. Never
 * skip a tick or alter a live server, a restored game or manual play. */
static int SV_ActorBenchmarkClock( const char *map, int current ) {
    const char *p;
    int n = 0, offset = 0;
    if ( current || !map || strcmp( map, "actor_benchmark" ) ||
         !sv_gametype || sv_gametype->integer != GT_SINGLE_PLAYER ||
         Cvar_VariableIntegerValue( "savegame_loading" ) ||
         Cvar_VariableIntegerValue( "ab_batch" ) != 1 ||
         Cvar_VariableIntegerValue( "ab_exit" ) != 1 ) {
        return 0;
    }
    p = Cvar_VariableString( "ab_clockOffset" );
    if ( !p ) {
        return 0;
    }
    while ( *p ) {
        if ( ++n > 7 || *p < '0' || *p > '9' ) {
            return 0;
        }
        offset = offset * 10 + *p++ - '0';
    }
    return offset <= 3600000 && !( offset % 50 ) ? offset : 0;
}
#endif

/*
================
SV_SpawnServer

Change the server to a new map, taking all connected
clients along with it.
Campaign map restarts also need a full spawn.
================
*/
static void SV_SpawnWorld( char *server, qboolean killBots, qboolean campaignRestart, unsigned entry );

void SV_SpawnServer( char *server, qboolean killBots ) {
	SV_SpawnWorld( server, killBots, qfalse, 0 );
}

#ifdef SV_COD1_CAMPAIGN_HANDOFF
void SV_Cod1CampaignRestart( char *server ) {
	SV_SpawnWorld( server, qtrue, qtrue, 0 );
}

void SV_Cod1MissionLaunch( char *server, unsigned entry ) {
	SV_SpawnWorld( server, qtrue, qfalse, entry );
}
#endif

static void SV_SpawnWorld( char *server, qboolean killBots, qboolean campaignRestart, unsigned entry ) {
#ifdef SV_COD1_CAMPAIGN_HANDOFF
    unsigned campaignReceipt;
#endif
	int i;
	int checksum;
	qboolean isBot;
	char systemInfo[MAX_INFO_STRING];
	const char  *p;
	cod1LoadProfile_t loadProfile;

	Cod1LoadProfileBegin( &loadProfile );

	// Ridah, enforce maxclients in single player, so there is enough room for AI characters
	{
		static cvar_t   *g_gametype, *bot_enable;

		// Rafael gameskill
		static cvar_t   *g_gameskill;

		if ( !g_gameskill ) {
			g_gameskill = Cvar_Get( "g_gameskill", "2", CVAR_SERVERINFO | CVAR_LATCH | CVAR_ARCHIVE );     // (SA) new default '2' (was '1')
		}
		// done

		if ( !g_gametype ) {
			g_gametype = Cvar_Get( "g_gametype", "0", CVAR_SERVERINFO | CVAR_LATCH | CVAR_ARCHIVE );
		}
		if ( !bot_enable ) {
			bot_enable = Cvar_Get( "bot_enable", "1", CVAR_LATCH );
		}
		if ( g_gametype->integer == 2 ) {
			if ( sv_maxclients->latchedString ) {
				// it's been modified, so grab the new value
				Cvar_Get( "sv_maxclients", "8", 0 );
			}
			if ( sv_maxclients->integer < MAX_CLIENTS ) {
				Cvar_SetValue( "sv_maxclients", MAX_SP_CLIENTS );
			}
			if ( !bot_enable->integer ) {
				Cvar_Set( "bot_enable", "1" );
			}
		}
	}
	// done.

	// shut down the existing game if it is running
#ifdef SV_COD1_CAMPAIGN_HANDOFF
    campaignReceipt=entry?entry:(campaignRestart?SV_Cod1CampaignRetake(server):SV_Cod1CampaignTake(server));
#endif
	SV_ShutdownGameProgs();
	Cod1LoadProfileMark( &loadProfile, "game_shutdown" );

	Com_Printf( "------ Server Initialization ------\n" );
	Com_Printf( "Server: %s\n",server );

	// if not running a dedicated server CL_MapLoading will connect the client to the server
	// also print some status stuff
	CL_MapLoading();
	Cod1LoadProfileMark( &loadProfile, "client_map_loading" );

	// make sure all the client stuff is unloaded
	CL_ShutdownAll();

	// clear the whole hunk because we're (re)loading the server
	Hunk_Clear();
	Cod1LoadProfileMark( &loadProfile, "client_shutdown_hunk_clear" );

//	// clear collision map data		// (SA) NOTE: TODO: used in missionpack
//	CM_ClearMap();

	// wipe the entire per-level structure
	SV_ClearServer();

	// allocate empty config strings
	for ( i = 0 ; i < MAX_CONFIGSTRINGS ; i++ ) {
		sv.configstrings[i] = CopyString( "" );
	}

	// init client structures and svs.numSnapshotEntities
	if ( !Cvar_VariableValue( "sv_running" ) ) {
		SV_Startup();
	} else {
		// check for maxclients change
		if ( sv_maxclients->modified ) {
			SV_ChangeMaxClients();
		}
	}

	// clear pak references
	FS_ClearPakReferences( 0 );

	// allocate the snapshot entities on the hunk
	svs.snapshotEntities = Hunk_Alloc( sizeof( entityState_t ) * svs.numSnapshotEntities, h_high );
	svs.nextSnapshotEntities = 0;

	// toggle the server bit so clients can detect that a
	// server has changed
	svs.snapFlagServerBit ^= SNAPFLAG_SERVERCOUNT;

	// set nextmap to the same map, but it may be overriden
	// by the game startup or another console command
	Cvar_Set( "nextmap", "map_restart 0" );
//	Cvar_Set( "nextmap", va("map %s", server) );

	// Ridah
	if ( sv_gametype->integer == GT_SINGLE_PLAYER ) {
		SV_SetExpectedHunkUsage( va( "maps/%s.bsp", server ) );
	} else {
		// just set it to a negative number,so the cgame knows not to draw the percent bar
		Cvar_Set( "com_expectedhunkusage", "-1" );
	}

	// make sure we are not paused
	Cvar_Set( "cl_paused", "0" );

	// get a new checksum feed and restart the file system
	srand( Sys_Milliseconds() );
	sv.checksumFeed = ( ( (int) rand() << 16 ) ^ rand() ) ^ Sys_Milliseconds();
	FS_Restart( sv.checksumFeed );
	Cod1LoadProfileMark( &loadProfile, "server_setup_fs_restart" );

	CM_LoadMap( va( "maps/%s.bsp", server ), qfalse, &checksum );
	Cod1LoadProfileMark( &loadProfile, "collision_load" );

	// set serverinfo visible name
	Cvar_Set( "mapname", server );

	Cvar_Set( "sv_mapChecksum", va( "%i",checksum ) );

	// serverid should be different each time
	sv.serverId = com_frameTime;
	sv.restartedServerId = sv.serverId;
	Cvar_Set( "sv_serverid", va( "%i", sv.serverId ) );

	// clear physics interaction links
	SV_ClearWorld();

	// media configstring setting should be done during
	// the loading stage, so connected clients don't have
	// to load during actual gameplay
	sv.state = SS_LOADING;

	// load and spawn all other entities
#ifdef SV_COD1_CAMPAIGN_HANDOFF
    {
        int offset = SV_ActorBenchmarkClock( server, svs.time );
        if ( offset ) {
            svs.time = offset;
            Com_Printf( "[ActorBench] clock offset=%d\n", offset );
        }
    }
#endif
	SV_InitGameProgs();
#ifdef SV_COD1_CAMPAIGN_HANDOFF
    SV_Cod1CampaignArrive(server,campaignReceipt);
#endif
	Cod1LoadProfileMark( &loadProfile, "world_setup_game_init" );

	// don't allow a map_restart if game is modified
	sv_gametype->modified = qfalse;

	// run a few frames to allow everything to settle
	for ( i = 0 ; i < 3 ; i++ ) {
		VM_Call( gvm, GAME_RUN_FRAME, svs.time );
		SV_BotFrame( svs.time );
		svs.time += 100;
	}

	// create a baseline for more efficient communications
	SV_CreateBaseline();
	Cod1LoadProfileMark( &loadProfile, "settle_baseline" );

	for ( i = 0 ; i < sv_maxclients->integer ; i++ ) {
		// send the new gamestate to all connected clients
		if ( svs.clients[i].state >= CS_CONNECTED ) {
			char    *denied;

			if ( svs.clients[i].netchan.remoteAddress.type == NA_BOT ) {
				if ( killBots || Cvar_VariableValue( "g_gametype" ) == GT_SINGLE_PLAYER ) {
					SV_DropClient( &svs.clients[i], " gametype is Single Player" );      //DAJ added message
					continue;
				}
				isBot = qtrue;
			} else {
				isBot = qfalse;
			}

			// connect the client again
			denied = VM_ExplicitArgPtr( gvm, VM_Call( gvm, GAME_CLIENT_CONNECT, i, qfalse, isBot ) );   // firstTime = qfalse
			if ( denied ) {
				// this generally shouldn't happen, because the client
				// was connected before the level change
				SV_DropClient( &svs.clients[i], denied );
			} else {
				if ( !isBot ) {
					// when we get the next packet from a connected client,
					// the new gamestate will be sent
					svs.clients[i].state = CS_CONNECTED;
				} else {
					client_t        *client;
					sharedEntity_t  *ent;

					client = &svs.clients[i];
					client->state = CS_ACTIVE;
					ent = SV_GentityNum( i );
					ent->s.number = i;
					client->gentity = ent;

					client->deltaMessage = -1;
					client->nextSnapshotTime = svs.time;    // generate a snapshot immediately

					VM_Call( gvm, GAME_CLIENT_BEGIN, i );
				}
			}
		}
	}

	Cod1LoadProfileMark( &loadProfile, "client_reconnect" );
	// run another frame to allow things to look at all the players
	VM_Call( gvm, GAME_RUN_FRAME, svs.time );
	SV_BotFrame( svs.time );
	SV_LocalClockSettle();

	if ( sv_pure->integer ) {
		// the server sends these to the clients so they will only
		// load pk3s also loaded at the server
		p = FS_LoadedPakChecksums();
		Cvar_Set( "sv_paks", p );
		if ( strlen( p ) == 0 ) {
			Com_Printf( "WARNING: sv_pure set but no PK3 files loaded\n" );
		}
		p = FS_LoadedPakNames();
		Cvar_Set( "sv_pakNames", p );

		// if a dedicated pure server we need to touch the cgame because it could be in a
		// seperate pk3 file and the client will need to load the latest cgame.qvm
		if ( com_dedicated->integer ) {
			SV_TouchCGame();
		}
	} else {
		Cvar_Set( "sv_paks", "" );
		Cvar_Set( "sv_pakNames", "" );
	}
	// the server sends these to the clients so they can figure
	// out which pk3s should be auto-downloaded
	p = FS_ReferencedPakChecksums();
	Cvar_Set( "sv_referencedPaks", p );
	p = FS_ReferencedPakNames();
	Cvar_Set( "sv_referencedPakNames", p );

	// save systeminfo and serverinfo strings
	Q_strncpyz( systemInfo, Cvar_InfoString_Big( CVAR_SYSTEMINFO ), sizeof( systemInfo ) );
	cvar_modifiedFlags &= ~CVAR_SYSTEMINFO;
	SV_SetConfigstring( CS_SYSTEMINFO, systemInfo );

	SV_SetConfigstring( CS_SERVERINFO, Cvar_InfoString( CVAR_SERVERINFO ) );
	cvar_modifiedFlags &= ~CVAR_SERVERINFO;

	// any media configstring setting now should issue a warning
	// and any configstring changes should be reliably transmitted
	// to all clients
	sv.state = SS_GAME;

	// send a heartbeat now so the master will get up to date info
	SV_Heartbeat_f();

	Hunk_SetMark();
	Cod1LoadProfileMark( &loadProfile, "final_frame_serverinfo" );
	Cod1LoadProfileReport( &loadProfile, "server_spawn", server );

	Com_Printf( "-----------------------------------\n" );

	/* MrE: 2000-09-13: now called in CL_DownloadsComplete
	// don't call when running dedicated
	if ( !com_dedicated->integer ) {
		// note that this is called after setting the hunk mark with Hunk_SetMark
		CL_StartHunkUsers();
	}
	*/
}


/*
===============
SV_Init

Only called at main exe startup, not for each game
===============
*/
void SV_BotInitBotLib( void );

void SV_Init( void ) {
	SV_AddOperatorCommands();

	// serverinfo vars
	Cvar_Get( "dmflags", "0", CVAR_SERVERINFO );
	Cvar_Get( "fraglimit", "20", CVAR_SERVERINFO );
	Cvar_Get( "timelimit", "0", CVAR_SERVERINFO );
	sv_gametype = Cvar_Get( "g_gametype", "0", CVAR_SERVERINFO | CVAR_LATCH );

	// Rafael gameskill
	sv_gameskill = Cvar_Get( "g_gameskill", "1", CVAR_SERVERINFO | CVAR_LATCH );
	// done
	// Resume Game needs the last successfully committed save across launches.
	Cvar_Get( "g_lastSaveGame", "", CVAR_ARCHIVE );
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	SV_Cod1MissionInit();
#endif

	Cvar_Get( "sv_keywords", "", CVAR_SERVERINFO );
	Cvar_Get( "protocol", va( "%i", PROTOCOL_VERSION ), CVAR_SERVERINFO | CVAR_ROM );
	sv_mapname = Cvar_Get( "mapname", "nomap", CVAR_SERVERINFO | CVAR_ROM );
	sv_privateClients = Cvar_Get( "sv_privateClients", "0", CVAR_SERVERINFO );
	sv_hostname = Cvar_Get( "sv_hostname", "noname", CVAR_SERVERINFO | CVAR_ARCHIVE );
	sv_maxclients = Cvar_Get( "sv_maxclients", "8", CVAR_SERVERINFO | CVAR_LATCH );
	sv_maxRate = Cvar_Get( "sv_maxRate", "0", CVAR_ARCHIVE | CVAR_SERVERINFO );
	sv_minPing = Cvar_Get( "sv_minPing", "0", CVAR_ARCHIVE | CVAR_SERVERINFO );
	sv_maxPing = Cvar_Get( "sv_maxPing", "0", CVAR_ARCHIVE | CVAR_SERVERINFO );
	sv_floodProtect = Cvar_Get( "sv_floodProtect", "1", CVAR_ARCHIVE | CVAR_SERVERINFO );
	sv_allowAnonymous = Cvar_Get( "sv_allowAnonymous", "0", CVAR_SERVERINFO );

	// systeminfo
	Cvar_Get( "sv_cheats", "0", CVAR_SYSTEMINFO | CVAR_ROM );
	sv_serverid = Cvar_Get( "sv_serverid", "0", CVAR_SYSTEMINFO | CVAR_ROM );
//----(SA) VERY VERY TEMPORARY!!!!!!!!!!!
//----(SA) this is so Activision can test milestones with
//----(SA) the default config.  remember to change this back when shipping!!!
	sv_pure = Cvar_Get( "sv_pure", "0", CVAR_SYSTEMINFO );
//	sv_pure = Cvar_Get ("sv_pure", "1", CVAR_SYSTEMINFO );
	Cvar_Get( "sv_paks", "", CVAR_SYSTEMINFO | CVAR_ROM );
	Cvar_Get( "sv_pakNames", "", CVAR_SYSTEMINFO | CVAR_ROM );
	Cvar_Get( "sv_referencedPaks", "", CVAR_SYSTEMINFO | CVAR_ROM );
	Cvar_Get( "sv_referencedPakNames", "", CVAR_SYSTEMINFO | CVAR_ROM );

	// server vars
	sv_rconPassword = Cvar_Get( "rconPassword", "", CVAR_TEMP );
	sv_privatePassword = Cvar_Get( "sv_privatePassword", "", CVAR_TEMP );
	SV_LocalClockInit();
	sv_fps = Cvar_Get( "sv_fps", "20", CVAR_TEMP );
	sv_frameSmoothing = Cvar_Get( "sv_framerate_smoothing", "0", CVAR_TEMP );
	sv_c1SharedDObj = Cvar_Get("g_cod1SharedDObj", "0", CVAR_TEMP);
	sv_timeout = Cvar_Get( "sv_timeout", "120", CVAR_TEMP );
	sv_zombietime = Cvar_Get( "sv_zombietime", "2", CVAR_TEMP );
	Cvar_Get( "nextmap", "", CVAR_TEMP );

	sv_allowDownload = Cvar_Get( "sv_allowDownload", "1", 0 );
//----(SA)	heh, whoops.  we've been talking to id masters since we got a connection...
//	sv_master[0] = Cvar_Get ("sv_master1", "master3.idsoftware.com", 0 );
	sv_master[0] = Cvar_Get( "sv_master1", "master.gmistudios.com", 0 );
	sv_master[1] = Cvar_Get( "sv_master2", "", CVAR_ARCHIVE );
	sv_master[2] = Cvar_Get( "sv_master3", "", CVAR_ARCHIVE );
	sv_master[3] = Cvar_Get( "sv_master4", "", CVAR_ARCHIVE );
	sv_master[4] = Cvar_Get( "sv_master5", "", CVAR_ARCHIVE );
	sv_reconnectlimit = Cvar_Get( "sv_reconnectlimit", "3", 0 );
	sv_showloss = Cvar_Get( "sv_showloss", "0", 0 );
	sv_padPackets = Cvar_Get( "sv_padPackets", "0", 0 );
	sv_killserver = Cvar_Get( "sv_killserver", "0", 0 );
	sv_mapChecksum = Cvar_Get( "sv_mapChecksum", "", CVAR_ROM );

	sv_reloading = Cvar_Get( "g_reloading", "0", CVAR_ROM );   //----(SA)	added

	// initialize bot cvars so they are listed and can be set before loading the botlib
	SV_BotInitCvars();

	// init the botlib here because we need the pre-compiler in the UI
	SV_BotInitBotLib();
}


/*
==================
SV_FinalMessage

Used by SV_Shutdown to send a final message to all
connected clients before the server goes down.  The messages are sent immediately,
not just stuck on the outgoing message list, because the server is going
to totally exit after returning from this function.
==================
*/
void SV_FinalMessage( char *message ) {
	int i, j;
	client_t    *cl;

	// send it twice, ignoring rate
	for ( j = 0 ; j < 2 ; j++ ) {
		for ( i = 0, cl = svs.clients ; i < sv_maxclients->integer ; i++, cl++ ) {
			if ( cl->state >= CS_CONNECTED ) {
				// don't send a disconnect to a local client
				if ( cl->netchan.remoteAddress.type != NA_LOOPBACK ) {
					SV_SendServerCommand( cl, "print \"%s\"", message );
					SV_SendServerCommand( cl, "disconnect" );
				}
				// force a snapshot to be sent
				cl->nextSnapshotTime = -1;
				SV_SendClientSnapshot( cl );
			}
		}
	}
}


/*
================
SV_Shutdown

Called when each game quits,
before Sys_Quit or Sys_Error
================
*/
void SV_Shutdown( char *finalmsg ) {
	if ( !com_sv_running || !com_sv_running->integer ) {
		return;
	}

	if ( !com_errorEntered ) {
		SV_FinishFrameSlice();
	}
	Com_Printf( "----- Server Shutdown -----\n" );

	if ( svs.clients && !com_errorEntered ) {
		SV_FinalMessage( finalmsg );
	}

	SV_RemoveOperatorCommands();
	SV_MasterShutdown();
	SV_ShutdownGameProgs();

	// free current level
	SV_ClearServer();

	// free server static data
	if ( svs.clients ) {
		//Z_Free( svs.clients );
		free( svs.clients );    // RF, avoid trying to allocate large chunk on a fragmented zone
	}
	memset( &svs, 0, sizeof( svs ) );

	Cvar_Set( "sv_running", "0" );

	Com_Printf( "---------------------------\n" );

	// disconnect any local clients
	CL_Disconnect( qfalse );
}

