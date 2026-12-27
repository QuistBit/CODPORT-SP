/* Only included in generated profiling builds. No VM ABI changes. */
#ifndef CODPORT_C1PERF_H
#define CODPORT_C1PERF_H

void C1Perf_Frame(int number, int mode, const char *home, int from, int until);
void C1Perf_Abort(void);
int C1Perf_Complete(void);
void C1Perf_Close(void);
void C1Perf_Finish(void);
void C1Perf_Step(int time, int matured);
void C1Perf_StepEnd(void);

void C1Perf_Begin(unsigned site, int actor);
void C1Perf_End(void);
void C1Perf_Work(unsigned site, unsigned __int64 value);
void C1Perf_Query(unsigned site, int slot, const void *key, unsigned bytes);
unsigned C1Perf_Bytes(unsigned kind, unsigned n);
void *C1Perf_Alloc(void *allocation);

/* Each expression is evaluated once. Keep the original primitive, alignment,
 * and return value even when an engine policy replaces a CRT operation. */
#define C1Perf_memcpy(d,s,n) memcpy((d),(s),C1Perf_Bytes(0,(unsigned)(n)))
#define C1Perf_memmove(d,s,n) memmove((d),(s),C1Perf_Bytes(0,(unsigned)(n)))
#define C1Perf_memcmp(a,b,n) memcmp((a),(b),C1Perf_Bytes(2,(unsigned)(n)))
#define C1Perf_Com_Memcpy(d,s,n) Com_Memcpy((d),(s),C1Perf_Bytes(0,(unsigned)(n)))
#define C1Perf_memset(d,c,n) memset((d),(c),C1Perf_Bytes(1,(unsigned)(n)))
#define C1Perf_Com_Memset(d,c,n) Com_Memset((d),(c),C1Perf_Bytes(1,(unsigned)(n)))

#endif
