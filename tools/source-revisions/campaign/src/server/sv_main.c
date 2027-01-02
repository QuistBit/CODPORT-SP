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
#include "../qcommon/vm_local.h"
#include "sv_cod1_local_clock_api.h"
#include "sv_cod1_shared_api.h"
#include "../qcommon/cod1_client_trace_r241.h"
#include <stdint.h>

serverStatic_t svs;                 // persistant server info
server_t sv;                        // local server
vm_t            *gvm = NULL;                // game virtual machine // bk001212 init

cvar_t  *sv_fps;                // time rate for running non-clients
cvar_t  *sv_timeout;            // seconds without any message
cvar_t  *sv_zombietime;         // seconds to sink messages after disconnect
cvar_t  *sv_rconPassword;       // password for remote server commands
cvar_t  *sv_privatePassword;    // password for the privateClient slots
cvar_t  *sv_allowDownload;
cvar_t  *sv_maxclients;
cvar_t  *sv_privateClients;     // number of clients reserved for password
cvar_t  *sv_hostname;
cvar_t  *sv_master[MAX_MASTER_SERVERS];     // master server ip address
cvar_t  *sv_reconnectlimit;     // minimum seconds between connect messages
cvar_t  *sv_showloss;           // report when usercmds are lost
cvar_t  *sv_padPackets;         // add nop bytes to messages
cvar_t  *sv_killserver;         // menu system can set to 1 to shut server down
cvar_t  *sv_mapname;
cvar_t  *sv_mapChecksum;
cvar_t  *sv_serverid;
cvar_t  *sv_maxRate;
cvar_t  *sv_minPing;
cvar_t  *sv_maxPing;
cvar_t  *sv_gametype;
cvar_t  *sv_pure;
cvar_t  *sv_floodProtect;
cvar_t  *sv_allowAnonymous;

// Rafael gameskill
cvar_t  *sv_gameskill;
// done

cvar_t  *sv_reloading;  //----(SA)	added

/*
=============================================================================

EVENT MESSAGES

=============================================================================
*/

/*
===============
SV_ExpandNewlines

Converts newlines to "\n" so a line prints nicer
===============
*/
char    *SV_ExpandNewlines( char *in ) {
	static char string[1024];
	int l;

	l = 0;
	while ( *in && l < sizeof( string ) - 3 ) {
		if ( *in == '\n' ) {
			string[l++] = '\\';
			string[l++] = 'n';
		} else {
			string[l++] = *in;
		}
		in++;
	}
	string[l] = 0;

	return string;
}

/*
======================
SV_ReplacePendingServerCommands

  This is ugly
======================
*/

/*
======================
SV_AddServerCommand

The given command will be transmitted to the client, and is guaranteed to
not have future snapshot_t executed before it is executed
======================
*/
void SV_AddServerCommand( client_t *client, const char *cmd ) {
	int next, index, i;
	const char *reason = "Server command storage refused";

	/* A disconnected client and a bot with no command channel have no
	 * sequence to advance. A live queue must retain its last ACK as well
	 * as every command that has yet to reach the client. */
	if ( !client || !client->reliableCommands.bufSize ) return;
	if ( client->reliableAcknowledge < 0 ||
		 client->reliableSequence < client->reliableAcknowledge ||
		 client->reliableSequence >= INT_MAX - 1 ) {
		reason = "Server command sequence invalid";
	} else if ( client->reliableSequence - client->reliableAcknowledge >= MAX_SERVER_COMMANDS - 1 ) {
		reason = "Server command overflow";
		if ( !client->dropInProgress && client->state != CS_ZOMBIE ) {
			Com_Printf( "===== pending server commands =====\n" );
			for ( i = client->reliableAcknowledge + 1; i <= client->reliableSequence; i++ ) {
				Com_Printf( "cmd %5d: %s\n", i, SV_GetReliableCommand( client, i & ( MAX_SERVER_COMMANDS - 1 ) ) );
			}
			Com_Printf( "rejected cmd: %s\n", cmd ? cmd : "" );
		}
	} else if ( !cmd || strlen( cmd ) >= MAX_STRING_CHARS ) {
		reason = "Server command exceeds message string limit";
	} else {
		next = client->reliableSequence + 1;
		index = next & ( MAX_SERVER_COMMANDS - 1 );
		if ( SV_AddReliableCommand( client, index, cmd ) ) {
			client->reliableSequence = next;
			return;
		}
	}

	/* Do not publish a hole. Disconnecting also sends a final print and
	 * disconnect command, which cannot consume a still-occupied slot. */
	if ( !client->dropInProgress && client->state != CS_ZOMBIE ) {
		Com_Printf( "%s at sequence %d (ACK %d)\n", reason, client->reliableSequence, client->reliableAcknowledge );
		SV_DropClient( client, reason );
	}
}

/* R128: this admission is for the aggregate reliable component only.  It
 * does not reserve an arbitrary future snapshot/download payload, and an
 * ordinary later SV_SendServerCommand still uses its legacy policy.
 * No GAME/VM callbacks occur between validation and the queue commit. */
/* The message compressor uses the same fixed Huffman tree for every
 * byte. Measure the longest symbol with the actual writer, once. For
 * integral bytes the bit length does not depend on bit alignment.
 * Leave four logical bytes free even after the EOF, so every prefix
 * also passes MSG_WriteBits' four-byte precondition. Larger messages
 * still go through the full serialization probe. */
