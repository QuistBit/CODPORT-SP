/* Script API[0], 469A70. Cast to bool, distinct from GetInt. Numeric
 * strings use the low dword of the signed decimal prefix, including wrap.
 * The native zero check accepts a leading zero or .0 after an optional sign.
 * Keep argument errors pending until GAME checks the receiver. */
static int actor_method_bool(const Value*v,int*out){
    if(v->kind==V_NUMBER){
        if(v->integer && v->integer_exact){*out=v->integer_value!=0;return 1;}
        if(!isfinite(v->number))return 0;
        if(v->integer && (trunc((double)v->number)!=v->number ||
           (double)v->number<INT32_MIN || (double)v->number>INT32_MAX))return 0;
        *out=v->number!=0;
        return 1;
    }
    if(v->kind==V_STRING && memchr(v->str,0,sizeof(v->str))){
        const unsigned char*p=(const unsigned char*)v->str,*z=p;
        uint32_t value=0;
        while(*p==' '||(*p>=9&&*p<=13))p++;
        if(*p=='-'||*p=='+')p++;
        while(*p>='0'&&*p<='9'){value=value*10u+(*p-'0');p++;}
        if(value){*out=1;return 1;}
        while(*z && (*z<=32||*z>=128))z++;
        if(*z=='-'||*z=='+')z++;
        if(*z=='0'||(*z=='.'&&z[1]=='0')){*out=0;return 1;}
    }
    return 0;
}
