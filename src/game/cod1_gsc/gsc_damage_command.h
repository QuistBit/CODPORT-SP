/* Private synchronous statement path. No public event handles or ABI change. */
#ifndef GSC_DAMAGE_COMMAND_H
#define GSC_DAMAGE_COMMAND_H
#include "gsc_fixture.h"
struct GscSession;
typedef struct {
    GscEntityRef owner;
    uint64_t runtime,session;
    int now_ms;
    float amount,point[3];
    int inline_owner_origin;
} GscDamageRequest;
enum { DD_CHECK, DD_DAMAGE, DD_DEATH, DD_PREVENTED, DD_IGNORED };
typedef int (*GscDamageFence)(void *);
typedef int (*GscDamageGate)(uintptr_t,const GscDamageRequest *,int,int32_t,GscDamageFence,void *);
typedef struct {
    void *user;
    int (*invoke)(void *,const GscDamageRequest *,GscDamageGate,uintptr_t);
} GscDamageHost;
/* The VM supplies either world vectors or a vehicle and its program.
 * Only GAME resolves a vehicle weapon and flash. One synchronous statement
 * can notify multiple targets and brushes. No callback survives it. */
typedef struct {
    uint64_t runtime,session,epoch;
    int now_ms,valid_vectors;
    char weapon[128];
    float start[3],destination[3];
    GscEntityRef vehicle;
    uint64_t program;
} GscShotRequest;
enum { SH_CHECK, SH_DAMAGE, SH_DEATH, SH_TRIGGER, SH_DISCHARGE, SH_NO_SHOT };
typedef int (*GscShotGate)(uintptr_t,const GscShotRequest *,int,GscEntityRef,int32_t,GscDamageFence,void *);
typedef struct {
    void *user;
    int (*invoke)(void *,const GscShotRequest *,GscShotGate,uintptr_t,char *,size_t);
} GscShotHost;
int gsc_program_select_magicbullet(GscProgram *);
int gsc_runtime_select_magicbullet(GscRuntime *,const GscShotHost *);
int gsc_session_select_magicbullet(struct GscSession *,const GscShotHost *);
int gsc_session_select_damage(struct GscSession *,const GscDamageHost *);
int gsc_program_select_damage(GscProgram *);
int gsc_runtime_select_damage(GscRuntime *,const GscDamageHost *);
#endif
