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


#include "server.h"
#include "sv_cod1_local_clock_api.h"

void SV_FinishFrameSlice( void );

/*
===============================================================================

OPERATOR CONSOLE ONLY COMMANDS

These commands can only be entered from stdin or by a remote operator datagram
===============================================================================
*/


/*
==================
SV_GetPlayerByName

Returns the player with name from Cmd_Argv(1)
==================
*/
static client_t *SV_GetPlayerByName( void ) {
	client_t    *cl;
	int i;
	char        *s;
	char cleanName[64];

	// make sure server is running
	if ( !com_sv_running->integer ) {
		return NULL;
	}

	if ( Cmd_Argc() < 2 ) {
		Com_Printf( "No player specified.\n" );
		return NULL;
	}

	s = Cmd_Argv( 1 );

	// check for a name match
	for ( i = 0, cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ ) {
		if ( !cl->state ) {
			continue;
		}
		if ( !Q_stricmp( cl->name, s ) ) {
			return cl;
		}

		Q_strncpyz( cleanName, cl->name, sizeof( cleanName ) );
		Q_CleanStr( cleanName );
		if ( !Q_stricmp( cleanName, s ) ) {
			return cl;
		}
	}

	Com_Printf( "Player %s is not on the server\n", s );

	return NULL;
}

/*
==================
SV_GetPlayerByNum

Returns the player with idnum from Cmd_Argv(1)
==================
*/
static client_t *SV_GetPlayerByNum( void ) {
	client_t    *cl;
	int i;
	int idnum;
	char        *s;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		return NULL;
	}

	if ( Cmd_Argc() < 2 ) {
		Com_Printf( "No player specified.\n" );
		return NULL;
	}

	s = Cmd_Argv( 1 );

	for ( i = 0; s[i]; i++ ) {
		if ( s[i] < '0' || s[i] > '9' ) {
			Com_Printf( "Bad slot number: %s\n", s );
			return NULL;
		}
	}
	idnum = atoi( s );
	if ( idnum < 0 || idnum >= sv_maxclients->integer ) {
		Com_Printf( "Bad client slot: %i\n", idnum );
		return NULL;
	}

	cl = &svs.clients[idnum];
	if ( !cl->state ) {
		Com_Printf( "Client %i is not active\n", idnum );
		return NULL;
	}
	return cl;

	return NULL;
}

//=========================================================

/*
==================
SV_ReadSaveGameHeader

Check the fixed RTCW save prefix and minimum body length before handing the
file to the VM. The variable entity records are decoded by G_LoadGame.
==================
*/
static qboolean SV_ReadSaveGameHeader( const char *filename, const byte *buffer,
										 int size, char *mapname, int *savegameTime ) {
	int version;
	int offset, infoLen, fogLen, finalSentinel;
	const char *savedMap;

	if ( !buffer || size < (int)( 2 * sizeof( int ) + MAX_QPATH ) ) {
		Com_Printf( "Invalid savegame header: %s\n", filename );
		return qfalse;
	}
	memcpy( &version, buffer, sizeof( version ) );
	if ( version != SAVE_VERSION ) {
		Com_Printf( "Incompatible savegame %s (version %i, expected %i)\n",
					filename, version, SAVE_VERSION );
		return qfalse;
	}
	savedMap = (const char *)( buffer + sizeof( int ) );
	if ( !savedMap[0] || !memchr( savedMap, '\0', MAX_QPATH ) ) {
		Com_Printf( "Invalid map name in savegame %s\n", filename );
		return qfalse;
	}
	/* Diagnostic sims never own save slots, including imported checkpoints. */
	if ( !Q_stricmp( savedMap, "actor_benchmark" ) ) {
		Com_Printf( "[ActorBench] a saved game cannot select this world\n" );
		return qfalse;
	}
	if ( mapname ) {
		Q_strncpyz( mapname, savedMap, MAX_QPATH );
	}
	if ( savegameTime ) {
		memcpy( savegameTime, buffer + sizeof( int ) + MAX_QPATH,
					sizeof( *savegameTime ) );
	}
	// Follow G_SaveGame's fixed fields: time, playtime, episode, info length,
	// nine timestamp ints, music path, fog length, skill and three record lists.
	offset = sizeof( int ) + MAX_QPATH + 3 * sizeof( int );
	if ( size - offset < (int)( sizeof( int ) + 9 * sizeof( int ) +
			MAX_QPATH + sizeof( int ) + 7 * sizeof( int ) ) ) {
		Com_Printf( "Truncated savegame %s\n", filename );
		return qfalse;
	}
	memcpy( &infoLen, buffer + offset, sizeof( infoLen ) );
	offset += sizeof( infoLen );
	if ( infoLen < 0 || infoLen >= SAVE_INFOSTRING_LENGTH ||
		size - offset < (int)( infoLen + 9 * sizeof( int ) + MAX_QPATH +
				sizeof( int ) + 7 * sizeof( int ) ) ) {
		Com_Printf( "Invalid savegame info field: %s\n", filename );
		return qfalse;
	}
	offset += infoLen + 9 * sizeof( int ) + MAX_QPATH;
	memcpy( &fogLen, buffer + offset, sizeof( fogLen ) );
	offset += sizeof( fogLen );
	if ( fogLen < 0 || fogLen >= SAVE_INFOSTRING_LENGTH ||
		size - offset < (int)( fogLen + 7 * sizeof( int ) ) ) {
		Com_Printf( "Invalid savegame fog field: %s\n", filename );
		return qfalse;
	}
	memcpy( &finalSentinel, buffer + size - sizeof( finalSentinel ),
			sizeof( finalSentinel ) );
	if ( finalSentinel != -1 ) {
		Com_Printf( "Incomplete savegame records: %s\n", filename );
		return qfalse;
	}
	return qtrue;
}


