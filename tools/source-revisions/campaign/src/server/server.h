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

// server.h

#include "../game/q_shared.h"
#include "../qcommon/qcommon.h"
#include "../game/g_public.h"
#include "../game/bg_public.h"
#include "../game/cod1_spatial.h"
#include "../game/cod1_dobj.h"
#include "../game/cod1_dobj_export.h"
#include "../game/cod1_precache.h"
#include "../game/cod1_actor_model_apply.h"
#include "../game/cod1_actor_registered_models.h"
#include "../qcommon/cod1_model_resource.h"

//=============================================================================

#define PERS_SCORE              0       // !!! MUST NOT CHANGE, SERVER AND
										// GAME BOTH REFERENCE !!!

#define MAX_ENT_CLUSTERS    16

/* R129: backing padding protects MSG_WriteBits' final <=32-bit Huffman
 * write.  It does not enlarge the logical MAX_MSGLEN wire budget. */
#define SV_MESSAGE_BUFFER_SIZE ( MAX_MSGLEN + ( 4 * sizeof( ( (huff_t *)0 )->nodeList ) / sizeof( node_t ) + 7 ) / 8 + 1 )
/* Netchan_Process retains a four-byte sequence prefix when reassembling. */
#define SV_MESSAGE_PAYLOAD_LIMIT ( MAX_MSGLEN - 4 )

typedef struct svEntity_s {
	struct worldSector_s *worldSector;
	struct svEntity_s *nextEntityInWorldSector;

	entityState_t baseline;         // for delta compression of initial sighting
	int numClusters;                // if -1, use headnode instead
	int clusternums[MAX_ENT_CLUSTERS];
	int lastCluster;                // if all the clusters don't fit in clusternums
	int areanum, areanum2;
	int snapshotCounter;            // used to prevent double adding from portal views
} svEntity_t;

typedef enum {
	SS_DEAD,            // no map loaded
	SS_LOADING,         // spawning level entities
	SS_GAME             // actively running
} serverState_t;

typedef struct {
	serverState_t state;
	qboolean restarting;                // if true, send configstring changes during SS_LOADING
	int serverId;                       // changes each server start
	int restartedServerId;              // serverId before a map_restart
	int checksumFeed;                   //
	int snapshotCounter;                // incremented for each snapshot built
	int timeResidual;                   // <= 1000 / sv_frame->value
	int nextFrameTime;                  // when time > nextFrameTime, process world
	struct cmodel_s *models[MAX_MODELS];
	char            *configstrings[MAX_CONFIGSTRINGS];
	svEntity_t svEntities[MAX_GENTITIES];

	char            *entityParsePoint;  // used during game VM init

	// the game virtual machine will update these on init and changes
	sharedEntity_t  *gentities;
	int gentitySize;
	int num_entities;                   // current number, <= MAX_GENTITIES

	playerState_t   *gameClients;
	int gameClientSize;                 // will be > sizeof(playerState_t) due to game private data

	int restartTime;
} server_t;





typedef struct {
	int areabytes;
	byte areabits[MAX_MAP_AREA_BYTES];                  // portalarea visibility bits
	playerState_t ps;
	int num_entities;
	int first_entity;                   // into the circular sv_packet_entities[]
										// the entities MUST be in increasing state number
										// order, otherwise the delta compression will fail
	int messageSent;                    // time the message was transmitted
	int messageAcked;                   // time the message was acked
	int messageSize;                    // used to rate drop packets
} clientSnapshot_t;

typedef enum {
	CS_FREE,        // can be reused for a new connection
	CS_ZOMBIE,      // client has been disconnected, but don't reuse
					// connection for a couple seconds
	CS_CONNECTED,   // has been assigned to a client_t, but no gamestate yet
	CS_PRIMED,      // gamestate has been sent, but client hasn't sent a usercmd
	CS_ACTIVE       // client is fully in game
} clientState_t;

// RF, now using a global string buffer to hold all reliable commands
//#define	RELIABLE_COMMANDS_MULTI		128
//#define	RELIABLE_COMMANDS_SINGLE	256		// need more for loadgame situations

/* 96 KiB per client, shared by all pending commands and the last ACK.
 * This is an allocation ratio, not a per-command string limit. */
#define RELIABLE_COMMANDS_CHARS     ((96 * 1024) / MAX_SERVER_COMMANDS)

