/* Fixed VM/Session/GAME bridge for the actual late6FAD0 phase only. */
#ifndef GSC_POSTCOHORT_PRIVATE_H
#define GSC_POSTCOHORT_PRIVATE_H
#include "gsc_placed_cohort_private.h"
struct GscSession;
int gsc_execute_placed_postcohort(GscRuntime*,const void*,uint64_t,uint32_t,char*,size_t);
int gsc_placed_postcohort_current(GscRuntime*,uint64_t);
int gsc_placed_postcohort_call_scope(GscRuntime*,uint64_t,int);
int gsc_session_postcohort_admit(const void*,GscRuntime*,uint64_t,uint32_t,GscMapExecutionCertificate*);
int gsc_session_postcohort_scope(const void*,GscRuntime*,uint64_t,uint32_t);
int gsc_session_postcohort_native_begin(const void*,GscRuntime*,uint64_t,uint32_t,int(*)(void*),void*,char*,size_t);
int gsc_session_postcohort_native_check(const void*,GscRuntime*,uint64_t,uint32_t);
int gsc_session_postcohort_native_finish(const void*,GscRuntime*,uint64_t,uint32_t,int);
int gsc_session_postcohort_native_scope(struct GscSession*,uint64_t,uint64_t,const void*,int);
int gsc_session_postcohort_graph_current(struct GscSession*,uint64_t,uint64_t);
int gsc_session_postcohort_graph_map_matches(struct GscSession*,uint64_t,uint64_t,const GscMapExecutionCertificate*);
int gsc_session_postcohort_graph_script_current(struct GscSession*,uint64_t,uint64_t,GscNodeScriptRef);
/* Fixed, callback-free readers of already checked native rows. */
int gsc_placed_postcohort_reader(int (*)(void*));
int G_Cod1PostCohortReaders(GscMapExecutionCertificate,GscMapExecutionCertificate,
    int (*)(void*,uint64_t,uint64_t),int (*)(void*,uint64_t,uint64_t));
/* 1 current, 0 stale, -1 use the ordinary checked calls with their
 * original callback boundaries. No lease escapes to the caller. */
int gsc_session_postcohort_graph_refs(struct GscSession*,uint64_t,uint64_t,
    const GscMapExecutionCertificate*,const GscNodeScriptRef*,unsigned);
/* These are real fixed GAME implementations, never selected success hooks. */
int G_Cod1ActorPostCohortNative(struct GscSession*,uint64_t,uint64_t,const void*,char*,size_t);
int G_Cod1ActorPostCohortNativeCheck(struct GscSession*,uint64_t,uint64_t,const void*);
int G_Cod1ActorPostCohortNativeFinish(struct GscSession*,uint64_t,uint64_t,const void*,int);
struct GscSessionActorBootstrapHost;
int G_Cod1ComposedOwnerStep(struct GscSession*,uint64_t,uint64_t,const void*,const struct GscSessionActorBootstrapHost*,uint32_t,int,int);
#endif