static qboolean SV_MapAvailable( const char *map ) {
	char expanded[MAX_QPATH];
	if ( !map[0] || strlen( map ) + sizeof( "maps/.bsp" ) > sizeof( expanded ) ) {
		Com_Printf( "Invalid map name %s\n", map );
		return qfalse;
	}
	Com_sprintf( expanded, sizeof( expanded ), "maps/%s.bsp", map );
	if ( FS_ReadFile( expanded, NULL ) == -1 ) {
		Com_Printf( "Can't find map %s\n", expanded );
		return qfalse;
	}
	return qtrue;
}

/* GAME loads current.svg after the server has restarted. */
static qboolean SV_CopyCurrentSave( const char *save, const byte *buffer, int size ) {
	if ( Q_stricmp( save, "save/current.svg" ) ) {
		fileHandle_t file = FS_FOpenFileWrite( "save/current.svg" );
		int written = 0;
		if ( file ) {
			written = FS_Write( buffer, size, file );
			FS_FCloseFile( file );
		}
		if ( written != size || FS_ReadFile( "save/current.svg", NULL ) != size ) {
			Com_Printf( "Unable to copy savegame %s\n", save );
			return qfalse;
		}
	}
	return qtrue;
}

#ifdef SV_COD1_CAMPAIGN_HANDOFF
#include "../game/gsc_host/g_cod1_campaign_entry47.h"

/* Console commands are case insensitive. Only a complete registered BSP
 * name can select a campaign world. Pass its exact spelling to the VFS
 * and GAME so the map, profile and script root agree. */
static qboolean SV_Cod1CampaignMap( char *mapname ) {
	unsigned i;
#ifdef C1CP47_HAS_BENCHMARK
	if ( !Q_stricmp( mapname, c1cp47Benchmark.map ) ) {
		Q_strncpyz( mapname, c1cp47Benchmark.map, MAX_QPATH );
		return qtrue;
	}
#endif
	for ( i = 0; i < sizeof( c1cp47Routes ) / sizeof( c1cp47Routes[0] ); i++ ) {
		if ( !Q_stricmp( mapname, c1cp47Routes[i].map ) ) {
			Q_strncpyz( mapname, c1cp47Routes[i].map, MAX_QPATH );
			return qtrue;
		}
	}
	return qfalse;
}
#endif

/*
==================
SV_Map_f

Restart the server on a different map
==================
*/
#include "sv_cod1_render_bsp.inc"

