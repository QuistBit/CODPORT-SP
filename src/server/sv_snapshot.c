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
/* This unit also builds against the historical snapshot wire layout. */
qboolean SV_FrameSlicePending(void);
void SV_FinishFrameSlice(void);

#include "sv_cod1_shared_api.h"
#include "../game/bg_cod1_lean.h"
#include "../game/bg_cod1_vehicle_compass14.h"
#include "../game/bg_cod1_script_entity.h"
int SV_Cod1CopyScriptPose(const sharedEntity_t *, entityState_t *, int);


qboolean SV_Cod1UnmountedSnapshotCurrent(const sharedEntity_t *ent);

/*
=============================================================================

Delta encode a client frame onto the network channel

A normal server packet will look like:

4	sequence number (high bit set if an oversize fragment)
<optional reliable commands>
1	svc_snapshot
4	last client reliable command
4	serverTime
1	lastframe for delta compression
1	snapFlags
1	areaBytes
<areabytes>
<playerstate>
<packetentities>

=============================================================================
*/

/*
=============
SV_EmitPacketEntities

Writes a delta update of an entityState_t list to the message.
=============
*/
static void SV_EmitPacketEntities( clientSnapshot_t *from, clientSnapshot_t *to, msg_t *msg ) {
	entityState_t   *oldent, *newent;
	int oldindex, newindex;
	int oldnum, newnum;
	int from_num_entities;

	// generate the delta update
	if ( !from ) {
		from_num_entities = 0;
	} else {
		from_num_entities = from->num_entities;
	}

	newent = NULL;
	oldent = NULL;
	newindex = 0;
	oldindex = 0;
	while ( newindex < to->num_entities || oldindex < from_num_entities ) {
		if ( newindex >= to->num_entities ) {
			newnum = 9999;
		} else {
			newent = &svs.snapshotEntities[( to->first_entity + newindex ) % svs.numSnapshotEntities];
			newnum = newent->number;
		}

		if ( oldindex >= from_num_entities ) {
			oldnum = 9999;
		} else {
			oldent = &svs.snapshotEntities[( from->first_entity + oldindex ) % svs.numSnapshotEntities];
			oldnum = oldent->number;
		}

		if ( newnum == oldnum ) {
			// delta update from old position
			// because the force parm is qfalse, this will not result
			// in any bytes being emited if the entity has not changed at all
			MSG_WriteDeltaEntity( msg, oldent, newent, qfalse );
			oldindex++;
			newindex++;
			continue;
		}

		if ( newnum < oldnum ) {
			// this is a new entity, send it from the baseline
			MSG_WriteDeltaEntity( msg, &sv.svEntities[newnum].baseline, newent, qtrue );
			newindex++;
			continue;
		}

		if ( newnum > oldnum ) {
			// the old entity isn't present in the new message
			MSG_WriteDeltaEntity( msg, oldent, NULL, qtrue );
			oldindex++;
			continue;
		}
	}

	MSG_WriteBits( msg, ( MAX_GENTITIES - 1 ), GENTITYNUM_BITS );   // end of packetentities
}



/*
==================
SV_WriteSnapshotToClient
==================
*/
static void SV_WriteSnapshotToClient( client_t *client, msg_t *msg ) {
	clientSnapshot_t    *frame, *oldframe;
	int lastframe;
	int i;
	int snapFlags;

	// this is the snapshot we are creating
	frame = &client->frames[ client->netchan.outgoingSequence & PACKET_MASK ];

	// try to use a previous frame as the source for delta compressing the snapshot
	if ( client->deltaMessage <= 0 || client->state != CS_ACTIVE ) {
		// client is asking for a retransmit
		oldframe = NULL;
		lastframe = 0;
	} else if ( client->netchan.outgoingSequence - client->deltaMessage
				>= ( PACKET_BACKUP - 3 ) ) {
		// client hasn't gotten a good message through in a long time
		Com_DPrintf( "%s: Delta request from out of date packet.\n", client->name );
		oldframe = NULL;
		lastframe = 0;
	} else {
		// we have a valid snapshot to delta from
		oldframe = &client->frames[ client->deltaMessage & PACKET_MASK ];
		lastframe = client->netchan.outgoingSequence - client->deltaMessage;

		// the snapshot's entities may still have rolled off the buffer, though
		if ( oldframe->first_entity <= svs.nextSnapshotEntities - svs.numSnapshotEntities ) {
			Com_DPrintf( "%s: Delta request from out of date entities.\n", client->name );
			oldframe = NULL;
			lastframe = 0;
		}
	}

	MSG_WriteByte( msg, svc_snapshot );

	// NOTE, MRE: now sent at the start of every message from server to client
	// let the client know which reliable clientCommands we have received
	//MSG_WriteLong( msg, client->lastClientCommand );

	// send over the current server time so the client can drift
	// its view of time to try to match
	MSG_WriteLong( msg, svs.time );

	// what we are delta'ing from
	MSG_WriteByte( msg, lastframe );

	snapFlags = svs.snapFlagServerBit;
	if ( client->rateDelayed ) {
		snapFlags |= SNAPFLAG_RATE_DELAYED;
	}
	if ( client->state != CS_ACTIVE ) {
		snapFlags |= SNAPFLAG_NOT_ACTIVE;
	}

	MSG_WriteByte( msg, snapFlags );

	// send over the areabits
	MSG_WriteByte( msg, frame->areabytes );
	MSG_WriteData( msg, frame->areabits, frame->areabytes );

	// delta encode the playerstate
	if ( oldframe ) {
		MSG_WriteDeltaPlayerstate( msg, &oldframe->ps, &frame->ps );
	} else {
		MSG_WriteDeltaPlayerstate( msg, NULL, &frame->ps );
	}

	// delta encode the entities
	SV_EmitPacketEntities( oldframe, frame, msg );

	// padding for rate debugging
	if ( sv_padPackets->integer ) {
		for ( i = 0 ; i < sv_padPackets->integer && !msg->overflowed ; i++ ) {
			MSG_WriteByte( msg, svc_nop );
		}
	}
}