typedef struct {
	int bufSize;
	char    *buf;               // actual strings
	char    **commands;         // pointers to actual strings
	int     *commandLengths;    // lengths of actual strings
	//
	char    *rover;
} reliableCommands_t;

typedef struct client_s {
	clientState_t state;
	qboolean dropInProgress;       // The disconnect broadcast can itself hit a full queue.
	char userinfo[MAX_INFO_STRING];                 // name, etc

	//char			reliableCommands[MAX_SERVER_COMMANDS][MAX_STRING_CHARS];
	reliableCommands_t reliableCommands;
	int reliableSequence;                   // last added reliable message, not necesarily sent or acknowledged yet
	int reliableAcknowledge;                // last acknowledged reliable message
	int reliableSent;                       // last sent reliable message, not necesarily acknowledged yet
	int messageAcknowledge;

	int gamestateMessageNum;                // netchan->outgoingSequence of gamestate
	int challenge;

	usercmd_t lastUsercmd;
	int lastMessageNum;                 // for delta compression
	int lastClientCommand;              // reliable client message sequence
	char lastClientCommandString[MAX_STRING_CHARS];
	sharedEntity_t  *gentity;           // SV_GentityNum(clientnum)
	char name[MAX_NAME_LENGTH];                     // extracted from userinfo, high bits masked

	// downloading
	char downloadName[MAX_QPATH];            // if not empty string, we are downloading
	fileHandle_t download;              // file being downloaded
	int downloadSize;                   // total bytes (can't use EOF because of paks)
	int downloadCount;                  // bytes sent
	int downloadClientBlock;                // last block we sent to the client, awaiting ack
	int downloadCurrentBlock;               // current block number
	int downloadXmitBlock;              // last block we xmited
	unsigned char   *downloadBlocks[MAX_DOWNLOAD_WINDOW];   // the buffers for the download blocks
	int downloadBlockSize[MAX_DOWNLOAD_WINDOW];
	qboolean downloadEOF;               // We have sent the EOF block
	int downloadSendTime;               // time we last got an ack from the client

	int deltaMessage;                   // frame last client usercmd message
	int nextReliableTime;               // svs.time when another reliable command will be allowed
	int lastPacketTime;                 // svs.time when packet was last received
	int lastConnectTime;                // svs.time when connection started
	int nextSnapshotTime;               // send another snapshot when svs.time >= nextSnapshotTime
	qboolean rateDelayed;               // true if nextSnapshotTime was set based on rate instead of snapshotMsec
	int timeoutCount;                   // must timeout a few frames in a row so debugging doesn't break
	clientSnapshot_t frames[PACKET_BACKUP];     // updates can be delta'd from here
	int ping;
	int rate;                           // bytes / second
	int snapshotMsec;                   // requests a snapshot every snapshotMsec unless rate choked
	int pureAuthentic;
	netchan_t netchan;
} client_t;

//=============================================================================


// MAX_CHALLENGES is made large to prevent a denial
// of service attack that could cycle all of them
// out before legitimate users connected
#define MAX_CHALLENGES  1024

#define AUTHORIZE_TIMEOUT   5000

typedef struct {
	netadr_t adr;
	int challenge;
	int time;                       // time the last packet was sent to the autherize server
	int pingTime;                   // time the challenge response was sent to client
	int firstTime;                  // time the adr was first used, for authorize timeout checks
} challenge_t;


#define MAX_MASTERS 8               // max recipients for heartbeat packets


// this structure will be cleared only when the game dll changes
typedef struct {
	qboolean initialized;                   // sv_init has completed

	int time;                               // will be strictly increasing across level changes

	int snapFlagServerBit;                  // ^= SNAPFLAG_SERVERCOUNT every SV_SpawnServer()

	client_t    *clients;                   // [sv_maxclients->integer];
	int numSnapshotEntities;                // sv_maxclients->integer*PACKET_BACKUP*MAX_PACKET_ENTITIES
	int nextSnapshotEntities;               // next snapshotEntities to use
	entityState_t   *snapshotEntities;      // [numSnapshotEntities]
	int nextHeartbeatTime;
	challenge_t challenges[MAX_CHALLENGES]; // to prevent invalid IPs from connecting
	netadr_t redirectAddress;               // for rcon return messages

	netadr_t authorizeAddress;              // for rcon return messages
} serverStatic_t;

