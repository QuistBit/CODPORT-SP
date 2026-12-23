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
/* The physical missile pass borrows no VM state. Return -1 outside its map. */
int gsc_runtime_blast_player_filter(const GscRuntime *,const GscProgram *,uint64_t);
int gsc_session_blast_player_filter(const struct GscSession *,uint64_t,uint64_t);
/* Internal events while an existing radius call owns the Session. */
int gsc_session_select_blast_world_events(struct GscSession *);
int gsc_session_blast_world_selected(const struct GscSession *);
int gsc_runtime_select_blast_world_events(GscRuntime *);
/* Nonzero only on the owning GAME radius call, outside notification delivery. */
uint64_t gsc_runtime_blast_world_identity(const GscRuntime *,uint64_t,int);
uint64_t gsc_session_blast_world_identity(const struct GscSession *,uint64_t,uint64_t,int);
/* A saturated trigger queue delivers in the active radius statement. */
int gsc_session_blast_world_trigger(struct GscSession *,uint64_t,GscWorldEvent,GscWorldCurrent,const void *);
int gsc_runtime_blast_world_trigger(GscRuntime *,GscWorldEvent,GscWorldCurrent,const void *);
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