/*
==================
SV_UpdateServerCommandsToClient

(re)send all server commands the client hasn't acknowledged yet
==================
*/
void SV_UpdateServerCommandsToClient( client_t *client, msg_t *msg ) {
	int i;

	// write any unacknowledged serverCommands
	for ( i = client->reliableAcknowledge ; i < client->reliableSequence && !msg->overflowed ; ) {
		i++;
		MSG_WriteByte( msg, svc_serverCommand );
		MSG_WriteLong( msg, i );
		//MSG_WriteString( msg, client->reliableCommands[ i & (MAX_SERVER_COMMANDS-1) ] );
		MSG_WriteString( msg, SV_GetReliableCommand( client, i & ( MAX_SERVER_COMMANDS - 1 ) ) );
	}
	/* Serialization is not send admission.  The complete checked sender
	 * commits reliableSent only after mandatory payload and EOF fit. */
}

/*
=============================================================================

Build a client snapshot structure

=============================================================================
*/

//#define	MAX_SNAPSHOT_ENTITIES	1024
#define MAX_SNAPSHOT_ENTITIES   2048

typedef struct {
	int numSnapshotEntities;
	int snapshotEntities[MAX_SNAPSHOT_ENTITIES];
    int hiddenTanks[C1VCM14_COUNT],tankCount;
} snapshotEntityNumbers_t;

/* GAME 12CF6/3F1E0 cycles by entity number, sending one distant
 * marker per update. Each local snapshot owns its outgoing copy. */
static void SV_Cod1TankMarker(const snapshotEntityNumbers_t *list,playerState_t *ps,const float eye[3]){
    static int sequence,last=-1;
    int i,start=0;
    if(sequence!=sv.serverId){sequence=sv.serverId;last=-1;}
    C1VCM14_Write(ps,0);
    if(!list->tankCount){last=-1;return;}
    while(start<list->tankCount&&list->hiddenTanks[start]<=last)start++;
    for(i=0;i<list->tankCount;i++){
        int n=list->hiddenTanks[(start+i)%list->tankCount];
        sharedEntity_t *ent=SV_GentityNum(n);
        int slot=C1VCM14_Slot(&ent->s);
        uint32_t word;
        if(slot<0||!ent->r.linked||(ent->r.svFlags&SVF_NOCLIENT)||
           (sv.svEntities[n].snapshotCounter==sv.snapshotCounter&&!(ent->s.eFlags&EF_NODRAW)))continue;
        word=C1VCM14_Pack((unsigned)slot,eye,ent->r.currentOrigin,ent->r.currentAngles[YAW]);
        if(!word)continue;
        C1VCM14_Write(ps,word);last=n;return;
    }
    last=-1;
}

/*
=======================
SV_QsortEntityNumbers
=======================
*/
static int QDECL SV_QsortEntityNumbers( const void *a, const void *b ) {
	int *ea, *eb;

	ea = (int *)a;
	eb = (int *)b;

	if ( *ea == *eb ) {
		Com_Error( ERR_DROP, "SV_QsortEntityStates: duplicated entity" );
	}

	if ( *ea < *eb ) {
		return -1;
	}

	return 1;
}


