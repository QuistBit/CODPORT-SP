#ifndef GSC_LOCOMOTION_OWNED_H
#define GSC_LOCOMOTION_OWNED_H
#include "gsc_fixture.h"

typedef struct {
 GscEntityExecutionCertificate actor;
 GscMapExecutionCertificate map;
 int source;
 uint64_t retainedSelection; /* Nonzero asks about the retained handle before Think. */
 uint32_t turretMain; /* Linked function + 1, provided only by the owning map Session. */
 GscNodeScriptRef traverse; /* Exact graph publication on both visit and status calls. */
#ifdef GSC_ACTOR_CUSTOM_CALLABLE
 GscActorCallable custom; /* animcustom identity, never an ordinary source index */
#endif
} GscLocomotionRequest;
typedef struct { int ok; GscEntityScriptRun run; } GscLocomotionRun;
/* Single-use handoff between the real Session and its own VM. None of these
 * calls accept a writable range, a map observer, or a caller-supplied grant. */
GscLocomotionRequest gsc_session_take_locomotion(const GscRuntime *);
int gsc_session_locomotion_map_matches(const GscRuntime *,GscMapExecutionCertificate);
GscLocomotionRun gsc_runtime_owned_locomotion_main(GscRuntime *);
#endif