static int SV_Cod1GuaranteedSymbols( void ) {
	static int guaranteed;
	if ( !guaranteed ) {
		extern int oldsize;
		int saved = oldsize;
		int maximum = 0, i;
		byte scratch[sizeof( ( (huff_t *)0 )->nodeList ) / sizeof( node_t )];
		msg_t symbol;
		oldsize = 0;
		for ( i = 0; i < 256; ++i ) {
			MSG_Init( &symbol, scratch, sizeof( scratch ) );
			MSG_WriteByte( &symbol, i );
			if ( symbol.bit > maximum ) maximum = symbol.bit;
		}
		oldsize = saved;
		if ( maximum > 0 ) guaranteed = ( ( MAX_MSGLEN - 4 ) * 8 - 1 ) / maximum;
	}
	return guaranteed;
}

static qboolean SV_Cod1QueueChecked( client_t *client, const char *text, int allowPrimed ) {
	msg_t probe;
	int i, length, next, savedOldsize, symbols;
	char command[MAX_STRING_CHARS];
	uintptr_t begin, limit;
	/* MSG_WriteBits checks four logical bytes before a <=32-bit write.  One
	 * such write emits at most four Huffman symbols.  A tree path cannot
	 * exceed the actual node-array count.  Extra backing bytes protect that
	 * last write; they are never added to the logical MAX_MSGLEN budget. */
	byte encoded[MAX_MSGLEN + ( 4 * sizeof( ( (huff_t *)0 )->nodeList ) / sizeof( node_t ) + 7 ) / 8 + 1];
	extern int oldsize;

	if ( !text || !client || client->dropInProgress ) return qfalse;
	for ( length = 0; length < MAX_STRING_CHARS && text[length]; length++ ) {
		/* Bound the borrowed input before making the immutable local copy. */
	}
	if ( length == MAX_STRING_CHARS ) {
		return qfalse;
	}
	memcpy( command, text, length + 1 );
	/* 4-byte client sequence, command opcode + sequence + terminated
	 * text, then the outer EOF. Keep the ACK slot out of the stream. */
	symbols = 4 + 1 + 4 + length + 1 + 1;
	if ( (client->state != CS_ACTIVE && !(allowPrimed && client->state == CS_PRIMED)) ||
		 ( client->gentity && client->gentity->r.svFlags & ( SVF_BOT | SVF_CASTAI ) ) ||
		 !client->reliableCommands.buf || client->reliableCommands.bufSize <= 0 ||
		 !client->reliableCommands.commands || !client->reliableCommands.commandLengths ||
		 client->reliableAcknowledge < 0 || client->reliableSequence < client->reliableAcknowledge ||
		 client->reliableSequence >= INT_MAX - 1 ||
		 client->reliableSequence - client->reliableAcknowledge >= MAX_SERVER_COMMANDS - 1 ) {
		return qfalse;
	}
	begin = (uintptr_t)client->reliableCommands.buf;
	if ( (uintptr_t)client->reliableCommands.bufSize > UINTPTR_MAX - begin ) {
		return qfalse;
	}
	limit = begin + (uintptr_t)client->reliableCommands.bufSize;
	/* Keep the newest ACK slot for SV_Netchan_Decode, in addition to all
	 * pending slots.  The legacy ring-overflow/drop path is not invoked. */
	next = client->reliableSequence + 1;
	for ( i = client->reliableAcknowledge ? client->reliableAcknowledge : 1; i < next; i++ ) {
		int index = i & ( MAX_SERVER_COMMANDS - 1 );
		int n = client->reliableCommands.commandLengths[index];
		const char *pending = client->reliableCommands.commands[index];
		uintptr_t stored = (uintptr_t)pending;
		if ( !pending || n < 0 || n >= MAX_STRING_CHARS || stored < begin || stored >= limit ||
			 (uintptr_t)n >= limit - stored ) {
			return qfalse;
		}
		for ( length = 0; length <= n && pending[length]; length++ ) {
		}
		if ( length != n ) {
			return qfalse;
		}
		if ( i > client->reliableAcknowledge ) symbols += 1 + 4 + n + 1;
	}

	if ( symbols > SV_Cod1GuaranteedSymbols() ) {
		MSG_Init( &probe, encoded, MAX_MSGLEN );
		probe.allowoverflow = qtrue;
		/* The encoder statistic is not a queue mutation, but a probe must not
		 * grow it or overflow it after a long-running server's ordinary writes. */
		savedOldsize = oldsize;
		oldsize = 0;
		MSG_WriteLong( &probe, client->lastClientCommand );
		for ( i = client->reliableAcknowledge + 1; i < next && !probe.overflowed; i++ ) {
			MSG_WriteByte( &probe, svc_serverCommand );
			MSG_WriteLong( &probe, i );
			MSG_WriteString( &probe, SV_GetReliableCommand( client, i & ( MAX_SERVER_COMMANDS - 1 ) ) );
		}
		if ( !probe.overflowed ) {
			MSG_WriteByte( &probe, svc_serverCommand );
			MSG_WriteLong( &probe, next );
			MSG_WriteString( &probe, command );
			/* SV_Netchan_Transmit appends this outer EOF to every real message. */
			MSG_WriteByte( &probe, svc_EOF );
		}
		oldsize = savedOldsize;
		if ( probe.overflowed || probe.cursize > MAX_MSGLEN || probe.bit > MAX_MSGLEN * 8 ) {
			return qfalse;
		}
	}
	/* SV_AddReliableCommand performs a nonmutating free-span search.  A
	 * failure leaves bytes, pointers, lengths, rover and sequence unchanged. */
	if ( !SV_AddReliableCommand( client, next & ( MAX_SERVER_COMMANDS - 1 ), command ) ) {
		return qfalse;
	}
	client->reliableSequence = next;
	return qtrue;
}
qboolean SV_Cod1TrySendServerCommand( int clientNum, const char *text ) {
 if(!svs.clients||!sv_maxclients||sv_maxclients->integer<1||sv_maxclients->integer>MAX_CLIENTS||
    clientNum<0||clientNum>=sv_maxclients->integer)return qfalse;
 return SV_Cod1QueueChecked(&svs.clients[clientNum],text,0);
}
#include "sv_cod1_localized_queue.inc"



