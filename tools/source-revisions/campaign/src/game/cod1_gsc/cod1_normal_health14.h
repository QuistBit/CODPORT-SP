#ifndef COD1_NORMAL_HEALTH14_H
#define COD1_NORMAL_HEALTH14_H
#include <stdint.h>
#include <math.h>
/* Both GAME methods round the product through binary32 before adding
 * the bias and converting with the caller's x87 control word. */
static int Cod1RoundedProduct14(int32_t maximum,float fraction,int32_t*out){
    if(!out||!isfinite(fraction))return 0;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        float product;
        double epsilon=9.31322574615478515625e-10;
        int32_t result;
        __asm {
            fild maximum
            fmul fraction
            fstp product
            fld product
            fadd epsilon
            fistp result
        }
        *out=result;return 1;
    }
#else
    return 0;
#endif
}
static int Cod1NormalHealth14Set(int32_t maximum,float fraction,int32_t*out){
    int32_t health;
    if(!out||maximum<=0||!isfinite(fraction)||fraction<=0.0f)return 0;
    if(!Cod1RoundedProduct14(maximum,fraction>1.0f?1.0f:fraction,&health))return 0;
    *out=health<1?1:health;return 1;
}
static int Cod1NormalHealth14Get(int32_t health,int32_t maximum,float *out) {
    if(!out||!maximum)return 0;
    if(health==0){*out=0.0f;return 1;}
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        float ratio;
        __asm {
            fild health
            fidiv maximum
            fstp ratio
        }
        if(!isfinite(ratio))return 0;
        *out=ratio;return 1;
    }
#else
    return 0;
#endif
}
#endif
