#include "gsc_fixture.c"
uint64_t ProbeCatalog(const GscRuntime *r) {
    return r->animation_namespace.identity;
}