/*
=================
SV_SendServerCommand

Sends a reliable command string to be interpreted by
the client game module: "cp", "print", "chat", etc
A NULL client will broadcast to all clients
=================
*/
void QDECL SV_SendServerCommand( client_t *cl, const char *fmt, ... ) {
	va_list argptr;
	byte message[MAX_MSGLEN];
	client_t    *client;
	int j;

	va_start( argptr,fmt );
	vsprintf( (char *)message, fmt,argptr );
	va_end( argptr );

	if ( cl != NULL ) {
		SV_AddServerCommand( cl, (char *)message );
		return;
	}

	// hack to echo broadcast prints to console
	if ( com_dedicated->integer && !strncmp( (char *)message, "print", 5 ) ) {
		Com_Printf( "broadcast: %s\n", SV_ExpandNewlines( (char *)message ) );
	}

	// send the data to all relevent clients
	for ( j = 0, client = svs.clients; j < sv_maxclients->integer ; j++, client++ ) {
		if ( client->state < CS_PRIMED ) {
			continue;
		}
		// Ridah, don't need to send messages to AI
		if ( client->gentity && client->gentity->r.svFlags & SVF_CASTAI ) {
			continue;
		}
		// done.
		SV_AddServerCommand( client, (char *)message );
	}
}


/*
==============================================================================

MASTER SERVER FUNCTIONS

==============================================================================
*/

/*
================
SV_MasterHeartbeat

Send a message to the masters every few minutes to
let it know we are alive, and log information.
We will also have a heartbeat sent when a server
changes from empty to non-empty, and full to non-full,
but not on every player enter or exit.
================
*/
#define HEARTBEAT_MSEC  300 * 1000
#define HEARTBEAT_GAME  "Wolfenstein-1"
void SV_MasterHeartbeat( void ) {
	static netadr_t adr[MAX_MASTER_SERVERS];
	int i;

	// "dedicated 1" is for lan play, "dedicated 2" is for inet public play
	if ( !com_dedicated || com_dedicated->integer != 2 ) {
		return;     // only dedicated servers send heartbeats
	}

	// if not time yet, don't send anything
	if ( svs.time < svs.nextHeartbeatTime ) {
		return;
	}
	svs.nextHeartbeatTime = svs.time + HEARTBEAT_MSEC;


	// send to group masters
	for ( i = 0 ; i < MAX_MASTER_SERVERS ; i++ ) {
		if ( !sv_master[i]->string[0] ) {
			continue;
		}

		// see if we haven't already resolved the name
		// resolving usually causes hitches on win95, so only
		// do it when needed
		if ( sv_master[i]->modified ) {
			sv_master[i]->modified = qfalse;

			Com_Printf( "Resolving %s\n", sv_master[i]->string );
			if ( !NET_StringToAdr( sv_master[i]->string, &adr[i] ) ) {
				// if the address failed to resolve, clear it
				// so we don't take repeated dns hits
				Com_Printf( "Couldn't resolve address: %s\n", sv_master[i]->string );
				Cvar_Set( sv_master[i]->name, "" );
				sv_master[i]->modified = qfalse;
				continue;
			}
			if ( !strstr( ":", sv_master[i]->string ) ) {
				adr[i].port = BigShort( PORT_MASTER );
			}
			Com_Printf( "%s resolved to %i.%i.%i.%i:%i\n", sv_master[i]->string,
						adr[i].ip[0], adr[i].ip[1], adr[i].ip[2], adr[i].ip[3],
						BigShort( adr[i].port ) );
		}


		Com_Printf( "Sending heartbeat to %s\n", sv_master[i]->string );
		// this command should be changed if the server info / status format
		// ever incompatably changes
		NET_OutOfBandPrint( NS_SERVER, adr[i], "heartbeat %s\n", HEARTBEAT_GAME );
	}
}

/*
=================
SV_MasterShutdown

Informs all masters that this server is going down
=================
*/
void SV_MasterShutdown( void ) {
	// send a hearbeat right now
	svs.nextHeartbeatTime = -9999;
	SV_MasterHeartbeat();

	// send it again to minimize chance of drops
	svs.nextHeartbeatTime = -9999;
	SV_MasterHeartbeat();

	// when the master tries to poll the server, it won't respond, so
	// it will be removed from the list
}


/*
==============================================================================

CONNECTIONLESS COMMANDS

==============================================================================
*/