static void SV_Map_f( void ) {
	char command[MAX_QPATH], mapname[MAX_QPATH], savemap[MAX_QPATH];
	const char *cmd;
	const char *arg = Cmd_Argv( 1 );
	byte *buffer = NULL;
	int size = 0, savegameTime = -1;
	qboolean killBots, cheat, buildScript, singlePlayer;
	char rtCrc[9] = "";
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	unsigned entry = 0, sequence = 0;
	int skill;
	if ( !Q_stricmp( Cmd_Argv( 0 ), "spresume" ) ) {
		if ( Cmd_Argc() != 1 || !( sequence = SV_Cod1MissionSelect( mapname ) ) ) {
			Com_Printf( "[Campaign] No mission entry available\n" );
			return;
		}
		Q_strncpyz( command, "spmap", sizeof( command ) );
	} else
#endif
	{
		if ( !arg || !*arg || strlen( arg ) >= sizeof( mapname ) ) {
			return;
		}
		Q_strncpyz( command, Cmd_Argv( 0 ), sizeof( command ) );
		Q_strncpyz( mapname, arg, sizeof( mapname ) );
	}

	buildScript = Cvar_VariableIntegerValue( "com_buildScript" );
	if ( !buildScript && sv_reloading->integer && sv_reloading->integer != RELOAD_NEXTMAP ) {
		return;
	}
	if ( !Q_stricmp(command,"sprtmap") ) {
		if ( !SV_RenderBspAdmit(mapname,Cmd_Argv(2)) ) {
			Com_Printf("[render_test] stage=batch reason=private-bsp-admission\n");
			return;
		}
		Q_strncpyz(rtCrc,Cmd_Argv(2),sizeof(rtCrc));
	}
	cmd = command;
	singlePlayer = ( Q_stricmpn( cmd, "sp", 2 ) == 0 );
	if ( singlePlayer ) cmd += 2;
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	/* Dedicated, asset-building and save-header paths retain their existing
	 * mode selection. The local map/devmap aliases share normal SP admission. */
	if ( !buildScript && ( !com_dedicated || !com_dedicated->integer ) &&
		 ( !Q_stricmp( cmd, "map" ) || !Q_stricmp( cmd, "devmap" ) ) &&
		 SV_Cod1CampaignMap( mapname ) ) {
		singlePlayer = qtrue;
	}
#endif
	if ( strstr( mapname, ".svg" ) ) {
		if (SV_RenderBatchBlocksLoad()) return;
		if ( !strncmp( mapname, "save/", 5 ) ) {
			Q_strncpyz( savemap, mapname, sizeof( savemap ) );
		} else {
			if ( strlen( mapname ) + sizeof( "save/" ) > sizeof( savemap ) ) return;
			Com_sprintf( savemap, sizeof( savemap ), "save/%s", mapname );
		}
		size = FS_ReadFile( savemap, (void **)&buffer );
		if ( size < 0 || !buffer ) {
			Com_Printf( "Can't find savegame %s\n", savemap );
			return;
		}
		if ( !SV_ReadSaveGameHeader( savemap, buffer, size, mapname, &savegameTime ) ) {
			Hunk_FreeTempMemory( buffer );
			return;
		}
	}
	if ( !SV_MapAvailable( mapname ) ) {
		if ( buffer ) Hunk_FreeTempMemory( buffer );
		return;
	}

	/* The old GAME may call back through command services while draining. */
	SV_FinishFrameSlice();
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	if ( sequence ) {
		if ( !SV_Cod1MissionStage( mapname, sequence, &entry, &skill ) ) {
			Com_Printf( "[Campaign] Mission entry changed during load\n" );
			return;
		}
		Cvar_SetValue( "g_gameskill", skill );
		Cvar_SetValue( "g_spSkill", skill + 1 );
		Cvar_Set( "g_reloading", "0" );
	}
#endif
	if ( buffer ) {
		qboolean copied = SV_CopyCurrentSave( savemap, buffer, size );
		Hunk_FreeTempMemory( buffer );
		if ( !copied ) return;
		Cvar_Set( "savegame_loading", "1" );
		Cvar_Set( "savegame_filename", savemap );
		if ( savegameTime >= 0 ) svs.time = savegameTime;
	} else {
		Cvar_Set( "savegame_loading", "0" );
		Cvar_Set( "savegame_filename", "" );
	}

	Cvar_Set( "r_mapFogColor", "0" );       //----(SA)	added
	Cvar_Set( "r_waterFogColor", "0" );     //----(SA)	added
	Cvar_Set( "r_savegameFogColor", "0" );      //----(SA)	added

	// force latched values to get set
	Cvar_Get( "g_gametype", "0", CVAR_SERVERINFO | CVAR_USERINFO | CVAR_LATCH );

	// Rafael gameskill
	Cvar_Get( "g_gameskill", "1", CVAR_SERVERINFO | CVAR_LATCH );
	// done

	Cvar_SetValue( "g_episode", 0 ); //----(SA) added

	if ( singlePlayer ) {
		Cvar_SetValue( "g_gametype", GT_SINGLE_PLAYER );
		Cvar_SetValue( "g_doWarmup", 0 );
		// may not set sv_maxclients directly, always set latched
		Cvar_SetLatched( "sv_maxclients", "32" ); // Ridah, modified this
		killBots = qtrue;
		if ( !Q_stricmp( cmd, "devmap" ) ) {
			cheat = qtrue;
		} else {
			cheat = qfalse;
		}
	} else {
		if ( !Q_stricmp( cmd, "devmap" ) ) {
			cheat = qtrue;
			killBots = qtrue;
		} else {
			cheat = qfalse;
			killBots = qfalse;
		}
		if ( sv_gametype->integer == GT_SINGLE_PLAYER ) {
			Cvar_SetValue( "g_gametype", GT_FFA );
		}
	}


	// The entire next server, including a subsequent normal spmap, owns a fresh binding.
	if ( *rtCrc || (sv_rtMap && *sv_rtMap->string) )
		SV_RenderBspBind(*rtCrc ? mapname : "",rtCrc);

	// start up the map
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	if ( entry ) SV_Cod1MissionLaunch( mapname, entry );
	else
#endif
		SV_SpawnServer( mapname, killBots );

	// set the cheat value
	// if the level was started with "map <levelname>", then
	// cheats will not be allowed.  If started with "devmap <levelname>"
	// then cheats will be allowed
	if ( cheat ) {
		Cvar_Set( "sv_cheats", "1" );
	} else {
		Cvar_Set( "sv_cheats", "0" );
	}

}

