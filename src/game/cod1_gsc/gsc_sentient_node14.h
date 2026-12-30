#ifndef GSC_SENTIENT_NODE14_H
#define GSC_SENTIENT_NODE14_H

/* Internal read-only native field result. Keep the existing Session copy
 * size and scalar tags. This tag never enters a string cast or a write. */
enum { GSC_FIELD_NODE14=0x4e4f4445 };
typedef char GscFieldNode14Size[sizeof(GscNodeRef)<=sizeof(((GscStringCastValue*)0)->string)?1:-1];
static int GscFieldNode14Name(const char *s){
    const char *want;
    if(!s)return 0;
    want=(*s=='n'||*s=='N')?"node":"chainnode";
    while(*want){
        if(*s!=*want&&*s!=*want-'a'+'A')return 0;
        ++s;++want;
    }
    return !*s;
}
#endif
