/* GAME-private opt-in for existing R191 isAI transport. Selection copies the
 * host descriptor; provider user context and callbacks must outlive the Session,
 * including public unload/reload. Callbacks must not retain borrowed input,
 * output or error-buffer pointers.
 * Existing entities/state/names/scalar-switch/results prerequisites are required
 * and are not enabled here. Syntax selection does not establish GAME readiness;
 * existing provider read/current map/allocation/serial checks still apply. */
#ifndef GSC_ACTOR_PRESENCE_H
#define GSC_ACTOR_PRESENCE_H
#include "gsc_session.h"
int gsc_session_select_actor_presence(GscSession *,const GscActorPresenceHost *,char *,size_t);
#endif
