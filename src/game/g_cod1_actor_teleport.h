#ifndef G_COD1_ACTOR_TELEPORT_H
#define G_COD1_ACTOR_TELEPORT_H
#include "bg_cod1_actor_teleport.h"
#include "cod1_gsc/gsc_fixture.h"
c1TeleportResult G_Cod1ActorTeleport(const GscEntityRef *,const float *,const float *,
    int now,int initializing,int (*current)(void *),void *context);
#endif