/*
================
SV_MapRestart_f

Completely restarts a level, but doesn't send a new gamestate to the clients.
This allows fair starts with variable load times.
================
*/
static void SV_RestartAccepted( int delay, char *activeMap,
		const char *save, byte *buffer, int size, int savegameTime ) {
	int i;
	client_t *client;
	char *denied;
	qboolean isBot;

	SV_FinishFrameSlice();
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	/* A campaign restart needs a fresh ClientBegin, pregame and script
	 * session. Fast restart keeps the old local gamestate and strands
	 * the new player in the load pause. Keep save loads on their own path. */
	if ( !save && !Cvar_VariableIntegerValue( "savegame_loading" ) &&
		 sv_gametype->integer == GT_SINGLE_PLAYER && ( !com_dedicated || !com_dedicated->integer ) &&
		 !Cvar_VariableIntegerValue( "com_buildScript" ) && SV_Cod1CampaignMap( activeMap ) ) {
		Cvar_Set( "g_reloading", "0" );
		Cvar_Set( "savegame_filename", "" );
		SV_Cod1CampaignRestart( activeMap );
		return;
	}
#endif
	if ( save ) {
		qboolean copied = SV_CopyCurrentSave( save, buffer, size );
		Hunk_FreeTempMemory( buffer );
		if ( !copied ) return;
		Cvar_Set( "savegame_loading", "2" );
		Cvar_Set( "savegame_filename", save );
	}
	if ( savegameTime >= 0 ) svs.time = savegameTime;

	// check for changes in variables that can't just be restarted
	// check for maxclients change
	if ( sv_maxclients->modified || sv_gametype->modified ) {
		Com_Printf( "variable change -- restarting.\n" );
		SV_SpawnServer( activeMap, qfalse );
		return;
	}

	// toggle the server bit so clients can detect that a
	// map_restart has happened
	svs.snapFlagServerBit ^= SNAPFLAG_SERVERCOUNT;

	// generate a new serverid
	sv.restartedServerId = sv.serverId;
	sv.serverId = com_frameTime;
	Cvar_Set( "sv_serverid", va( "%i", sv.serverId ) );

	// reset all the vm data in place without changing memory allocation
	// note that we do NOT set sv.state = SS_LOADING, so configstrings that
	// had been changed from their default values will generate broadcast updates
	sv.state = SS_LOADING;
	sv.restarting = qtrue;

	SV_RestartGameProgs();

	// run a few frames to allow everything to settle
	for ( i = 0 ; i < 3 ; i++ ) {
		VM_Call( gvm, GAME_RUN_FRAME, svs.time );
		svs.time += 100;
	}

	sv.state = SS_GAME;
	sv.restarting = qfalse;

	// connect and begin all the clients
	for ( i = 0 ; i < sv_maxclients->integer ; i++ ) {
		client = &svs.clients[i];

		// send the new gamestate to all connected clients
		if ( client->state < CS_CONNECTED ) {
			continue;
		}

		if ( client->netchan.remoteAddress.type == NA_BOT ) {
			isBot = qtrue;
		} else {
			isBot = qfalse;
		}

		// add the map_restart command
		SV_AddServerCommand( client, "map_restart\n" );

		// connect the client again, without the firstTime flag
		denied = VM_ExplicitArgPtr( gvm, VM_Call( gvm, GAME_CLIENT_CONNECT, i, qfalse, isBot ) );
		if ( denied ) {
			// this generally shouldn't happen, because the client
			// was connected before the level change
			SV_DropClient( client, denied );
			Com_Printf( "SV_MapRestart_f(%d): dropped client %i - denied!\n", delay, i ); // bk010125
			continue;
		}

		client->state = CS_ACTIVE;

		SV_ClientEnterWorld( client, &client->lastUsercmd );
	}

	// run another frame to allow things to look at all the players
	VM_Call( gvm, GAME_RUN_FRAME, svs.time );
	SV_LocalClockSettle();
}