//=============================================================================

extern serverStatic_t svs;                  // persistant server info across maps
extern server_t sv;                         // cleared each map
extern vm_t            *gvm;                // game virtual machine

#define MAX_MASTER_SERVERS  5

extern cvar_t  *sv_fps;
extern cvar_t  *sv_timeout;
extern cvar_t  *sv_zombietime;
extern cvar_t  *sv_rconPassword;
extern cvar_t  *sv_privatePassword;
extern cvar_t  *sv_allowDownload;
extern cvar_t  *sv_maxclients;
extern cvar_t  *sv_privateClients;
extern cvar_t  *sv_hostname;
extern cvar_t  *sv_master[MAX_MASTER_SERVERS];
extern cvar_t  *sv_reconnectlimit;
extern cvar_t  *sv_showloss;
extern cvar_t  *sv_padPackets;
extern cvar_t  *sv_killserver;
extern cvar_t  *sv_mapname;
extern cvar_t  *sv_mapChecksum;
extern cvar_t  *sv_serverid;
extern cvar_t  *sv_maxRate;
extern cvar_t  *sv_minPing;
extern cvar_t  *sv_maxPing;
extern cvar_t  *sv_gametype;
extern cvar_t  *sv_pure;
extern cvar_t  *sv_floodProtect;
extern cvar_t  *sv_allowAnonymous;

// Rafael gameskill
extern cvar_t  *sv_gameskill;
// done

extern cvar_t  *sv_reloading;   //----(SA)	added

//===========================================================

//
// sv_main.c
//
void SV_FinalMessage( char *message );
void QDECL SV_SendServerCommand( client_t *cl, const char *fmt, ... );
qboolean SV_Cod1TrySendServerCommand( int clientNum, const char *text );


void SV_AddOperatorCommands( void );
void SV_RemoveOperatorCommands( void );


void SV_MasterHeartbeat( void );
void SV_MasterShutdown( void );




//
// sv_init.c
//
void SV_SetConfigstring( int index, const char *val );
qboolean SV_Cod1TrySetLocalizedConfigstring( int index, const char *val, const char *expected, const char *owner );
qboolean SV_Cod1TryBroadcastLocalized(int,const char*);
qboolean SV_Cod1LocalizedAcquire(char*,int);
qboolean SV_Cod1LocalizedRelease(const char*);
#include "../game/cod1_localized_startup.h"
qboolean SV_Cod1LocalizedStartup(const cod1LocalizedStartup_t*);
int SV_Cod1LocalizedStorageSeparate(const void*,size_t);
void SV_Cod1LocalizedClearMap(void);
void SV_Cod1LocalizedBeginGameModule(void);
void SV_Cod1LocalizedEndGameModule(void);
qboolean SV_Cod1TrySetHudMarker( const char *value, const char *expected );
void SV_GetConfigstring( int index, char *buffer, int bufferSize );

void SV_SetUserinfo( int index, const char *val );
void SV_GetUserinfo( int index, char *buffer, int bufferSize );

void SV_ChangeMaxClients( void );
void SV_SpawnServer( char *server, qboolean killBots );
#define SV_COD1_CAMPAIGN_HANDOFF 1
void SV_Cod1CampaignRestart(char *server);
unsigned SV_Cod1CampaignRetake(const char *target);
unsigned SV_Cod1CampaignTake(const char *target);
void SV_Cod1CampaignArrive(const char *target,unsigned token);
void SV_Cod1MissionInit(void);
void SV_Cod1MissionRemember(void);
unsigned SV_Cod1MissionSelect(char *map);
int SV_Cod1MissionStage(const char *map,unsigned sequence,unsigned *token,int *skill);
void SV_Cod1MissionLaunch(char *map,unsigned token);

//RF, reliable commands
char *SV_GetReliableCommand( client_t *cl, int index );
void SV_FreeAcknowledgedReliableCommands( client_t *cl );
qboolean SV_AddReliableCommand( client_t *cl, int index, const char *cmd );
void SV_InitReliableCommandsForClient( client_t *cl, int commands );
void SV_FreeReliableCommandsForClient( client_t *cl );


//
// sv_client.c
//
void SV_GetChallenge( netadr_t from );

void SV_DirectConnect( netadr_t from );

void SV_AuthorizeIpPacket( netadr_t from );