/*
================
SVC_Status

Responds with all the info that qplug or qspy can see about the server
and all connected players.  Used for getting detailed information after
the simple info query.
================
*/
void SVC_Status( netadr_t from ) {
	char player[1024];
	char status[MAX_MSGLEN];
	int i;
	client_t    *cl;
	playerState_t   *ps;
	int statusLength;
	int playerLength;
	char infostring[MAX_INFO_STRING];

	// ignore if we are in single player
	if ( Cvar_VariableValue( "g_gametype" ) == GT_SINGLE_PLAYER ) {
		return;
	}

	strcpy( infostring, Cvar_InfoString( CVAR_SERVERINFO ) );

	// echo back the parameter to status. so master servers can use it as a challenge
	// to prevent timed spoofed reply packets that add ghost servers
	Info_SetValueForKey( infostring, "challenge", Cmd_Argv( 1 ) );

	// add "demo" to the sv_keywords if restricted
	if ( Cvar_VariableValue( "fs_restrict" ) ) {
		char keywords[MAX_INFO_STRING];

		Com_sprintf( keywords, sizeof( keywords ), "demo %s",
					 Info_ValueForKey( infostring, "sv_keywords" ) );
		Info_SetValueForKey( infostring, "sv_keywords", keywords );
	}

	status[0] = 0;
	statusLength = 0;

	for ( i = 0 ; i < sv_maxclients->integer ; i++ ) {
		cl = &svs.clients[i];
		if ( cl->state >= CS_CONNECTED ) {
			ps = SV_GameClientNum( i );
			Com_sprintf( player, sizeof( player ), "%i %i \"%s\"\n",
						 ps->persistant[PERS_SCORE], cl->ping, cl->name );
			playerLength = strlen( player );
			if ( statusLength + playerLength >= sizeof( status ) ) {
				break;      // can't hold any more
			}
			strcpy( status + statusLength, player );
			statusLength += playerLength;
		}
	}

	NET_OutOfBandPrint( NS_SERVER, from, "statusResponse\n%s\n%s", infostring, status );
}

/*
================
SVC_Info

Responds with a short info message that should be enough to determine
if a user is interested in a server to do a full status
================
*/
void SVC_Info( netadr_t from ) {
	int i, count;
	char    *gamedir;
	char infostring[MAX_INFO_STRING];

	// ignore if we are in single player
	if ( Cvar_VariableValue( "g_gametype" ) == GT_SINGLE_PLAYER ) {
		return;
	}

	// don't count privateclients
	count = 0;
	for ( i = sv_privateClients->integer ; i < sv_maxclients->integer ; i++ ) {
		if ( svs.clients[i].state >= CS_CONNECTED ) {
			count++;
		}
	}

	infostring[0] = 0;

	// echo back the parameter to status. so servers can use it as a challenge
	// to prevent timed spoofed reply packets that add ghost servers
	Info_SetValueForKey( infostring, "challenge", Cmd_Argv( 1 ) );

	Info_SetValueForKey( infostring, "protocol", va( "%i", PROTOCOL_VERSION ) );
	Info_SetValueForKey( infostring, "hostname", sv_hostname->string );
	Info_SetValueForKey( infostring, "mapname", sv_mapname->string );
	Info_SetValueForKey( infostring, "clients", va( "%i", count ) );
	Info_SetValueForKey( infostring, "sv_maxclients",
						 va( "%i", sv_maxclients->integer - sv_privateClients->integer ) );
	Info_SetValueForKey( infostring, "gametype", va( "%i", sv_gametype->integer ) );
	Info_SetValueForKey( infostring, "pure", va( "%i", sv_pure->integer ) );

	if ( sv_minPing->integer ) {
		Info_SetValueForKey( infostring, "minPing", va( "%i", sv_minPing->integer ) );
	}
	if ( sv_maxPing->integer ) {
		Info_SetValueForKey( infostring, "maxPing", va( "%i", sv_maxPing->integer ) );
	}
	gamedir = Cvar_VariableString( "fs_game" );
	if ( *gamedir ) {
		Info_SetValueForKey( infostring, "game", gamedir );
	}
	Info_SetValueForKey( infostring, "sv_allowAnonymous", va( "%i", sv_allowAnonymous->integer ) );

	// Rafael gameskill
	Info_SetValueForKey( infostring, "gameskill", va( "%i", sv_gameskill->integer ) );
	// done

	NET_OutOfBandPrint( NS_SERVER, from, "infoResponse\n%s", infostring );
}

/*
==============
SV_FlushRedirect

==============
*/
void SV_FlushRedirect( char *outputbuf ) {
	NET_OutOfBandPrint( NS_SERVER, svs.redirectAddress, "print\n%s", outputbuf );
}

/*
===============
SVC_RemoteCommand

An rcon packet arrived from the network.
Shift down the remaining args
Redirect all printfs
===============
*/
void SVC_RemoteCommand( netadr_t from, msg_t *msg ) {
	qboolean valid;
	int i;
	char remaining[1024];
#define SV_OUTPUTBUF_LENGTH ( MAX_MSGLEN - 16 )
	char sv_outputbuf[SV_OUTPUTBUF_LENGTH];

	if ( !strlen( sv_rconPassword->string ) ||
		 strcmp( Cmd_Argv( 1 ), sv_rconPassword->string ) ) {
		valid = qfalse;
		Com_DPrintf( "Bad rcon from %s:\n%s\n", NET_AdrToString( from ), Cmd_Argv( 2 ) );
	} else {
		valid = qtrue;
		Com_DPrintf( "Rcon from %s:\n%s\n", NET_AdrToString( from ), Cmd_Argv( 2 ) );
	}

	// start redirecting all print outputs to the packet
	svs.redirectAddress = from;
	Com_BeginRedirect( sv_outputbuf, SV_OUTPUTBUF_LENGTH, SV_FlushRedirect );

	if ( !strlen( sv_rconPassword->string ) ) {
		Com_Printf( "No rconpassword set.\n" );
	} else if ( !valid ) {
		Com_Printf( "Bad rconpassword.\n" );
	} else {
		remaining[0] = 0;

		for ( i = 2 ; i < Cmd_Argc() ; i++ ) {
			strcat( remaining, Cmd_Argv( i ) );
			strcat( remaining, " " );
		}

		Cmd_ExecuteString( remaining );
	}

	Com_EndRedirect();
}