static void SV_MapRestart_f( void ) {
	int delay, savegameTime = -1;
	char activeMap[MAX_QPATH], savedMap[MAX_QPATH];

	if ( SV_RenderBspActive() ||
	     (SV_RenderBatchBlocksLoad() && Cvar_VariableIntegerValue("savegame_loading")) ) return;
	// make sure we aren't restarting twice in the same frame
	if ( com_frameTime == sv.serverId ) {
		return;
	}

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( sv.restartTime ) {
		return;
	}

	if ( Cmd_Argc() > 1 ) {
		delay = atoi( Cmd_Argv( 1 ) );
	} else {
		if ( sv_gametype->integer == GT_SINGLE_PLAYER ) { // (SA) no pause by default in sp
			delay = 0;
		} else {
			delay = 5;
		}
	}
	Q_strncpyz( activeMap, Cvar_VariableString( "mapname" ), sizeof( activeMap ) );
	if ( sv_gametype->integer == GT_SINGLE_PLAYER && !Q_stricmp( activeMap, "actor_benchmark" ) ) {
		Com_Printf( "[ActorBench] use spmap actor_benchmark for a fresh run\n" );
		return;
	}
	if ( Cvar_VariableIntegerValue( "savegame_loading" ) ) {
		const char *save = "save/current.svg";
		byte *buffer;
		int size = FS_ReadFile( save, (void **)&buffer );
		qboolean accepted;
		if ( size < 0 || !buffer ) {
			Com_Printf( "Can't find savegame %s\n", save );
			return;
		}
		accepted = SV_ReadSaveGameHeader( save, buffer, size, savedMap, &savegameTime ) &&
				!Q_stricmp( savedMap, activeMap );
		Hunk_FreeTempMemory( buffer );
		if ( !accepted ) return;
	}
	if ( !SV_MapAvailable( activeMap ) ) return;
	if ( delay && !Cvar_VariableValue( "g_doWarmup" ) ) {
		sv.restartTime = svs.time + delay * 1000;
		SV_SetConfigstring( CS_WARMUP, va( "%i", sv.restartTime ) );
		return;
	}
	SV_RestartAccepted( delay, activeMap, NULL, NULL, 0, savegameTime );
}

/*
=================
SV_LoadGame_f
=================
*/
void    SV_LoadGame_f( void ) {
	char filename[MAX_QPATH], mapname[MAX_QPATH];
	byte *buffer;
	int size, savegameTime;

	if (SV_RenderBatchBlocksLoad()) return;
	// dont allow command if another loadgame is pending
	if ( Cvar_VariableIntegerValue( "savegame_loading" ) ) {
		return;
	}
	if ( sv_reloading->integer ) {
		// (SA) disabling
//	if(sv_reloading->integer && sv_reloading->integer != RELOAD_FAILED )	// game is in 'reload' mode, don't allow starting new maps yet.
		return;
	}

	Q_strncpyz( filename, Cmd_Argv( 1 ), sizeof( filename ) );
	if ( !filename[0] ) {
		Com_Printf( "You must specify a savegame to load\n" );
		return;
	}
	if ( Q_strncmp( filename, "save/", 5 ) && Q_strncmp( filename, "save\\", 5 ) ) {
		Q_strncpyz( filename, va( "save/%s", filename ), sizeof( filename ) );
	}
	// enforce .svg extension
	if ( !strstr( filename, "." ) || Q_strncmp( strstr( filename, "." ) + 1, "svg", 3 ) ) {
		Q_strcat( filename, sizeof( filename ), ".svg" );
	}
	// use '/' instead of '\' for directories
	while ( strstr( filename, "\\" ) ) {
		*(char *)strstr( filename, "\\" ) = '/';
	}

	size = FS_ReadFile( filename, (void **)&buffer );
	if ( size < 0 || !buffer ) {
		Com_Printf( "Can't find savegame %s\n", filename );
		return;
	}

	// Only the port's own save format can be passed to the game VM.
	if ( !SV_ReadSaveGameHeader( filename, buffer, size, mapname, &savegameTime ) ||
		 !SV_MapAvailable( mapname ) ) {
		Hunk_FreeTempMemory( buffer );
		return;
	}

	if ( com_sv_running->integer && ( com_frameTime != sv.serverId ) ) {
		// check mapname
		if ( !Q_stricmp( mapname, sv_mapname->string ) ) {    // same

			if ( !sv.restartTime ) {
				SV_RestartAccepted( 0, mapname, filename, buffer, size, savegameTime );
			} else {
				Hunk_FreeTempMemory( buffer );
			}
			return;
		}
	}

	Hunk_FreeTempMemory( buffer );

	// otherwise, do a slow load
	if ( Cvar_VariableIntegerValue( "sv_cheats" ) ) {
		Cbuf_ExecuteText( EXEC_APPEND, va( "spdevmap %s\n", filename ) );
	} else {    // no cheats
		Cbuf_ExecuteText( EXEC_APPEND, va( "spmap %s\n", filename ) );
	}
}