/*
===============
SV_AddEntToSnapshot
===============
*/
static void SV_AddEntToSnapshot( svEntity_t *svEnt, sharedEntity_t *gEnt, snapshotEntityNumbers_t *eNums ) {
	// if we have already added this entity to this snapshot, don't add again
	if ( svEnt->snapshotCounter == sv.snapshotCounter ) {
		return;
	}
	svEnt->snapshotCounter = sv.snapshotCounter;

	// if we are full, silently discard entities
	if ( eNums->numSnapshotEntities == MAX_SNAPSHOT_ENTITIES ) {
		return;
	}

	eNums->snapshotEntities[ eNums->numSnapshotEntities ] = gEnt->s.number;
	eNums->numSnapshotEntities++;
}

/*
===============
SV_AddEntitiesVisibleFromPoint
===============
*/
static void SV_AddEntitiesVisibleFromPoint( vec3_t origin, clientSnapshot_t *frame,
//									snapshotEntityNumbers_t *eNums, qboolean portal, clientSnapshot_t *oldframe, qboolean localClient ) {
//									snapshotEntityNumbers_t *eNums, qboolean portal ) {
											snapshotEntityNumbers_t *eNums, qboolean portal, qboolean localClient  ) {
	int e, i;
	sharedEntity_t *ent, *playerEnt;
	svEntity_t  *svEnt;
	int l;
	int clientarea, clientcluster;
	int leafnum;
	int c_fullsend;
	qboolean cod1Local;
	byte    *clientpvs;
	byte    *bitvector;

	// during an error shutdown message we may need to transmit
	// the shutdown message after the server has shutdown, so
	// specfically check for it
	if ( !sv.state ) {
		return;
	}

	leafnum = CM_PointLeafnum( origin );
	clientarea = CM_LeafArea( leafnum );
	clientcluster = CM_LeafCluster( leafnum );

	// calculate the visible areas
	frame->areabytes = CM_WriteAreaBits( frame->areabits, clientarea );

	clientpvs = CM_ClusterPVS( clientcluster );

	c_fullsend = 0;
	cod1Local = localClient && sv_gametype->integer == GT_SINGLE_PLAYER && CM_HasV59();

	playerEnt = SV_GentityNum( frame->ps.clientNum );

	for ( e = 0 ; e < sv.num_entities ; e++ ) {
		ent = SV_GentityNum( e );

		// never send entities that aren't linked in
		if ( !ent->r.linked ) {
			continue;
		}

		if ( ent->s.number != e ) {
			Com_DPrintf( "FIXING ENT->S.NUMBER!!!\n" );
			ent->s.number = e;
		}

		// entities can be flagged to explicitly not be sent to the client
		if ( (ent->r.svFlags & SVF_NOCLIENT) && !SV_Cod1UnmountedSnapshotCurrent(ent) ) {
			continue;
		}

		// entities can be flagged to be sent to only one client
		if ( ent->r.svFlags & SVF_SINGLECLIENT ) {
			if ( ent->r.singleClient != frame->ps.clientNum ) {
				continue;
			}
		}
		// entities can be flagged to be sent to everyone but one client
		if ( ent->r.svFlags & SVF_NOTSINGLECLIENT ) {
			if ( ent->r.singleClient == frame->ps.clientNum ) {
				continue;
			}
		}

		svEnt = SV_SvEntityForGentity( ent );

		// don't double add an entity through portals
		if ( svEnt->snapshotCounter == sv.snapshotCounter ) {
			continue;
		}

		// if this client is viewing from a camera, only add ents visible from portal ents
		if ( ( playerEnt->s.eFlags & EF_VIEWING_CAMERA ) && !portal ) {
			if ( ent->r.svFlags & SVF_PORTAL ) {
				SV_AddEntToSnapshot( svEnt, ent, eNums );
//				SV_AddEntitiesVisibleFromPoint( ent->s.origin2, frame, eNums, qtrue, oldframe, localClient );
				SV_AddEntitiesVisibleFromPoint( ent->s.origin2, frame, eNums, qtrue, localClient );
			}
			continue;
		}

		// broadcast entities are always sent
		if ( ent->r.svFlags & SVF_BROADCAST ) {
			SV_AddEntToSnapshot( svEnt, ent, eNums );
			continue;
		}

		/* CoD SP 44D709..44D716 admits a linked entity with zero clusters
		 * before either area or PVS lookup. A box can touch only leaves
		 * with cluster -1 (44DE91), including above the playable world.
		 * Preserve the separate legacy portal and visibility dummy paths. */
		if ( cod1Local && !svEnt->numClusters &&
			 !( ent->r.svFlags & ( SVF_PORTAL | SVF_VISDUMMY | SVF_VISDUMMY_MULTIPLE ) ) ) {
			SV_AddEntToSnapshot( svEnt, ent, eNums );
			continue;
		}

		// ignore if not touching a PV leaf
		// check area
		if ( !CM_AreasConnected( clientarea, svEnt->areanum ) ) {
			// doors can legally straddle two areas, so
			// we may need to check another one
			if ( !CM_AreasConnected( clientarea, svEnt->areanum2 ) ) {
				goto notVisible;    // blocked by a door
			}
		}

		bitvector = clientpvs;

		// check individual leafs
		if ( !svEnt->numClusters ) {
			goto notVisible;
		}
		l = 0;
		for ( i = 0 ; i < svEnt->numClusters ; i++ ) {
			l = svEnt->clusternums[i];
			if ( bitvector[l >> 3] & ( 1 << ( l & 7 ) ) ) {
				break;
			}
		}

		// if we haven't found it to be visible,
		// check overflow clusters that coudln't be stored
		if ( i == svEnt->numClusters ) {
			if ( svEnt->lastCluster ) {
				for ( ; l <= svEnt->lastCluster ; l++ ) {
					if ( bitvector[l >> 3] & ( 1 << ( l & 7 ) ) ) {
						break;
					}
				}
				if ( l == svEnt->lastCluster ) {
					goto notVisible;    // not visible
				}
			} else {
				goto notVisible;
			}
		}

		//----(SA) added "visibility dummies"
		if ( ent->r.svFlags & SVF_VISDUMMY ) {
			sharedEntity_t *ment = 0;

			//find master;
			ment = SV_GentityNum( ent->s.otherEntityNum );

			if ( ment ) {
				svEntity_t *master = 0;
				master = SV_SvEntityForGentity( ment );

				if ( master->snapshotCounter == sv.snapshotCounter || !ment->r.linked ) {
					goto notVisible;
					//continue;
				}

				SV_AddEntToSnapshot( master, ment, eNums );
			}
			goto notVisible;
			//continue;	// master needs to be added, but not this dummy ent
		}
		//----(SA) end
		else if ( ent->r.svFlags & SVF_VISDUMMY_MULTIPLE ) {
			{
				int h;
				sharedEntity_t *ment = 0;
				svEntity_t *master = 0;

				for ( h = 0; h < sv.num_entities; h++ )
				{
					ment = SV_GentityNum( h );

					if ( ment == ent ) {
						continue;
					}

					if ( ment ) {
						master = SV_SvEntityForGentity( ment );
					} else {
						continue;
					}

					if ( !( ment->r.linked ) ) {
						continue;
					}

					if ( ment->s.number != h ) {
						Com_DPrintf( "FIXING vis dummy multiple ment->S.NUMBER!!!\n" );
						ment->s.number = h;
					}

					if ( (ment->r.svFlags & SVF_NOCLIENT) && !SV_Cod1UnmountedSnapshotCurrent(ment) ) {
						continue;
					}

					if ( master->snapshotCounter == sv.snapshotCounter ) {
						continue;
					}

					if ( ment->s.otherEntityNum == ent->s.number ) {
						SV_AddEntToSnapshot( master, ment, eNums );
					}
				}
				goto notVisible;
			}
		}

		// add it
		SV_AddEntToSnapshot( svEnt, ent, eNums );

		// if its a portal entity, add everything visible from its camera position
		if ( ent->r.svFlags & SVF_PORTAL ) {
//			SV_AddEntitiesVisibleFromPoint( ent->s.origin2, frame, eNums, qtrue, oldframe, localClient );
			SV_AddEntitiesVisibleFromPoint( ent->s.origin2, frame, eNums, qtrue, localClient );
		}

		continue;

notVisible:
        /* Use the actual snapshot visibility decision, including portal
         * reachability. Never force the model into the visible set. */
        if(!portal&&sv_gametype->integer==GT_SINGLE_PLAYER&&
           eNums->tankCount<C1VCM14_COUNT&&C1VCM14_Slot(&ent->s)>=0)
            eNums->hiddenTanks[eNums->tankCount++]=e;

		// Ridah, if this entity has changed events, then send it regardless of whether we can see it or not
		// DHM - Nerve :: not in multiplayer please
		if ( sv_gametype->integer == GT_SINGLE_PLAYER && localClient ) {
			if ( ent->r.eventTime == svs.time ) {
				ent->s.eFlags |= EF_NODRAW;     // don't draw, just process event
				SV_AddEntToSnapshot( svEnt, ent, eNums );
			} else if ( ent->s.eType == ET_PLAYER ) {
				// keep players around if they are alive and active (so sounds dont get messed up)
				if ( !( ent->s.eFlags & EF_DEAD ) ) {
					ent->s.eFlags |= EF_NODRAW;     // don't draw, just process events and sounds
					SV_AddEntToSnapshot( svEnt, ent, eNums );
				}
			}
		}

	}
}

