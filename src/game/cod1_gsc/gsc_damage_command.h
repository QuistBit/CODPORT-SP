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
} GscDamageRequest;
enum { DD_CHECK, DD_DAMAGE, DD_DEATH, DD_PREVENTED, DD_IGNORED };
typedef int (*GscDamageFence)(void *);
typedef int (*GscDamageGate)(uintptr_t,const GscDamageRequest *,int,int32_t,GscDamageFence,void *);
typedef struct {
    void *user;
    int (*invoke)(void *,const GscDamageRequest *,GscDamageGate,uintptr_t);
} GscDamageHost;
int gsc_session_select_damage(struct GscSession *,const GscDamageHost *);
int gsc_program_select_damage(GscProgram *);
int gsc_runtime_select_damage(GscRuntime *,const GscDamageHost *);
#endif