//===============================================================

/*
==================
SV_Kick_f

Kick a user off of the server  FIXME: move to game
==================
*/
static void SV_Kick_f( void ) {
	client_t    *cl;
	int i;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( Cmd_Argc() != 2 ) {
//		Com_Printf ("Usage: kick <player name>\nkick all = kick everyone\nkick allbots = kick all bots\n");
		Com_Printf( "Usage: kick <player name>\nkick all = kick everyone\n" );
		return;
	}

	cl = SV_GetPlayerByName();
	if ( !cl ) {
		if ( !Q_stricmp( Cmd_Argv( 1 ), "all" ) ) {
			for ( i = 0, cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ ) {
				if ( !cl->state ) {
					continue;
				}
				if ( cl->netchan.remoteAddress.type == NA_LOOPBACK ) {
					continue;
				}
				SV_DropClient( cl, "was kicked" );
				cl->lastPacketTime = svs.time;  // in case there is a funny zombie
			}
		} else if ( !Q_stricmp( Cmd_Argv( 1 ), "allbots" ) )        {
			for ( i = 0, cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ ) {
				if ( !cl->state ) {
					continue;
				}
				if ( cl->netchan.remoteAddress.type != NA_BOT ) {
					continue;
				}
				SV_DropClient( cl, "was kicked" );
				cl->lastPacketTime = svs.time;  // in case there is a funny zombie
			}
		}
		return;
	}
	if ( cl->netchan.remoteAddress.type == NA_LOOPBACK ) {
		SV_SendServerCommand( NULL, "print \"%s\"", "Cannot kick host player\n" );
		return;
	}

	SV_DropClient( cl, "was kicked" );
	cl->lastPacketTime = svs.time;  // in case there is a funny zombie
}

/*
==================
SV_Ban_f

Ban a user from being able to play on this server through the auth
server
==================
*/
static void SV_Ban_f( void ) {
	client_t    *cl;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( Cmd_Argc() != 2 ) {
		Com_Printf( "Usage: banUser <player name>\n" );
		return;
	}

	cl = SV_GetPlayerByName();

	if ( !cl ) {
		return;
	}

	if ( cl->netchan.remoteAddress.type == NA_LOOPBACK ) {
		SV_SendServerCommand( NULL, "print \"%s\"", "Cannot kick host player\n" );
		return;
	}

	// look up the authorize server's IP
	if ( !svs.authorizeAddress.ip[0] && svs.authorizeAddress.type != NA_BAD ) {
		Com_Printf( "Resolving %s\n", AUTHORIZE_SERVER_NAME );
		if ( !NET_StringToAdr( AUTHORIZE_SERVER_NAME, &svs.authorizeAddress ) ) {
			Com_Printf( "Couldn't resolve address\n" );
			return;
		}
		svs.authorizeAddress.port = BigShort( PORT_AUTHORIZE );
		Com_Printf( "%s resolved to %i.%i.%i.%i:%i\n", AUTHORIZE_SERVER_NAME,
					svs.authorizeAddress.ip[0], svs.authorizeAddress.ip[1],
					svs.authorizeAddress.ip[2], svs.authorizeAddress.ip[3],
					BigShort( svs.authorizeAddress.port ) );
	}

	// otherwise send their ip to the authorize server
	if ( svs.authorizeAddress.type != NA_BAD ) {
		NET_OutOfBandPrint( NS_SERVER, svs.authorizeAddress,
							"banUser %i.%i.%i.%i", cl->netchan.remoteAddress.ip[0], cl->netchan.remoteAddress.ip[1],
							cl->netchan.remoteAddress.ip[2], cl->netchan.remoteAddress.ip[3] );
		Com_Printf( "%s was banned from coming back\n", cl->name );
	}
}

