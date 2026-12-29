#ifndef G_COD1_PLAYER_LIFETIME_H
#define G_COD1_PLAYER_LIFETIME_H
/* GAME-private completed ClientBegin provenance. This contains no native
 * C4/134, collision, path, VM-phase or pose authority. Issuance is static
 * in g_client.c; an observer callback cannot manufacture a completion.
 * Receipts never cross GAME module/save/wire boundaries. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "cod1_gsc/gsc_fixture.h"
typedef struct {
 GscEntityRef entity;
 uint64_t completion,activity;
 int32_t spawn_count,completed_time;
} cod1PlayerLifetime_t;
/* Internal owner contract for the pending Connect, never a VM permission. */
int G_Cod1PlayerLifetimeConnecting(const GscEntityRef*);
uint64_t G_Cod1PlayerSentientConnect(const GscEntityRef*);
int G_Cod1PlayerSentientCurrent(const GscEntityRef*,uint64_t);
int G_Cod1StartupPlayerEvent(const GscEntityRef*);
int G_Cod1StartupPlayerPath(const GscEntityRef*,cod1PlayerLifetime_t*);
int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*,uint64_t);
int G_Cod1PlayerLifetimeRead(const GscEntityRef*,cod1PlayerLifetime_t*);
/* GAME-owned value. A zero completion always denotes failure. */
cod1PlayerLifetime_t G_Cod1PlayerLifetimeValue(const GscEntityRef*);
uint64_t G_Cod1BindingPauseCompletion(uint64_t epoch);
gentity_t *G_Cod1CompletedLocalPlayer( void );
/* Historical completed-spawn identity survives ordinary input/pregame flags.
 * g_reloading/saveGamePending do not say whether ClientBegin returned.
 * Full restore retires before copies; persistent transfer advances activity.
 * This fact never certifies load/world/native readiness. */
typedef struct {int index,start,duration;} cod1PlayerShock_t;
int G_Cod1PlayerShockCommit(const cod1PlayerLifetime_t*,int,int,int,cod1PlayerShock_t*);
int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t*);
/* Only the explicitly hooked lifecycle/input/frame activity is tracked.
 * This is NOT universal field immutability or a native path certificate.
 * Read never refreshes this immutable completion-time activity stamp. */
int G_Cod1PlayerLifetimeUnadvanced(const cod1PlayerLifetime_t*);
void G_Cod1PlayerLifetimeActivity(gentity_t*);
int G_Cod1PlayerLinkReady(const GscEntityRef *);
int G_Cod1PlayerSetOrigin(const GscEntityRef *,const float *,int method);
int G_Cod1PlayerLinkScale(const GscEntityRef *,const float *);
int G_Cod1PlayerLinkEndFrame(gentity_t *);
typedef struct {
    GscEntityRef parent;
    uint64_t binding,revision;
} cod1CommandEdge_t;
int G_Cod1PlayerLinkOccupied(int);
int G_Cod1PlayerLinkEdge(const GscEntityRef *,cod1CommandEdge_t *);
int G_Cod1LinkCommand(pmove_t *);
int G_Cod1PlayerPauseMovement(gentity_t *);
int G_Cod1PlayerLinkInput(gentity_t *);
void G_Cod1PlayerLifetimeRetire(gentity_t*);
void G_Cod1PlayerLifetimeMapReset(void);
void G_Cod1PlayerLifetimeBeforeBirth(gentity_t*,const GscEntityRef*);
void G_Cod1PlayerLifetimeAfterBirth(gentity_t*);
int G_Cod1PlayerLifetimePrivate(const void*,size_t);
#else
#define G_Cod1PlayerLifetimeActivity(e) ((void)0)
#define G_Cod1PlayerLifetimeRetire(e) ((void)0)
#define G_Cod1PlayerLifetimeMapReset() ((void)0)
#define G_Cod1PlayerLifetimeBeforeBirth(e,r) ((void)0)
#define G_Cod1PlayerLifetimeAfterBirth(e) ((void)0)
#endif
#endif