/*
=============
SV_BuildClientSnapshot

Decides which entities are going to be visible to the client, and
copies off the playerstate and areabits.

This properly handles multiple recursive portals, but the render
currently doesn't.

For viewing through other player's eyes, clent can be something other than client->gentity
=============
*/
static void SV_BuildClientSnapshot( client_t *client ) {
	vec3_t org;
//	clientSnapshot_t			*frame, *oldframe;
	clientSnapshot_t            *frame;
	snapshotEntityNumbers_t entityNumbers;
	int i;
	sharedEntity_t              *ent;
	entityState_t               *state;
	svEntity_t                  *svEnt;
	sharedEntity_t              *clent;
	int clientNum;
	playerState_t               *ps;

	// bump the counter used to prevent double adding
	sv.snapshotCounter++;

	// this is the frame we are creating
	frame = &client->frames[ client->netchan.outgoingSequence & PACKET_MASK ];

//	// try to use a previous frame as the source for delta compressing the snapshot
//	if ( client->deltaMessage <= 0 || client->state != CS_ACTIVE ) {
//		// client is asking for a retransmit
//		oldframe = NULL;
//	} else if ( client->netchan.outgoingSequence - client->deltaMessage
//		>= (PACKET_BACKUP - 3) ) {
//		// client hasn't gotten a good message through in a long time
//		Com_DPrintf ("%s: Delta request from out of date packet.\n", client->name);
//		oldframe = NULL;
//	} else {
//		// we have a valid snapshot to delta from
//		oldframe = &client->frames[ client->deltaMessage & PACKET_MASK ];
//
//		// the snapshot's entities may still have rolled off the buffer, though
//		if ( oldframe->first_entity <= svs.nextSnapshotEntities - svs.numSnapshotEntities ) {
//			Com_DPrintf ("%s: Delta request from out of date entities.\n", client->name);
//			oldframe = NULL;
//		}
//	}

	// clear everything in this snapshot
	entityNumbers.numSnapshotEntities = 0;
    entityNumbers.tankCount=0;
	memset( frame->areabits, 0, sizeof( frame->areabits ) );
	/* GAME init can unbind gentity while a full restart keeps client frames.
	 * No old ring/player data may escape in the inactive pre-Begin snapshot.
	 * Reliable delivery/rate/ping fields remain owned by the send path. */
	frame->areabytes = 0;
	memset( &frame->ps, 0, sizeof( frame->ps ) );
	frame->num_entities = 0;
	frame->first_entity = svs.nextSnapshotEntities;

	clent = client->gentity;
	if ( !clent || client->state == CS_ZOMBIE ) {
		return;
	}

	// grab the current playerState_t
	ps = SV_GameClientNum( client - svs.clients );
	frame->ps = *ps;

	// never send client's own entity, because it can
	// be regenerated from the playerstate
	clientNum = frame->ps.clientNum;
	if ( clientNum < 0 || clientNum >= MAX_GENTITIES ) {
		Com_Error( ERR_DROP, "SV_SvEntityForGentity: bad gEnt" );
	}
	svEnt = &sv.svEntities[ clientNum ];

	svEnt->snapshotCounter = sv.snapshotCounter;

	// find the client's viewpoint
	VectorCopy( ps->origin, org );
	org[2] += BG_Cod1LeanActive(ps)?BG_Cod1LeanEyeHeight(ps):ps->viewheight;

//----(SA)	added for 'lean'
	// need to account for lean, so areaportal doors draw properly
    if(BG_Cod1LeanActive(ps)) {
        COD1_LeanOffset(org,ps->viewangles[YAW],ps->leanf,16,20);
    } else if ( frame->ps.leanf != 0 ) {
		vec3_t right, v3ViewAngles;
		VectorCopy( ps->viewangles, v3ViewAngles );
		v3ViewAngles[2] += frame->ps.leanf / 2.0f;
		AngleVectors( v3ViewAngles, NULL, right, NULL );
		VectorMA( org, frame->ps.leanf, right, org );
	}
//----(SA)	end

    /* Follow the same generation of the local diagnostic eye used by CGAME.
     * Keep area bits, cluster PVS and the regular snapshot filters intact. */
    if (client->netchan.remoteAddress.type==NA_LOOPBACK) {
        extern int SV_RenderBspActive(void);
        if (SV_RenderBspActive()) {
            int serial;
            vec3_t eye;
            if (sscanf(Cvar_VariableString("rt_bspView"),"%d %f %f %f",&serial,
                       &eye[0],&eye[1],&eye[2])==4 && serial>0 &&
                serial==Cvar_VariableIntegerValue("rt_serial")) VectorCopy(eye,org);
        }
    }

	// add all the entities directly visible to the eye, which
	// may include portal entities that merge other viewpoints
	SV_AddEntitiesVisibleFromPoint( org, frame, &entityNumbers, qfalse, client->netchan.remoteAddress.type == NA_LOOPBACK );
//	SV_AddEntitiesVisibleFromPoint( org, frame, &entityNumbers, qfalse, oldframe, client->netchan.remoteAddress.type == NA_LOOPBACK );

	// if there were portals visible, there may be out of order entities
	// in the list which will need to be resorted for the delta compression
	// to work correctly.  This also catches the error condition
	// of an entity being included twice.
	qsort( entityNumbers.snapshotEntities, entityNumbers.numSnapshotEntities,
		   sizeof( entityNumbers.snapshotEntities[0] ), SV_QsortEntityNumbers );

    if(sv_gametype->integer==GT_SINGLE_PLAYER&&client==svs.clients)
        SV_Cod1TankMarker(&entityNumbers,&frame->ps,org);

	// now that all viewpoint's areabits have been OR'd together, invert
	// all of them to make it a mask vector, which is what the renderer wants
	for ( i = 0 ; i < MAX_MAP_AREA_BYTES / 4 ; i++ ) {
		( (int *)frame->areabits )[i] = ( (int *)frame->areabits )[i] ^ -1;
	}

	// copy the entity states out
	frame->num_entities = 0;
	frame->first_entity = svs.nextSnapshotEntities;
	for ( i = 0 ; i < entityNumbers.numSnapshotEntities ; i++ ) {
		ent = SV_GentityNum( entityNumbers.snapshotEntities[i] );
		state = &svs.snapshotEntities[svs.nextSnapshotEntities % svs.numSnapshotEntities];
		*state = ent->s;
        if (client->netchan.remoteAddress.type == NA_LOOPBACK &&
            state->eType == ET_GENERAL && (state->density == COD1_SCRIPT_MODEL_NET_MARKER ||
                                           state->density == COD1_VEHICLE_NET_MARKER) &&
            SV_Cod1CopyScriptPose(ent, state, svs.time) < 0) {
            static int lastWarning;
            if (!lastWarning || svs.time < lastWarning || svs.time - lastWarning >= 1000) {
                lastWarning = svs.time;
                Com_DPrintf("[script_pose] unavailable snapshot bank for entity %d\n", state->number);
            }
        }
		svs.nextSnapshotEntities++;
		// this should never hit, map should always be restarted first in SV_Frame
		if ( svs.nextSnapshotEntities >= 0x7FFFFFFE ) {
			Com_Error( ERR_FATAL, "svs.nextSnapshotEntities wrapped" );
		}
		frame->num_entities++;
	}
}