/*
==================
SV_BanNum_f

Ban a user from being able to play on this server through the auth
server
==================
*/
static void SV_BanNum_f( void ) {
	client_t    *cl;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( Cmd_Argc() != 2 ) {
		Com_Printf( "Usage: banClient <client number>\n" );
		return;
	}

	cl = SV_GetPlayerByNum();
	if ( !cl ) {
		return;
	}
	if ( cl->netchan.remoteAddress.type == NA_LOOPBACK ) {
		SV_SendServerCommand( NULL, "print \"%s\"", "Cannot kick host player\n" );
		return;
	}

	// look up the authorize server's IP
	if ( !svs.authorizeAddress.ip[0] && svs.authorizeAddress.type != NA_BAD ) {
		Com_Printf( "Resolving %s\n", AUTHORIZE_SERVER_NAME );
		if ( !NET_StringToAdr( AUTHORIZE_SERVER_NAME, &svs.authorizeAddress ) ) {
			Com_Printf( "Couldn't resolve address\n" );
			return;
		}
		svs.authorizeAddress.port = BigShort( PORT_AUTHORIZE );
		Com_Printf( "%s resolved to %i.%i.%i.%i:%i\n", AUTHORIZE_SERVER_NAME,
					svs.authorizeAddress.ip[0], svs.authorizeAddress.ip[1],
					svs.authorizeAddress.ip[2], svs.authorizeAddress.ip[3],
					BigShort( svs.authorizeAddress.port ) );
	}

	// otherwise send their ip to the authorize server
	if ( svs.authorizeAddress.type != NA_BAD ) {
		NET_OutOfBandPrint( NS_SERVER, svs.authorizeAddress,
							"banUser %i.%i.%i.%i", cl->netchan.remoteAddress.ip[0], cl->netchan.remoteAddress.ip[1],
							cl->netchan.remoteAddress.ip[2], cl->netchan.remoteAddress.ip[3] );
		Com_Printf( "%s was banned from coming back\n", cl->name );
	}
}

/*
==================
SV_KickNum_f

Kick a user off of the server  FIXME: move to game
==================
*/
static void SV_KickNum_f( void ) {
	client_t    *cl;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( Cmd_Argc() != 2 ) {
		Com_Printf( "Usage: kicknum <client number>\n" );
		return;
	}

	cl = SV_GetPlayerByNum();
	if ( !cl ) {
		return;
	}
	if ( cl->netchan.remoteAddress.type == NA_LOOPBACK ) {
		SV_SendServerCommand( NULL, "print \"%s\"", "Cannot kick host player\n" );
		return;
	}

	SV_DropClient( cl, "was kicked" );
	cl->lastPacketTime = svs.time;  // in case there is a funny zombie
}

/*
================
SV_Status_f
================
*/
static void SV_Status_f( void ) {
	int i, j, l;
	client_t    *cl;
	playerState_t   *ps;
	const char      *s;
	int ping;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	Com_Printf( "map: %s\n", sv_mapname->string );

	Com_Printf( "num score ping name            lastmsg address               qport rate\n" );
	Com_Printf( "--- ----- ---- --------------- ------- --------------------- ----- -----\n" );
	for ( i = 0,cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ )
	{
		if ( !cl->state ) {
			continue;
		}
		Com_Printf( "%3i ", i );
		ps = SV_GameClientNum( i );
		Com_Printf( "%5i ", ps->persistant[PERS_SCORE] );

		if ( cl->state == CS_CONNECTED ) {
			Com_Printf( "CNCT " );
		} else if ( cl->state == CS_ZOMBIE ) {
			Com_Printf( "ZMBI " );
		} else
		{
			ping = cl->ping < 9999 ? cl->ping : 9999;
			Com_Printf( "%4i ", ping );
		}

		Com_Printf( "%s", cl->name );
		l = 16 - strlen( cl->name );
		for ( j = 0 ; j < l ; j++ )
			Com_Printf( " " );

		Com_Printf( "%7i ", svs.time - cl->lastPacketTime );

		s = NET_AdrToString( cl->netchan.remoteAddress );
		Com_Printf( "%s", s );
		l = 22 - strlen( s );
		for ( j = 0 ; j < l ; j++ )
			Com_Printf( " " );

		Com_Printf( "%5i", cl->netchan.qport );

		Com_Printf( " %5i", cl->rate );

		Com_Printf( "\n" );
	}
	Com_Printf( "\n" );
}