/*
=================
SV_ConnectionlessPacket

A connectionless packet has four leading 0xff
characters to distinguish it from a game channel.
Clients that are in the game can still send
connectionless packets.
=================
*/
void SV_ConnectionlessPacket( netadr_t from, msg_t *msg ) {
	char    *s;
	char    *c;

	MSG_BeginReadingOOB( msg );
	MSG_ReadLong( msg );        // skip the -1 marker

	s = MSG_ReadStringLine( msg );

	Cmd_TokenizeString( s );

	c = Cmd_Argv( 0 );
	Com_DPrintf( "SV packet %s : %s\n", NET_AdrToString( from ), c );

	if ( !Q_stricmp( c,"getstatus" ) ) {
		SVC_Status( from  );
	} else if ( !Q_stricmp( c,"getinfo" ) ) {
		SVC_Info( from );
	} else if ( !Q_stricmp( c,"getchallenge" ) ) {
		SV_GetChallenge( from );
	} else if ( !Q_stricmp( c,"connect" ) ) {
		SV_DirectConnect( from );
	} else if ( !Q_stricmp( c,"ipAuthorize" ) ) {
		SV_AuthorizeIpPacket( from );
	} else if ( !Q_stricmp( c, "rcon" ) ) {
		SVC_RemoteCommand( from, msg );
	} else if ( !Q_stricmp( c,"disconnect" ) ) {
		// if a client starts up a local server, we may see some spurious
		// server disconnect messages when their new server sees our final
		// sequenced messages to the old client
	} else {
		Com_DPrintf( "bad connectionless packet from %s:\n%s\n"
					 , NET_AdrToString( from ), s );
	}
}


//============================================================================

/*
=================
SV_ReadPackets
=================
*/
void SV_PacketEvent( netadr_t from, msg_t *msg ) {
	int i;
	client_t    *cl;
	int qport;

	// check for connectionless packet (0xffffffff) first
	if ( msg->cursize >= 4 && *(int *)msg->data == -1 ) {
		SV_ConnectionlessPacket( from, msg );
		return;
	}

	// read the qport out of the message so we can fix up
	// stupid address translating routers
	MSG_BeginReadingOOB( msg );
	MSG_ReadLong( msg );                // sequence number
	qport = MSG_ReadShort( msg ) & 0xffff;

	// find which client the message is from
	for ( i = 0, cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ ) {
		if ( cl->state == CS_FREE ) {
			continue;
		}
		if ( !NET_CompareBaseAdr( from, cl->netchan.remoteAddress ) ) {
			continue;
		}
		// it is possible to have multiple clients from a single IP
		// address, so they are differentiated by the qport variable
		if ( cl->netchan.qport != qport ) {
			continue;
		}

		// the IP port can't be used to differentiate them, because
		// some address translating routers periodically change UDP
		// port assignments
		if ( cl->netchan.remoteAddress.port != from.port ) {
			Com_Printf( "SV_ReadPackets: fixing up a translated port\n" );
			cl->netchan.remoteAddress.port = from.port;
		}

		// make sure it is a valid, in sequence packet
		if ( SV_Netchan_Process( cl, msg ) ) {
			// zombie clients still need to do the Netchan_Process
			// to make sure they don't need to retransmit the final
			// reliable message, but they don't do any other processing
			if ( cl->state != CS_ZOMBIE ) {
				cl->lastPacketTime = svs.time;  // don't timeout
				SV_ExecuteClientMessage( cl, msg );
			}
		}
		return;
	}

	// if we received a sequenced packet from an address we don't reckognize,
	// send an out of band disconnect packet to it
	NET_OutOfBandPrint( NS_SERVER, from, "disconnect" );
}


/*
===================
SV_CalcPings

Updates the cl->ping variables
===================
*/
void SV_CalcPings( void ) {
	int i, j;
	client_t    *cl;
	int total, count;
	int delta;
	playerState_t   *ps;

	for ( i = 0 ; i < sv_maxclients->integer ; i++ ) {
		cl = &svs.clients[i];
		if ( cl->state != CS_ACTIVE ) {
			cl->ping = 999;
			continue;
		}
		if ( !cl->gentity ) {
			cl->ping = 999;
			continue;
		}
		if ( cl->gentity->r.svFlags & SVF_BOT ) {
			cl->ping = 0;
			continue;
		}

		total = 0;
		count = 0;
		for ( j = 0 ; j < PACKET_BACKUP ; j++ ) {
			if ( cl->frames[j].messageAcked <= 0 ) {
				continue;
			}
			delta = cl->frames[j].messageAcked - cl->frames[j].messageSent;
			count++;
			total += delta;
		}
		if ( !count ) {
			cl->ping = 999;
		} else {
			cl->ping = total / count;
			if ( cl->ping > 999 ) {
				cl->ping = 999;
			}
		}

		// let the game dll know about the ping
		ps = SV_GameClientNum( i );
		ps->ping = cl->ping;
	}
}