/*
====================
SV_RateMsec

Return the number of msec a given size message is supposed
to take to clear, based on the current rate
====================
*/
#define HEADER_RATE_BYTES   48      // include our header, IP header, and some overhead
static int SV_RateMsec( client_t *client, int messageSize ) {
	int rate;
	int rateMsec;

	// individual messages will never be larger than fragment size
	if ( messageSize > 1500 ) {
		messageSize = 1500;
	}
	rate = client->rate;
	if ( sv_maxRate->integer ) {
		if ( sv_maxRate->integer < 1000 ) {
			Cvar_Set( "sv_MaxRate", "1000" );
		}
		if ( sv_maxRate->integer < rate ) {
			rate = sv_maxRate->integer;
		}
	}
	rateMsec = ( messageSize + HEADER_RATE_BYTES ) * 1000 / rate;

	return rateMsec;
}

/*
=======================
SV_SendMessageToClient

Called by SV_SendClientSnapshot and SV_SendClientGameState
=======================
*/
/* A refused message does not consume a netchan sequence.  Do not hammer
 * the same impossible payload on every frame; no partial reliable prefix is
 * substituted.  A persistently oversized mandatory payload remains a
 * liveness refusal, rather than an empty packet presented as progress. */
void SV_DeferClientMessage( client_t *client ) {
	int delay = client->snapshotMsec;
	if ( delay < 20 ) delay = 20;
	if ( svs.time > INT_MAX - delay ) {
		client->nextSnapshotTime = INT_MAX;
	} else {
		client->nextSnapshotTime = svs.time + delay;
	}
}