/*
==================
SV_ConSay_f
==================
*/
static void SV_ConSay_f( void ) {
	char    *p;
	char text[1024];

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( Cmd_Argc() < 2 ) {
		return;
	}

	strcpy( text, "console: " );
	p = Cmd_Args();

	if ( *p == '"' ) {
		p++;
		p[strlen( p ) - 1] = 0;
	}

	strcat( text, p );

	SV_SendServerCommand( NULL, "chat \"%s\n\"", text );
}


/*
==================
SV_Heartbeat_f

Also called by SV_DropClient, SV_DirectConnect, and SV_SpawnServer
==================
*/
void SV_Heartbeat_f( void ) {
	svs.nextHeartbeatTime = -9999999;
}


/*
===========
SV_Serverinfo_f

Examine the serverinfo string
===========
*/
static void SV_Serverinfo_f( void ) {
	Com_Printf( "Server info settings:\n" );
	Info_Print( Cvar_InfoString( CVAR_SERVERINFO ) );
}


/*
===========
SV_Systeminfo_f

Examine or change the serverinfo string
===========
*/
static void SV_Systeminfo_f( void ) {
	Com_Printf( "System info settings:\n" );
	Info_Print( Cvar_InfoString( CVAR_SYSTEMINFO ) );
}


/*
===========
SV_DumpUser_f

Examine all a users info strings FIXME: move to game
===========
*/
static void SV_DumpUser_f( void ) {
	client_t    *cl;

	// make sure server is running
	if ( !com_sv_running->integer ) {
		Com_Printf( "Server is not running.\n" );
		return;
	}

	if ( Cmd_Argc() != 2 ) {
		Com_Printf( "Usage: info <userid>\n" );
		return;
	}

	cl = SV_GetPlayerByName();
	if ( !cl ) {
		return;
	}

	Com_Printf( "userinfo\n" );
	Com_Printf( "--------\n" );
	Info_Print( cl->userinfo );
}


/*
=================
SV_KillServer
=================
*/
static void SV_KillServer_f( void ) {
	SV_Shutdown( "killserver" );
}

//===========================================================

/*
==================
SV_AddOperatorCommands
==================
*/
void SV_AddOperatorCommands( void ) {
	static qboolean initialized;

	if ( initialized ) {
		return;
	}
	initialized = qtrue;

	Cmd_AddCommand( "heartbeat", SV_Heartbeat_f );
	Cmd_AddCommand( "kick", SV_Kick_f );
	Cmd_AddCommand( "banUser", SV_Ban_f );
	Cmd_AddCommand( "banClient", SV_BanNum_f );
	Cmd_AddCommand( "clientkick", SV_KickNum_f );
	Cmd_AddCommand( "status", SV_Status_f );
	Cmd_AddCommand( "serverinfo", SV_Serverinfo_f );
	Cmd_AddCommand( "systeminfo", SV_Systeminfo_f );
	Cmd_AddCommand( "dumpuser", SV_DumpUser_f );
	Cmd_AddCommand( "map_restart", SV_MapRestart_f );
	Cmd_AddCommand( "sectorlist", SV_SectorList_f );
	sv_rtMap=Cvar_Get("sv_rtMap","",CVAR_ROM|CVAR_TEMP);
	Cvar_Get("sv_rtCrc","",CVAR_ROM|CVAR_TEMP);
	Cvar_Get("sv_rtCount","0",CVAR_ROM|CVAR_TEMP);
	SV_RenderBspBind("","");
	Cmd_AddCommand( "sprtmap", SV_Map_f );
	Cmd_AddCommand( "spmap", SV_Map_f );
#ifdef SV_COD1_CAMPAIGN_HANDOFF
	Cmd_AddCommand( "spresume", SV_Map_f );
#endif
#ifndef WOLF_SP_DEMO
	Cmd_AddCommand( "map", SV_Map_f );
	Cmd_AddCommand( "devmap", SV_Map_f );
	Cmd_AddCommand( "spdevmap", SV_Map_f );
#endif
	Cmd_AddCommand( "loadgame", SV_LoadGame_f );
	Cmd_AddCommand( "killserver", SV_KillServer_f );
	if ( com_dedicated->integer ) {
		Cmd_AddCommand( "say", SV_ConSay_f );
	}
}

/*
==================
SV_RemoveOperatorCommands
==================
*/
void SV_RemoveOperatorCommands( void ) {
}