/*
==================
SV_CheckTimeouts

If a packet has not been received from a client for timeout->integer
seconds, drop the conneciton.  Server time is used instead of
realtime to avoid dropping the local client while debugging.

When a client is normally dropped, the client_t goes into a zombie state
for a few seconds to make sure any final reliable message gets resent
if necessary
==================
*/
void SV_CheckTimeouts( void ) {
	int i;
	client_t    *cl;
	int droppoint;
	int zombiepoint;

	droppoint = svs.time - 1000 * sv_timeout->integer;
	zombiepoint = svs.time - 1000 * sv_zombietime->integer;

	for ( i = 0,cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ ) {
		// message times may be wrong across a changelevel
		if ( cl->lastPacketTime > svs.time ) {
			cl->lastPacketTime = svs.time;
		}

		if ( cl->state == CS_ZOMBIE
			 && cl->lastPacketTime < zombiepoint ) {
			Com_DPrintf( "Going from CS_ZOMBIE to CS_FREE for %s\n", cl->name );
			cl->state = CS_FREE;    // can now be reused
			continue;
		}
		// Ridah, AI's don't time out
		if ( cl->gentity && !( cl->gentity->r.svFlags & SVF_CASTAI ) ) {
			if ( cl->state >= CS_CONNECTED && cl->lastPacketTime < droppoint ) {
				// wait several frames so a debugger session doesn't
				// cause a timeout
				if ( ++cl->timeoutCount > 5 ) {
					SV_DropClient( cl, "timed out" );
					cl->state = CS_FREE;    // don't bother with zombie state
				}
			} else {
				cl->timeoutCount = 0;
			}
		}
	}
}


/*
==================
SV_CheckPaused
==================
*/
qboolean SV_CheckPaused( void ) {
	int count;
	client_t    *cl;
	int i;

	if ( !cl_paused->integer ) {
		return qfalse;
	}

	// only pause if there is just a single client connected
	count = 0;
	for ( i = 0,cl = svs.clients ; i < sv_maxclients->integer ; i++,cl++ ) {
		if ( cl->state >= CS_CONNECTED && cl->netchan.remoteAddress.type != NA_BOT ) {
			count++;
		}
	}

	if ( count > 1 ) {
		// don't pause
		sv_paused->integer = 0;
		return qfalse;
	}

	sv_paused->integer = 1;
	return qtrue;
}

/*
==================
SV_Frame

Player movement occurs as a result of packet events, which
happen before SV_Frame is called
==================
*/
#include "sv_tick_profile.inc"
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
#include "../qcommon/cod1_actor_timings.h"
/* Read only already-published values. Pausing and map changes must never
 * cause an early GAME call or advance a clock for the recorder. */
int SV_ReadActorTiming(c1atServer_t *out){
    unsigned i;
    const char *map;
    if(!com_sv_running||!com_sv_running->integer||sv.state!=SS_GAME||sv.restarting||
       !svs.clients||svs.clients[0].state!=CS_ACTIVE||
       svs.clients[0].netchan.remoteAddress.type!=NA_LOOPBACK||!sv_mapname)return 0;
    map=sv_mapname->string;
    if(!map||!*map)return 0;
    for(i=0;map[i];i++){
        unsigned ch=(unsigned char)map[i];
        if(i+1>=sizeof(out->map)||!((ch>='a'&&ch<='z')||(ch>='A'&&ch<='Z')||
           (ch>='0'&&ch<='9')||ch=='_'||ch=='/'||ch=='-'||ch=='.'))return 0;
        out->map[i]=(char)ch;
    }
    out->map[i]=0;out->id=sv.serverId;out->time=svs.time;out->residual=sv.timeResidual;
    out->smooth=sv_frameSmoothing?sv_frameSmoothing->integer:-1;
    return 1;
}
#endif
#include "../qcommon/cod1_shared_dobj.h"
#include "sv_cod1_client_clock.h"

cvar_t *sv_frameSmoothing;
cvar_t *sv_c1SharedDObj;
static svC1ClientClock_t svC1Clock;
static qboolean svC1DrawAllowed;
static qboolean svC1Supported;
static qboolean svXAnimPublish, svXAnimNeedsPublish;
static qboolean svPoseSupported, svPosePublished;
void SV_SetPoseFieldsSupport(qboolean supported) {
    svPoseSupported = supported;
    svPosePublished = qfalse;
}

void SV_SetSharedDObjSupport(qboolean supported) {
    svC1Supported = supported;
}

int SV_C1SP_RenderMsec(int inputMsec, int clientFrame) {
    return SV_C1ClockDraw(&svC1Clock, inputMsec, clientFrame, svC1DrawAllowed && svXAnimPublish && svC1Supported &&
        sv_c1SharedDObj && sv_c1SharedDObj->integer && sv.state == SS_GAME && !sv.restarting &&
        svs.clients && svs.clients[0].state == CS_ACTIVE && svs.clients[0].netchan.remoteAddress.type == NA_LOOPBACK);
}

void SV_C1SP_ResetDraw(void) {
    memset(&svC1Clock, 0, sizeof(svC1Clock));
    svC1DrawAllowed = qfalse;
}