qboolean SV_SendMessageToClient( msg_t *msg, client_t *client ) {
	int rateMsec;

	if ( !SV_MessageFitsWithEOF( msg ) ) {
		Com_Printf( "WARNING: complete message refused for %s\n", client->name );
		SV_DeferClientMessage( client );
		return qfalse;
	}

	// record information about the admitted complete message
	client->frames[client->netchan.outgoingSequence & PACKET_MASK].messageSize = msg->cursize;
	client->frames[client->netchan.outgoingSequence & PACKET_MASK].messageSent = svs.time;
	client->frames[client->netchan.outgoingSequence & PACKET_MASK].messageAcked = -1;

	// send the datagram
	/* No callbacks or message mutations occur between the preflight and
	 * this genuine outer-EOF writer.  UDP receipt is not implied. */
	if ( !SV_Netchan_Transmit( client, msg ) ) {
		Com_Error( ERR_FATAL, "SV_SendMessageToClient: inconsistent EOF admission" );
		return qfalse;
	}
	client->reliableSent = client->reliableSequence;

	// set nextSnapshotTime based on rate and requested number of updates

	// local clients get snapshots every frame
	if ( client->netchan.remoteAddress.type == NA_LOOPBACK || Sys_IsLANAddress( client->netchan.remoteAddress ) ) {
		client->nextSnapshotTime = svs.time - 1;
		return qtrue;
	}

	// normal rate / snapshotMsec calculation
	rateMsec = SV_RateMsec( client, msg->cursize );

	if ( rateMsec < client->snapshotMsec ) {
		// never send more packets than this, no matter what the rate is at
		rateMsec = client->snapshotMsec;
		client->rateDelayed = qfalse;
	} else {
		client->rateDelayed = qtrue;
	}

	client->nextSnapshotTime = svs.time + rateMsec;

	// don't pile up empty snapshots while connecting
	if ( client->state != CS_ACTIVE ) {
		// a gigantic connection message may have already put the nextSnapshotTime
		// more than a second away, so don't shorten it
		// do shorten if client is downloading
		if ( !*client->downloadName && client->nextSnapshotTime < svs.time + 1000 ) {
			client->nextSnapshotTime = svs.time + 1000;
		}
	}
	return qtrue;
}


