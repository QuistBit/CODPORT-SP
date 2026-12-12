/* Read-only test observer on the production translation unit. */
#include "gsc_fixture.c"
uint64_t taskSequence(const GscRuntime *r){return r->next_serial;}
uint64_t catalogId(const GscRuntime*r){return r->animation_namespace.identity;}
