#ifndef GSC_FLOAT32_RANDOMFLOAT_H
#define GSC_FLOAT32_RANDOMFLOAT_H
/* GAME-only explicit numeric GetFloat/payload profile. Signed int32 promotion
 * follows original FILD/FSTP at declared RC; no host/Value ABI or ambient FP
 * policy, string conversion or arbitrary nonfinite domain is inferred. */
#include "gsc_fixture.h"
#include "gsc_session.h"
static inline int gsc_float32_randomfloat_profile_valid(const GscModuleFloatArithmeticProfile *p) {
 return p&&(p->precision_bits==24||p->precision_bits==53||p->precision_bits==64)&&p->rounding<=GSC_FLOAT_ROUND_ZERO;
}
int gsc_program_select_float32_randomfloat(GscProgram *,const GscModuleFloatArithmeticProfile *);
int gsc_runtime_select_float32_randomfloat(GscRuntime *,const GscModuleFloatArithmeticProfile *);
int gsc_session_select_float32_randomfloat(GscSession *,const GscModuleFloatArithmeticProfile *,char *,size_t);
/* Separate numeric range grant: copied PC53/nearest only, ordered post-GetFloat
 * finite bounds within +/-2^24, exactly two arguments. Legacy range/scalar
 * profiles remain mutually exclusive with this typed payload selection. */
int gsc_program_select_float32_random_range(GscProgram *);
int gsc_runtime_select_float32_random_range(GscRuntime *);
int gsc_session_select_float32_random_range(GscSession *,char *,size_t);
#endif
