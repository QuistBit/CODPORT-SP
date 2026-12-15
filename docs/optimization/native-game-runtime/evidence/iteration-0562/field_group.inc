static int GscMapItemFieldClassify(void *user,const GscEntityRef *entity,
    const char *name,char *error,size_t size) {
    (void)user;(void)error;(void)size;
    if(!name)return -1;if(strcmp(name,"count"))return 0;
    return GscMapItemCurrent(NULL)&&G_Cod1ItemLifecycleOwns(entity)?1:-1;
}
static int GscMapItemFieldRead(void *user,const GscEntityRef *entity,
    const char *name,GscStringCastValue *out,char *error,size_t size) {
    int32_t count;GscStringCastValue value;(void)user;
    if(!out||!name||strcmp(name,"count")||!GscMapItemCurrent(NULL)||
       !G_Cod1ItemLifecycleGetCount(entity,&count,error,size))return 0;
    memset(&value,0,sizeof(value));value.type=5;value.integer=count;*out=value;return 1;
}
static int GscMapItemFieldWrite(void *user,const GscEntityRef *entity,
    const char *name,const GscStringCastValue *value,char *error,size_t size) {
    int32_t count;(void)user;
    if(!name||strcmp(name,"count")||!value||!GscMapItemCurrent(NULL))return 0;
    if(value->type==5)count=value->integer;
    else if(value->type==4&&isfinite(value->number)&&value->number>=-2147483648.0&&
            value->number<2147483648.0&&
            (double)(int32_t)value->number==(double)value->number)count=(int32_t)value->number;
    else return 0;
    return G_Cod1ItemLifecycleSetCount(entity,count,error,size);
}
static const GscEntityFieldHost *GscMapItemFieldHost(void) {
    static const GscEntityFieldHost host={NULL,GscMapItemFieldClassify,
        GscMapItemFieldRead,GscMapItemFieldWrite};return &host;
}

/* count is a native field for both owners. On a composed Actor map the
 * Session forwards every spelling of it to this host before Actor dispatch.
 * A missing, stale or ambiguous allocation is never a script variable. */
#include "../g_cod1_spawner.h"
enum { MAP_COUNT_NONE, MAP_COUNT_ITEM, MAP_COUNT_SPAWNER };
static int GscMapCountOwner(const GscEntityRef *ref) {
    int item,spawner;
    if(!ref||!GscMapItemCurrent(NULL)||!gscOrdinaryBspSelected||
       !G_Cod1EntitySameAllocation(ref))return MAP_COUNT_NONE;
    item=G_Cod1ItemLifecycleOwns(ref)!=0;
    spawner=G_Cod1SpawnerIntakeIdentity(ref)!=0;
    if(item==spawner)return MAP_COUNT_NONE;
    return item?MAP_COUNT_ITEM:MAP_COUNT_SPAWNER;
}
static int GscMapCountClassify(void *user,const GscEntityRef *ref,
    const char *name,char *error,size_t size) {
    (void)user;(void)error;(void)size;
    if(!name)return -1;
    if(strcmp(name,"count"))return 0;
    return GscMapCountOwner(ref)!=MAP_COUNT_NONE?1:-1;
}
static int GscMapCountRead(void *user,const GscEntityRef *ref,
    const char *name,GscStringCastValue *out,char *error,size_t size) {
    if(!name||strcmp(name,"count")||!out)return 0;
    switch(GscMapCountOwner(ref)){
    case MAP_COUNT_ITEM:return GscMapItemFieldRead(user,ref,name,out,error,size);
    case MAP_COUNT_SPAWNER:return G_Cod1SpawnerCountRead(ref,out,error,size);
    default:return 0;
    }
}
static int GscMapCountWrite(void *user,const GscEntityRef *ref,
    const char *name,const GscStringCastValue *value,char *error,size_t size) {
    if(!name||strcmp(name,"count")||!value)return 0;
    switch(GscMapCountOwner(ref)){
    case MAP_COUNT_ITEM:return GscMapItemFieldWrite(user,ref,name,value,error,size);
    case MAP_COUNT_SPAWNER:return G_Cod1SpawnerCountWrite(ref,value,error,size);
    default:return 0;
    }
}
static const GscEntityFieldHost *GscMapCountFieldHost(void) {
    static const GscEntityFieldHost host={NULL,GscMapCountClassify,
        GscMapCountRead,GscMapCountWrite};return &host;
}
