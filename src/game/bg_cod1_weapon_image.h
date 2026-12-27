/* Private snapshot of a complete definition. A run of whole zero blocks
 * at the end of the fixed text buffer needs no second copy. No writable
 * alias of CW_Get is trusted: each check still reads every live byte,
 * including padding, pointer values and text beyond the last string. */
#ifndef BG_COD1_WEAPON_IMAGE_H
#define BG_COD1_WEAPON_IMAGE_H
#include "bg_cod1_weapondef.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <stddef.h>
#include <stdint.h>
#include <string.h>

enum { C1CWI_TEXT=offsetof(cwDef_t,text), C1CWI_END=C1CWI_TEXT+CW_TEXT_SIZE,
       C1CWI_TAIL=sizeof(cwDef_t)-C1CWI_END, C1CWI_BLOCK=128 };
typedef struct {
    unsigned short prefix,complement;
    unsigned char packed[sizeof(cwDef_t)];
} c1CWImage_t;
typedef char C1CWI_Bound[(C1CWI_END<65536&&CW_TEXT_SIZE%C1CWI_BLOCK==0)?1:-1];

/* Capture is sound for arbitrary data: keep the complete image when
 * even the last text block is populated. The source remains borrowed. */
static void C1CWI_Capture(c1CWImage_t*out,const cwDef_t*definition){
    const unsigned char*p=(const unsigned char*)definition;
    size_t i=C1CWI_END;
    while(i>C1CWI_TEXT&&!p[i-1])--i;
    i=C1CWI_TEXT+((i-C1CWI_TEXT+C1CWI_BLOCK-1)&~(size_t)(C1CWI_BLOCK-1));
    memcpy(out->packed,p,i);
    memcpy(out->packed+i,p+C1CWI_END,C1CWI_TAIL);
    out->prefix=(unsigned short)i;out->complement=(unsigned short)~i;
}

#if defined(_MSC_VER) && _MSC_VER>=1800 && (defined(_M_IX86)||defined(_M_X64))
__declspec(noinline) static int C1CWI_ZeroAVX2(const unsigned char*p,unsigned n){
    __m256i a=_mm256_setzero_si256(),b=a,c=a,d=a;
    while(n){
        a=_mm256_or_si256(a,_mm256_loadu_si256((const __m256i*)(p+0)));
        b=_mm256_or_si256(b,_mm256_loadu_si256((const __m256i*)(p+32)));
        c=_mm256_or_si256(c,_mm256_loadu_si256((const __m256i*)(p+64)));
        d=_mm256_or_si256(d,_mm256_loadu_si256((const __m256i*)(p+96)));
        p+=128;n-=128;
    }
    a=_mm256_or_si256(_mm256_or_si256(a,b),_mm256_or_si256(c,d));
    {int ok=_mm256_testz_si256(a,a);_mm256_zeroupper();return ok;}
}
#endif
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
#include <emmintrin.h>
#endif
static int C1CWI_Zero(const unsigned char*p,unsigned n){
#if defined(_MSC_VER) && _MSC_VER>=1800 && (defined(_M_IX86)||defined(_M_X64))
    if(n>=1024&&R325_HasAvx2())return C1CWI_ZeroAVX2(p,n);
#endif
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
    __m128i a=_mm_setzero_si128(),b=a,c=a,d=a;
    while(n){
        a=_mm_or_si128(a,_mm_loadu_si128((const __m128i*)(p+0)));
        b=_mm_or_si128(b,_mm_loadu_si128((const __m128i*)(p+16)));
        c=_mm_or_si128(c,_mm_loadu_si128((const __m128i*)(p+32)));
        d=_mm_or_si128(d,_mm_loadu_si128((const __m128i*)(p+48)));
        p+=64;n-=64;
    }
    a=_mm_or_si128(_mm_or_si128(a,b),_mm_or_si128(c,d));
    return _mm_movemask_epi8(_mm_cmpeq_epi8(a,_mm_setzero_si128()))==65535;
#else
    static const unsigned char zero[CW_TEXT_SIZE]={0};
    return !memcmp(p,zero,n);
#endif
}
static int C1CWI_Equal(const c1CWImage_t*image,const cwDef_t*definition){
    const unsigned char*p=(const unsigned char*)definition;
    unsigned i=image->prefix;
    if((i^image->complement)!=65535u||i<C1CWI_TEXT||i>C1CWI_END||
        (i-C1CWI_TEXT)%C1CWI_BLOCK)return 0;
    return R242ExactATRBytesEqual(p,image->packed,i)&&C1CWI_Zero(p+i,C1CWI_END-i)&&
        R242ExactATRBytesEqual(p+C1CWI_END,image->packed+i,C1CWI_TAIL);
}
#endif
