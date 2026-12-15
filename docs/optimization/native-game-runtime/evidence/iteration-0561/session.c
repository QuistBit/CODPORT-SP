/* Test-only adapter. Invoke the real resource bootstrap before the real
 * composed entry. Leave each Session transaction, parser and VM intact. */
#include "gsc_fixture.h"
int trial(GscRuntime*,const GscMapExecutionCertificate*,int(*)(void*),void*);
void observe_free(GscRuntime*);
#define gsc_runtime_free observe_free
#define gsc_start_with_map trial
#include "gsc_session.c"
