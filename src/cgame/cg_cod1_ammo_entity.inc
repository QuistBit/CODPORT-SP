/* R145: an explicit static ammo packet consumer. Native item indices never
 * enter RTCW's ET_ITEM/bg_itemlist path. This selected packet lane renders
 * the declared XModel at its copied pose; pickup/physics are still separate. */
#include "../game/bg_cod1_ammo_entity.h"

#include "../game/bg_cod1_script_entity.h"

#if COD1_AMMO_NET_MARKER == COD1_VEHICLE_NET_MARKER || COD1_AMMO_NET_MARKER >= 1024
#error The 10-bit ammo discriminator must be separate from vehicles
#endif

/* 679 was also used for static ammunition. Only a stamped hull may pass
 * this dispatch point. GscVehiclePrepare supplies the epoch, allocation
 * and unit scale. GscVehicleTransfer retains them on a stationary wreck.
 * Do not gate on solid, fire events, compass slot, player or link fields. */
static qboolean CG_Cod1VehiclePacket( const entityState_t *s ) {
    const char *path;
    int i;
    if ( s->eType != ET_GENERAL || s->density != COD1_VEHICLE_NET_MARKER ||
         s->number < MAX_CLIENTS || s->number >= ENTITYNUM_MAX_NORMAL ||
         s->modelindex <= 0 || s->modelindex >= MAX_MODELS || s->modelindex2 ||
         !s->effect2Time || !(s->effect1Time | s->effect3Time) ||
         s->cod1TurretVersion || s->cod1TurretActorVersion ||
         s->pos.trType != s->apos.trType ||
         (s->pos.trType != TR_INTERPOLATE && s->pos.trType != TR_STATIONARY) ||
         s->origin2[1] != 0 || s->cod1TurretAngles[2] != 0 ) return qfalse;
    for ( i = 0; i < 3; ++i ) {
        if ( s->angles2[i] != 1 || !isfinite(s->pos.trBase[i]) || !isfinite(s->apos.trBase[i]) ||
             !(s->origin2[i] >= -3600 && s->origin2[i] <= 3600) ||
             !(s->cod1TurretAngles[i] >= -3600 && s->cod1TurretAngles[i] <= 3600) ) return qfalse;
    }
    path = CG_ConfigString( CS_MODELS + s->modelindex );
    return path && !Q_strncmp( path, "xmodel/", 7 ) && path[7] ? qtrue : qfalse;
}

/* A malformed 679 or 680 never falls through to generic model rendering. */
static qboolean CG_Cod1AmmoEntity( centity_t *cent ) {
	cod1AmmoEntityView_t view;
	cod1ItemDescriptor_t descriptor;
	refEntity_t ent;
	const char *modelName;
	qhandle_t handle;
	const entityState_t *s = &cent->currentState;
	if ( s->eType != ET_GENERAL ||
	     (s->density != COD1_AMMO_NET_MARKER && s->density != COD1_AMMO_LEGACY_NET_MARKER) ) {
		return qfalse;
	}
	if ( cgs.gametype != GT_SINGLE_PLAYER || !cgs.cod1MapEntities ) return qtrue;
	if ( CG_Cod1VehiclePacket( s ) ) return qfalse;
	if ( !CAN_ReadPacket( s, &view ) ||
	     !CI_Descriptor( view.itemIndex, &descriptor ) ) {
		return qtrue;
	}
	modelName = CG_ConfigString( CS_MODELS + view.networkModelSlot );
	handle = cgs.gameModels[view.networkModelSlot];
	if ( !modelName || Q_stricmp( modelName, descriptor.models[0] ) || handle <= 0 ) {
		return qtrue;
	}
	memset( &ent, 0, sizeof( ent ) );
	ent.reType = RT_MODEL;
	ent.hModel = handle;
	VectorCopy( view.origin, ent.origin );
	VectorCopy( view.origin, ent.oldorigin );
	AnglesToAxis( view.angles, ent.axis );
	trap_R_AddRefEntityToScene( &ent );
	cent->refEnt = ent;
	return qtrue;
}
