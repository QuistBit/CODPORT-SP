/* Internal adapters only. No raw object IDs, generation-free EntityRefs
 * or runtime handles in the public payload API. */
#ifndef GSC_WORLD_EVENT_H
#define GSC_WORLD_EVENT_H
#include "gsc_fixture.h"
struct GscSession;
typedef struct {
    GscEntityRef owner;
    uint64_t epoch;
    int damage;
    int32_t take;
} GscWorldEvent;
typedef int (*GscWorldCurrent)(const void *,GscWorldEvent);
/* Internal events while an existing radius call owns the Session. */
int gsc_session_select_blast_world_events(struct GscSession *);
int gsc_session_blast_world_selected(const struct GscSession *);
int gsc_runtime_select_blast_world_events(GscRuntime *);
int gsc_session_blast_world_event(struct GscSession *,uint64_t,GscWorldEvent,GscWorldCurrent,const void *);
int gsc_runtime_blast_world_event(GscRuntime *,GscWorldEvent,GscWorldCurrent,const void *);
/* Return the number of awakened tasks, or -1 on refusal. */
/* A trigger activation has one WORLD argument. Keep this entry separate
 * from the damage/death discriminator and from public entity payloads. */
int gsc_session_world_trigger(struct GscSession *,uint64_t,GscWorldEvent,GscWorldCurrent,const void *);
int gsc_runtime_world_trigger(GscRuntime *,GscWorldEvent,GscWorldCurrent,const void *);
int gsc_session_world_event(struct GscSession *,uint64_t,GscWorldEvent,GscWorldCurrent,const void *);
int gsc_runtime_world_event(GscRuntime *,GscWorldEvent,GscWorldCurrent,const void *);
#endif
