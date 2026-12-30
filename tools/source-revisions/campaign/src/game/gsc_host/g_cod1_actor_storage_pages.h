#ifndef G_COD1_ACTOR_STORAGE_PAGES_H
#define G_COD1_ACTOR_STORAGE_PAGES_H
#include <stddef.h>
#include <stdint.h>

/* GAME owns both the map and native trees in this translation unit.
 * A clear bit rules out only their heap blocks and ActorCloneBlock45.
 * Keep set bits across moves, frees, reentry and map resets. A stale
 * bit only selects the exact address checks on the live owners. */
#if UINTPTR_MAX == UINT32_MAX
#if defined(COD1_XANIM_INSTANCE_H) || defined(COD1_ACTOR_CLONE_STORAGE45_H)
#error Actor storage tracking must precede the tree and clone allocators
#endif
static uint32_t cod1ActorStoragePages[2048];
static void ActorStorageIssued(const void *p,size_t n){
 uintptr_t a=(uintptr_t)p;
 unsigned i,last;
 /* These are successful, nonempty allocations. */
 if(!p||!n)return;
 last=(unsigned)((a+(n-1))>>16);
 for(i=(unsigned)(a>>16);i<=last;++i)
  cod1ActorStoragePages[i>>5]|=UINT32_C(1)<<(i&31);
}
#define C1_ACTOR_STORAGE_ISSUED(p,n) ActorStorageIssued((p),(n))
static int ActorStorageMayOverlap(const void *p,size_t n){
 uintptr_t a=(uintptr_t)p;
 unsigned page=(unsigned)(a>>16);
 /* Leave invalid, empty, wrapping and multi-page inputs to the
  * original path. No assumption about stack or heap placement. */
 if(!p||!n||n>UINT32_C(65536)-(a&UINT32_C(65535)))return 1;
 return (cod1ActorStoragePages[page>>5]&(UINT32_C(1)<<(page&31)))!=0;
}
#endif
#endif