/*
=======================
SV_SendClientSnapshot

Also called by SV_FinalMessage

=======================
*/
#include "sv_cod1_render_snapshot.inc"
#include "sv_cod1_script_trace.inc"

/* Match the logical state accepted by netchan, including an unchanged
 * resting item. The renderer range has a different one-second throttle. */
static void SV_ActorDropSnapshot(const clientSnapshot_t *frame,int seq) {
    int i;
    for(i=0;i<frame->num_entities;++i){
        const entityState_t *s=svs.snapshotEntities+(frame->first_entity+i)%svs.numSnapshotEntities;
        if(s->eType!=ET_ITEM || s->number<MAX_CLIENTS || s->number>=ENTITYNUM_MAX_NORMAL)continue;
        Com_Printf("[ABDrop] stage=server tick=%d seq=%d ent=%d item=%d model=%d marked=%d "
                   "visible=%d start=%d move=%d still=%d xyz=%.3f,%.3f,%.3f\n",
                   svs.time,seq,s->number,s->modelindex,s->modelindex2,s->otherEntityNum2,
                   !(s->eFlags&EF_NODRAW),s->pos.trTime,s->pos.trType,
                   s->pos.trType==TR_STATIONARY&&s->apos.trType==TR_STATIONARY,
                   s->pos.trBase[0],s->pos.trBase[1],s->pos.trBase[2]);
    }
}
static qboolean SV_TrySendClientSnapshot( client_t *client ) {
	static cvar_t *rangeTrace;
	int rangeSequence;
	byte msg_buf[SV_MESSAGE_BUFFER_SIZE];
	msg_t msg;
	svDownloadSend_t downloadSend;

	//RF, AI don't need snapshots built
	if ( client->gentity && client->gentity->r.svFlags & SVF_CASTAI ) {
		return qfalse;
	}

	// build the snapshot
	SV_BuildClientSnapshot( client );

	// bots need to have their snapshots build, but
	// the query them directly without needing to be sent
	if ( client->gentity && client->gentity->r.svFlags & SVF_BOT ) {
		return qfalse;
	}

	MSG_Init( &msg, msg_buf, MAX_MSGLEN );
	msg.allowoverflow = qtrue;

	// NOTE, MRE: all server->client messages now acknowledge
	// let the client know which reliable clientCommands we have received
	MSG_WriteLong( &msg, client->lastClientCommand );

	// (re)send any reliable server commands
	SV_UpdateServerCommandsToClient( client, &msg );

	// send over all the relevant entityState_t
	// and the playerState_t
	SV_WriteSnapshotToClient( client, &msg );

	/* All reliable commands and the actual snapshot are mandatory.  Refuse
	 * the whole packet if even its outer EOF cannot fit; never transmit a
	 * cleared packet, an omitted command tail, or a synthetic snapshot. */
	if ( !SV_MessageFitsWithEOF( &msg ) ) {
		SV_SendMessageToClient( &msg, client );
		return qfalse;
	}

	SV_WriteDownloadToClient( client, &msg, &downloadSend );
	if (!rangeTrace) rangeTrace=Cvar_Get("rt_trace","0",CVAR_TEMP);
	rangeSequence=client->netchan.outgoingSequence;
	if ( SV_SendMessageToClient( &msg, client ) ) {
		if (rangeTrace && rangeTrace->integer && sv_mapname) {
            if (rangeTrace->integer==3 && sv_gametype->integer==GT_SINGLE_PLAYER &&
                client->netchan.remoteAddress.type==NA_LOOPBACK && CM_HasV59()) {
                SV_ScriptSnapshotTrace(&client->frames[rangeSequence&PACKET_MASK],rangeSequence,msg.cursize);
            } else if (!Q_stricmp(sv_mapname->string,"render_test") ||
                !Q_stricmp(sv_mapname->string,Cvar_VariableString("sv_rtMap"))) {
                SV_RenderTestSnapshot(&client->frames[rangeSequence&PACKET_MASK],rangeSequence);
            } else if (!Q_stricmp(sv_mapname->string,"actor_benchmark")) {
                int mode=Cvar_VariableIntegerValue("ab_dropTrace");
                if(mode==1 || mode==2)
                    SV_ActorDropSnapshot(&client->frames[rangeSequence&PACKET_MASK],rangeSequence);
            }
        }
		/* File reads and window initialization may persist independently.
		 * Serialized block/error transmission commits only after admission. */
		client->downloadXmitBlock = downloadSend.xmitBlock;
		client->downloadSendTime = downloadSend.sendTime;
		if ( downloadSend.clearName ) *client->downloadName = 0;
		return qtrue;
	}
	return qfalse;
}