void SV_ExecuteClientMessage( client_t *cl, msg_t *msg );
void SV_UserinfoChanged( client_t *cl );

void SV_ClientEnterWorld( client_t *client, usercmd_t *cmd );
void SV_DropClient( client_t *drop, const char *reason );

void SV_ExecuteClientCommand( client_t *cl, const char *s, qboolean clientOK );
void SV_ClientThink( client_t *cl, usercmd_t *cmd );

/* Prepared filesystem/window state belongs to client_t.  These fields
 * describe only records serialized into one not-yet-admitted packet. */
typedef struct {
	int xmitBlock;
	int sendTime;
	qboolean clearName;
} svDownloadSend_t;
void SV_WriteDownloadToClient( client_t *cl, msg_t *msg, svDownloadSend_t *send );

//
// sv_ccmds.c
//
void SV_Heartbeat_f( void );

//
// sv_snapshot.c
//
void SV_AddServerCommand( client_t *client, const char *cmd );
void SV_UpdateServerCommandsToClient( client_t *client, msg_t *msg );
void SV_WriteFrameToClient( client_t *client, msg_t *msg );
qboolean SV_SendMessageToClient( msg_t *msg, client_t *client );
void SV_DeferClientMessage( client_t *client );
void SV_SendClientMessages( void );
qboolean SV_SendClientMessagesWithResult( void );
void SV_SendClientSnapshot( client_t *client );

//
// sv_game.c
//
int SV_NumForGentity( sharedEntity_t *ent );
sharedEntity_t *SV_GentityNum( int num );
playerState_t *SV_GameClientNum( int num );
svEntity_t  *SV_SvEntityForGentity( sharedEntity_t *gEnt );
sharedEntity_t *SV_GEntityForSvEntity( svEntity_t *svEnt );
void        SV_InitGameProgs( void );
void        SV_ShutdownGameProgs( void );
void SV_SetFrameSliceSupport( qboolean supported );
void SV_SetXAnimPublishSupport( qboolean supported );
void SV_SetPoseFieldsSupport( qboolean supported );
void SV_ResetFrameSlices( void );
void        SV_RestartGameProgs( void );
qboolean    SV_inPVS( const vec3_t p1, const vec3_t p2 );
qboolean SV_GetTag( int clientNum, char *tagname, orientation_t * or );

//
// sv_bot.c
//
void        SV_BotFrame( int time );
int         SV_BotAllocateClient( void );
void        SV_BotFreeClient( int clientNum );

void        SV_BotInitCvars( void );
int         SV_BotLibSetup( void );
int         SV_BotLibShutdown( void );
int         SV_BotGetSnapshotEntity( int client, int ent );
int         SV_BotGetConsoleMessage( int client, char *buf, int size );

int BotImport_DebugPolygonCreate( int color, int numPoints, vec3_t *points );
void BotImport_DebugPolygonDelete( int id );

//============================================================
//
// high level object sorting to reduce interaction tests
//

void SV_ClearWorld( void );
// called after the world model has been loaded, before linking any entities

void SV_UnlinkEntity( sharedEntity_t *ent );
// call before removing an entity, and before trying to move one,
// so it doesn't clip against itself

void SV_LinkEntity( sharedEntity_t *ent );
// Needs to be called any time an entity changes origin, mins, maxs,
// or solid.  Automatically unlinks if needed.
// sets ent->v.absmin and ent->v.absmax
// sets ent->leafnums[] for pvs determination even if the entity
// is not solid


clipHandle_t SV_ClipHandleForEntity( const sharedEntity_t *ent );


void SV_SectorList_f( void );


int SV_AreaEntities( const vec3_t mins, const vec3_t maxs, int *entityList, int maxcount );
// fills in a table of entity numbers with entities that have bounding boxes
// that intersect the given area.  It is possible for a non-axial bmodel
// to be returned that doesn't actually intersect the area on an exact
// test.
// returns the number of pointers filled in
// The world entity is never returned in this list.


int SV_PointContents( const vec3_t p, int passEntityNum );
// returns the CONTENTS_* value from the world and all entities at the given point.