void SV_SetXAnimPublishSupport( qboolean supported ) {
    svXAnimPublish = supported;
    svXAnimNeedsPublish = qfalse;
}
#include "sv_cod1_local_clock.inc"
#include "sv_cod1_frame_work.inc"

void SV_ResetFrameSlices( void ) {
	SV_ClearDObjFrameWork();
	svC1Supported = qfalse;
	SV_C1SP_Reset();
	svXAnimPublish = svXAnimNeedsPublish = qfalse;
    SV_SetPoseFieldsSupport(qfalse);
	SV_TickReset();
	if ( svFrameSlice.started || ( svFrameSlice.supported && sv_frameSmoothing->integer ) ) {
		Com_Printf( "[frame smoothing] opened=%u partial=%u repeated=%u finished=%u barriers=%u aborted=%u\n",
            svFrameSlice.started, svFrameSlice.partialCalls, svFrameSlice.repeated, svFrameSlice.finished,
            svFrameSlice.barriers, (unsigned)(SV_FrameSlicePending() || svFrameSlice.running) );
	}
	memset( &svFrameSlice, 0, sizeof( svFrameSlice ) );
}

static int SV_FrameQuantum(void) {
    int fps = sv_fps->integer;
    if (fps < 1) return 100;
    return fps > 1000 ? 1 : 1000 / fps;
}

static void SV_PublishFrame( qboolean advanced ) {
	qboolean localSnapshot;
	int shadow, transfer;
	uint64_t profilePublish = svTickProbe.start ? SV_TickClock() : 0;
	SV_CheckTimeouts();
	/* Separate from the post-send XAnim transfer. Retries with no new
     * completed simulation keep the previous pose publication. */
    if ( advanced && svPoseSupported )
        svPosePublished = VM_Call(gvm,GAME_COD1_XANIM_PUBLISH,3,COD1_POSE_FIELDS_API,svs.time)==1;
    if ( svXAnimPublish && advanced ) svXAnimNeedsPublish = qtrue;
	localSnapshot = SV_SendClientMessagesForPublish(svC1Supported && svXAnimPublish &&
		sv_c1SharedDObj && sv_c1SharedDObj->integer);
	/* ENGINE 44DA1C/44DA24. A rate-limited send can follow its completed
	 * simulation on a later client frame. Consume the publication once. */
	if ( localSnapshot ) {
		transfer = svXAnimNeedsPublish;
		shadow = SV_C1SP_Open();
		if (transfer) svXAnimNeedsPublish = qfalse;
		if (shadow) {
			VM_Call(gvm, GAME_COD1_XANIM_PUBLISH, transfer ? 1 : 2, (int)C1SP_ABI);
			if (!SV_C1SP_End()) svC1Clock.ready = qfalse;
			else if (transfer) {
				SV_C1ClockPublished(&svC1Clock, sv.timeResidual, SV_FrameQuantum());
				svC1DrawAllowed = qtrue;
			}
		} else if (transfer) {
			VM_Call(gvm, GAME_COD1_XANIM_PUBLISH, 1, 0);
		}
	}
	SV_MasterHeartbeat();
	if ( svTickProbe.start ) {
		uint64_t end = SV_TickClock();
		SV_TickReport( end, profilePublish && end >= profilePublish ? end - profilePublish : 0 );
		svTickProbe.start = 0;
		svTickProbe.split = 0;
	}
}


/* A level-ending RoQ runs in real time. CA_CINEMATIC sends no
 * player commands, so even a short movie can outlast the loopback
 * timeout when the simulation is accelerated. Keep the outgoing GAME
 * clock settled until RoQShutdown consumes nextmap. */
static int SV_LocalMoviePending(void) {
	int i;
	if ( com_dedicated->integer || !CL_LocalClockCinematic() ||
		 sv.state != SS_GAME || sv.restarting || sv_gametype->integer != GT_SINGLE_PLAYER ||
		 !svs.clients || sv_maxclients->integer < 1 || svs.clients[0].state != CS_ACTIVE ||
		 svs.clients[0].netchan.remoteAddress.type != NA_LOOPBACK || !CM_HasV59() ||
		 Cvar_VariableIntegerValue( "g_reloading" ) != RELOAD_NEXTMAP ) {
		return 0;
	}
	for ( i = 1; i < sv_maxclients->integer; ++i ) {
		const client_t *other = svs.clients + i;
		if ( other->state >= CS_CONNECTED && other->netchan.remoteAddress.type != NA_BOT ) {
			return 0;
		}
	}
	return 1;
}

void SV_Frame( int msec ) {
	SV_FrameWithBudget( msec, 0, qfalse );
}