void SV_SendClientSnapshot( client_t *client ) {
    if (SV_FrameSlicePending()) {
        /* Only the terminal shutdown/pure-rejection paths use this immediate
         * send. A new snapshot would stamp a future pose with the last
         * published server time. The closing packet only needs its commands. */
        byte bytes[SV_MESSAGE_BUFFER_SIZE];
        msg_t msg;
        SV_FinishFrameSlice();
        MSG_Init(&msg, bytes, MAX_MSGLEN);
        msg.allowoverflow = qtrue;
        MSG_WriteLong(&msg, client->lastClientCommand);
        SV_UpdateServerCommandsToClient(client, &msg);
        SV_SendMessageToClient(&msg, client);
        return;
    }
    (void)SV_TrySendClientSnapshot( client );
}

/*
=======================
SV_SendClientMessages
=======================
*/
extern int NET_LocalServerPacketSlots(void);

/* A local snapshot and its reliable commands are one message. Drain
 * the remaining fragments up to the actual free space in the loopback
 * ring. The final zero-length fragment for an exact multiple still
 * belongs to Netchan_TransmitNextFragment. Publish the pose only once. */
static void SV_SendLocalFragments(client_t *client) {
	int slots = NET_LocalServerPacketSlots();
	while (client->netchan.unsentFragments && slots-- > 0) {
		SV_Netchan_TransmitNextFragment(&client->netchan);
	}
}

qboolean SV_SendClientMessagesForPublish(qboolean capture) {
	qboolean localSnapshot = qfalse;
	int i;
	client_t    *c;

	// send a message to each connected client
	for ( i = 0, c = svs.clients ; i < sv_maxclients->integer ; i++, c++ ) {
		if ( !c->state ) {
			continue;       // not connected
		}

		if ( svs.time < c->nextSnapshotTime ) {
			continue;       // not time yet
		}

		/* Preserve pacing for remote clients and gamestate delivery.
		 * Leave the current message intact when local input is full. */
		if ( i == 0 && c->state == CS_ACTIVE && c->netchan.remoteAddress.type == NA_LOOPBACK ) {
			if ( !NET_LocalServerPacketSlots() ) continue;
			if ( c->netchan.unsentFragments ) {
				SV_SendLocalFragments(c);
				c->nextSnapshotTime = svs.time - 1;
				continue;
			}
		}

		// send additional message fragments if the last message
		// was too large to send at once
		if ( c->netchan.unsentFragments ) {
			c->nextSnapshotTime = svs.time +
								  SV_RateMsec( c, c->netchan.unsentLength - c->netchan.unsentFragmentStart );
			SV_Netchan_TransmitNextFragment( &c->netchan );
			continue;
		}

		// generate and send a new message
		{
			/* A fragmented transmit can retain outgoingSequence until its last fragment. */
			int message = c->netchan.outgoingSequence;
			if ( SV_TrySendClientSnapshot( c ) && i == 0 && c->state == CS_ACTIVE &&
			     c->netchan.remoteAddress.type == NA_LOOPBACK ) {
				if ( c->netchan.unsentFragments ) SV_SendLocalFragments(c);
				localSnapshot = qtrue;
				SV_LocalClockSigned(message, c->frames[message & PACKET_MASK].ps.commandTime);
				if (capture) SV_C1SP_Begin(message, svs.time, &c->frames[message & PACKET_MASK]);
			}
		}
	}
	return localSnapshot;
}

qboolean SV_SendClientMessagesWithResult(void) {
    return SV_SendClientMessagesForPublish(qfalse);
}

void SV_SendClientMessages( void ) {
    (void)SV_SendClientMessagesWithResult();
}