void SV_Trace( trace_t *results, const vec3_t start, const vec3_t mins, const vec3_t maxs, const vec3_t end, int passEntityNum, int contentmask, int capsule );
void SV_TraceUseEntity(trace_t *results, const vec3_t start, const vec3_t end, int entityNum);
/* R103 checked native-only imports; no shared entity layout extension. */
int SV_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *query, trace_t *results);
int SV_Cod1SpatialArea(const cod1SpatialAreaQuery_t *query, int *slots, int capacity, int *count);
int SV_Cod1SpatialSight(const cod1SpatialSightQuery_t *query, int *blocked);
int SV_Cod1SpatialActorLink(const cod1SpatialActorLink_t *request);
int SV_Cod1SpatialActorUnlink(const cod1SpatialActorUnlink_t *request);
int SV_Cod1PathSight(const cod1PathSightQuery_t*,int*);
int SV_Cod1PathWorldSight(const cod1SpatialTraceQuery_t*,int*);
int SV_Cod1BoxSight(const cod1SpatialTraceQuery_t *, int *);
int SV_Cod1PointSight(const cod1SpatialTraceQuery_t *, int previous, int *out);
int SV_Cod1SpatialActorContents(const cod1SpatialActorContents_t *request);
int SV_Cod1SpatialSceneReset(const cod1SpatialSceneReset_t *request);
int SV_Cod1DObjTree(const cod1TreeSelect_t *, cod1TreeResult_t *);
int SV_Cod1TransferEntityTrees(void);
int SV_Cod1DObjScriptTag(const cod1ScriptTagRequest_t *,cod1ScriptTagResult_t *);
int SV_Cod1DObjPlayback(const cod1PlayRequest_t *,const cod1PlayLayout_t *,cod1PlayResult_t *,cod1PlayBatch_t *);
int SV_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *, cod1ScriptModelResult_t *);
int SV_Cod1DObjBuild(const cod1DObjBuild_t *request, cod1DObjSummary_t *summary);
int SV_Cod1DObjFree(const cod1DObjFree_t *request);
int SV_Cod1DObjSceneReset(const cod1DObjSceneReset_t *request);
int SV_Cod1DObjQuery(const cod1DObjQuery_t *request, cod1DObjQueryResult_t *out);
int SV_Cod1DObjExport(const cod1DObjExportRequest_t *request,
    cod1DObjExportResult_t *out, size_t outBytes);

/* R89 private port API: a point ray against one positive BSP59 inline model.
 * Includes zero-content brush/curve geometry without changing normal masks.
 * Invalid input/model returns a clear trace. This is not a retail syscall. */
void CM_TraceUseInlineModel(trace_t *results, const vec3_t start, const vec3_t end,
    clipHandle_t model, const vec3_t origin, const vec3_t angles);
// mins and maxs are relative

// if the entire move stays in a solid volume, trace.allsolid will be set,
// trace.startsolid will be set, and trace.fraction will be 0

// if the starting point is in a solid, it will be allowed to move out
// to an open area

// passEntityNum is explicitly excluded from clipping checks (normally ENTITYNUM_NONE)


void SV_ClipToEntity( trace_t *trace, const vec3_t start, const vec3_t mins, const vec3_t maxs, const vec3_t end, int entityNum, int contentmask, int capsule );
// clip to a specific entity

//
// sv_net_chan.c
//
qboolean SV_MessageFitsWithEOF( const msg_t *msg );
qboolean SV_Netchan_Transmit( client_t *client, msg_t *msg );
void SV_Netchan_TransmitNextFragment( netchan_t *chan );
qboolean SV_Netchan_Process( client_t *client, msg_t *msg );

int SV_Cod1ModelPrecache(const cod1ModelPrecache_t *request);
int SV_Cod1ModelResourceReference(const cod1ModelResourceReference_t *request,
                                cod1ModelResourceReference_t *out);
int SV_Cod1ModelBounds(const cod1ModelResourceReference_t*,cod1ModelBounds_t*);
int SV_Cod1ModelPartName(const cod1ModelResourceReference_t*,int32_t,cod1ModelPartNameResult_t*);
int SV_Cod1CopyRegisteredModel(const cod1ModelResourceReference_t *reference,
    c1mrResource_t *out);
int SV_Cod1ActorModelApply(const cod1ActorModelApply_t *request,
    cod1ActorModelApplyResult_t *out);
int SV_Cod1ActorRegisteredModelsApply(const cod1ActorRegisteredModelsApply_t *request,
    cod1ActorModelApplyResult_t *out);
void SV_Cod1PrecacheClearScene(void);
