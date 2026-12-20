#ifndef BG_COD1_SURFACE14_H
#define BG_COD1_SURFACE14_H
#include <stdint.h>
/* Original ENGINE material name lookup, 4317F0. */
static const char*const c1Surface14Names[23]={"default","bark","brick","carpet","cloth","concrete","dirt","flesh","foliage","glass","grass","gravel","ice","metal","mud","paper","plaster","rock","sand","snow","water","wood","asphalt"};
static unsigned C1Surface14_Index(uint32_t flags){return (flags>>20)&31;}
static const char*C1Surface14_Name(int32_t n){return c1Surface14Names[(unsigned)n<23?(unsigned)n:0];}
#endif
