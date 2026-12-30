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

/* The live stream is contiguous. The private stream contains the same
 * prefix and tail, omitting only complete zero blocks. Accumulate exact
 * byte differences over all three spans before the single reduction.
 * Only the last tail load overlaps preceding (still active) bytes. */
typedef char C1CWI_Chunks[(C1CWI_TEXT==64&&C1CWI_BLOCK==128&&C1CWI_TAIL>=128)?1:-1];
#if defined(_MSC_VER) && _MSC_VER>=1800 && (defined(_M_IX86)||defined(_M_X64))
#define C1CWI_LOAD256(p,i) _mm256_loadu_si256((const __m256i*)((p)+(i)))
#define C1CWI_PAIR256(i) _mm256_xor_si256(C1CWI_LOAD256(p,i),C1CWI_LOAD256(q,i))
__declspec(noinline) static int C1CWI_EqualAVX2(const unsigned char*p,const unsigned char*q,unsigned prefix){
    const unsigned char*stop=p+prefix,*textEnd=p+C1CWI_END,*end=textEnd+C1CWI_TAIL;
    __m256i a=C1CWI_PAIR256(0),b=C1CWI_PAIR256(32),c=_mm256_setzero_si256(),d=c;
    p+=64;q+=64;
    while(p<stop){
        a=_mm256_or_si256(a,C1CWI_PAIR256(0));
        b=_mm256_or_si256(b,C1CWI_PAIR256(32));
        c=_mm256_or_si256(c,C1CWI_PAIR256(64));
        d=_mm256_or_si256(d,C1CWI_PAIR256(96));
        p+=128;q+=128;
    }
    while(p<textEnd){
        a=_mm256_or_si256(a,C1CWI_LOAD256(p,0));
        b=_mm256_or_si256(b,C1CWI_LOAD256(p,32));
        c=_mm256_or_si256(c,C1CWI_LOAD256(p,64));
        d=_mm256_or_si256(d,C1CWI_LOAD256(p,96));
        p+=128;
    }
    while(end-p>=128){
        a=_mm256_or_si256(a,C1CWI_PAIR256(0));
        b=_mm256_or_si256(b,C1CWI_PAIR256(32));
        c=_mm256_or_si256(c,C1CWI_PAIR256(64));
        d=_mm256_or_si256(d,C1CWI_PAIR256(96));
        p+=128;q+=128;
    }
    if(C1CWI_TAIL%128){
        q-=128-C1CWI_TAIL%128;p=end-128;
        a=_mm256_or_si256(a,C1CWI_PAIR256(0));
        b=_mm256_or_si256(b,C1CWI_PAIR256(32));
        c=_mm256_or_si256(c,C1CWI_PAIR256(64));
        d=_mm256_or_si256(d,C1CWI_PAIR256(96));
    }
    a=_mm256_or_si256(_mm256_or_si256(a,b),_mm256_or_si256(c,d));
    {int equal=_mm256_testz_si256(a,a);_mm256_zeroupper();return equal;}
}
#undef C1CWI_PAIR256
#undef C1CWI_LOAD256
#endif
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
#include <emmintrin.h>
#define C1CWI_LOAD128(p,i) _mm_loadu_si128((const __m128i*)((p)+(i)))
#define C1CWI_PAIR128(i) _mm_xor_si128(C1CWI_LOAD128(p,i),C1CWI_LOAD128(q,i))
static int C1CWI_EqualSSE2(const unsigned char*p,const unsigned char*q,unsigned prefix){
    const unsigned char*stop=p+prefix,*textEnd=p+C1CWI_END,*end=textEnd+C1CWI_TAIL;
    __m128i a=_mm_setzero_si128(),b=a,c=a,d=a;
    while(p<stop){
        a=_mm_or_si128(a,C1CWI_PAIR128(0));
        b=_mm_or_si128(b,C1CWI_PAIR128(16));
        c=_mm_or_si128(c,C1CWI_PAIR128(32));
        d=_mm_or_si128(d,C1CWI_PAIR128(48));
        p+=64;q+=64;
    }
    while(p<textEnd){
        a=_mm_or_si128(a,C1CWI_LOAD128(p,0));
        b=_mm_or_si128(b,C1CWI_LOAD128(p,16));
        c=_mm_or_si128(c,C1CWI_LOAD128(p,32));
        d=_mm_or_si128(d,C1CWI_LOAD128(p,48));
        p+=64;
    }
    while(end-p>=64){
        a=_mm_or_si128(a,C1CWI_PAIR128(0));
        b=_mm_or_si128(b,C1CWI_PAIR128(16));
        c=_mm_or_si128(c,C1CWI_PAIR128(32));
        d=_mm_or_si128(d,C1CWI_PAIR128(48));
        p+=64;q+=64;
    }
    if(C1CWI_TAIL%64){
        q-=64-C1CWI_TAIL%64;p=end-64;
        a=_mm_or_si128(a,C1CWI_PAIR128(0));
        b=_mm_or_si128(b,C1CWI_PAIR128(16));
        c=_mm_or_si128(c,C1CWI_PAIR128(32));
        d=_mm_or_si128(d,C1CWI_PAIR128(48));
    }
    a=_mm_or_si128(_mm_or_si128(a,b),_mm_or_si128(c,d));
    return _mm_movemask_epi8(_mm_cmpeq_epi8(a,_mm_setzero_si128()))==65535;
}
#undef C1CWI_PAIR128
#undef C1CWI_LOAD128
#endif
static int C1CWI_Equal(const c1CWImage_t*image,const cwDef_t*definition){
    const unsigned char*p=(const unsigned char*)definition;
    unsigned i=image->prefix;
    if((i^image->complement)!=65535u||i<C1CWI_TEXT||i>C1CWI_END||
        (i-C1CWI_TEXT)%C1CWI_BLOCK)return 0;
#if defined(_MSC_VER) && _MSC_VER>=1800 && (defined(_M_IX86)||defined(_M_X64))
    if(R325_HasAvx2())return C1CWI_EqualAVX2(p,image->packed,i);
#endif
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
    return C1CWI_EqualSSE2(p,image->packed,i);
#else
    {static const unsigned char zero[CW_TEXT_SIZE]={0};
     return !memcmp(p,image->packed,i)&&!memcmp(p+i,zero,C1CWI_END-i)&&
        !memcmp(p+C1CWI_END,image->packed+i,C1CWI_TAIL);}
#endif
}
#endif
