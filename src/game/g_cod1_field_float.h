#ifndef G_COD1_FIELD_FLOAT_H
#define G_COD1_FIELD_FLOAT_H
#include <float.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
/* 200750AB accepts decimal prefixes including D exponents. A modern
 * strtod may additionally consume hex, infinity and NaN. Limit the prefix
 * before conversion. Overflow is outside the admitted calculation domain. */
static int C1_ReadFieldFloat(const char *text,float *out){
    char token[BIG_INFO_STRING];
    if(!text||!out||strlen(text)>=sizeof(token))return 0;
    const char *p=text;
    int digits=0;
    size_t n=0;
    double number;
    while(*p==' '||(*p>='\t'&&*p<='\r'))++p;
    if(*p=='-'||*p=='+')token[n++]=*p++;
    while(*p>='0'&&*p<='9'){token[n++]=*p++;++digits;}
    if(*p=='.'){
        token[n++]=*p++;
        while(*p>='0'&&*p<='9'){token[n++]=*p++;++digits;}
    }
    if(!digits){*out=0;return 1;}
    if(*p=='d'||*p=='D'||*p=='e'||*p=='E'){
        ++p;token[n++]='e';
        if(*p=='-'||*p=='+')token[n++]=*p++;
        while(*p>='0'&&*p<='9')token[n++]=*p++;
    }
    /* Every token byte consumed one byte of a bounded value. */
    token[n]=0;
    number=strtod(token,NULL);
    if(!isfinite(number)||number>FLT_MAX||number< -FLT_MAX)return 0;
    *out=(float)number;
    return 1;
}
#endif