void SV_FrameWithBudget( int msec, int sliceBudgetMsec, qboolean allowPartial ) {
	qboolean due, local, beforeDeadline;
	int frameMsec;
	int startTime;
	uint64_t profileEntry;
	unsigned sliceStart = sliceBudgetMsec > 0 ? (unsigned)Sys_Milliseconds() : 0;

    SV_ClearFrameOffer();
    svFrameSliceDrainMsec = 0;
    profileEntry = SV_TickEntry();

	// the menu kills the server with this cvar
	if ( sv_killserver->integer ) {
		SV_Shutdown( "Server was killed.\n" );
		Cvar_Set( "sv_killserver", "0" );
		return;
	}

	if ( !com_sv_running->integer ) {
		return;
	}

	// allow pause if only the local client is connected
	if ( ( SV_CheckPaused() && !(SV_LocalClockLive() && SV_FrameSlicePending()) ) ||
		 ( SV_LocalMoviePending() && !SV_FrameSlicePending() ) ) {
		svC1DrawAllowed = qfalse;
		return;
	}
	svC1DrawAllowed = qtrue;

	// if it isn't time for the next frame, do nothing
	if ( sv_fps->integer < 1 ) {
		Cvar_Set( "sv_fps", "10" );
	}
	/* Hold the quantum as well as its target when sv_fps changes mid-tick. */
    frameMsec = svFrameSlice.step ? svFrameSlice.step : SV_FrameQuantum();

	sv.timeResidual += msec;

	if ( !com_dedicated->integer ) {
		SV_BotFrame( svs.time + sv.timeResidual );
	}

	if ( com_dedicated->integer && sv.timeResidual < frameMsec ) {
		// NET_Sleep will give the OS time slices until either get a packet
		// or time enough for a server frame has gone by
		NET_Sleep( frameMsec - sv.timeResidual );
		return;
	}

	// if time is about to hit the 32nd bit, kick all clients
	// and clear sv.time, rather
	// than checking for negative time wraparound everywhere.
	// 2giga-milliseconds = 23 days, so it won't be too often
	if ( svs.time > 0x70000000 ) {
		SV_Shutdown( "Restarting server due to time wrapping" );
		Cbuf_AddText( "vstr nextmap\n" );
		return;
	}
	// this can happen considerably earlier when lots of clients play and the map doesn't change
	if ( svs.nextSnapshotEntities >= 0x7FFFFFFE - svs.numSnapshotEntities ) {
		SV_Shutdown( "Restarting server due to numSnapshotEntities wrapping" );
		Cbuf_AddText( "vstr nextmap\n" );
		return;
	}

	if ( sv.restartTime && svs.time >= sv.restartTime ) {
		sv.restartTime = 0;
		Cbuf_AddText( "map_restart 0\n" );
		return;
	}

	SV_LocalClockFrame(frameMsec);
	due = sv.timeResidual >= frameMsec;
    local = allowPartial && SV_CanOpenLocalFrame();
    /* A completed tree which has yet to reach a local snapshot must retain
     * its GAME publication source until the rate-limited send accepts it. */
    beforeDeadline = !due && (SV_FrameSlicePending() || (local && !svXAnimNeedsPublish));
    if (beforeDeadline)
        SV_TickOpenPartial(profileEntry, frameMsec);
    else SV_TickOpen(profileEntry, frameMsec);
    if (due && svTickProbe.start)
        svTickProbe.due = 1 + (sv.timeResidual - frameMsec) / SV_FrameQuantum();
	// update infostrings if anything has been changed
	if ( cvar_modifiedFlags & CVAR_SERVERINFO ) {
		SV_SetConfigstring( CS_SERVERINFO, Cvar_InfoString( CVAR_SERVERINFO ) );
		cvar_modifiedFlags &= ~CVAR_SERVERINFO;
	}
	if ( cvar_modifiedFlags & CVAR_SYSTEMINFO ) {
		SV_SetConfigstring( CS_SYSTEMINFO, Cvar_InfoString_Big( CVAR_SYSTEMINFO ) );
		cvar_modifiedFlags &= ~CVAR_SYSTEMINFO;
	}

	if ( com_speeds->integer ) {
		startTime = Sys_Milliseconds();
	} else {
		startTime = 0;  // quite a compiler warning
	}

	// update ping based on the all received frames
	SV_CalcPings();

	if ( com_dedicated->integer ) {
		SV_BotFrame( svs.time );
	}

    /* ENGINE 44D0F9 opens the next GAME time before the due test.
     * As in GAME 6, loopback usercmds can enter this logical time between
     * partial visits. GAME 11 full and publication still require a due step. */
    if (beforeDeadline) {
        SV_OpenUpcomingFrame(frameMsec);
        SV_TickYield();
    } else {
        while (sv.timeResidual >= frameMsec) {
            sv.timeResidual -= frameMsec;
            svs.time += frameMsec;
            SV_TickNext(svs.time);
            if (svTickProbe.start) svTickProbe.step = frameMsec;
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
            uint64_t atSTEP=C1AT_Clock();
#endif
            SV_RunDueFrame();
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
            C1AT_Span(C1AT_STEP,atSTEP);
#endif
            SV_LocalClockCompleted();
            frameMsec = SV_FrameQuantum();
        }
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
        uint64_t atPUBLISH=C1AT_Clock();
#endif
        SV_PublishFrame(due);
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
        C1AT_Span(C1AT_PUBLISH,atPUBLISH);
#endif
    }
    if (sliceBudgetMsec > 0) {
        unsigned elapsed = (unsigned)Sys_Milliseconds() - sliceStart;
        sliceBudgetMsec = elapsed < (unsigned)sliceBudgetMsec ? sliceBudgetMsec - (int)elapsed : 0;
    }
    CL_R241TraceServerBudget(sliceBudgetMsec, sv.timeResidual, frameMsec);
    if (local && !svXAnimNeedsPublish) SV_OfferFrameSlice(frameMsec, sliceBudgetMsec);

	if ( com_speeds->integer ) {
		time_game = Sys_Milliseconds() - startTime;
	}

}

//============================================================================
