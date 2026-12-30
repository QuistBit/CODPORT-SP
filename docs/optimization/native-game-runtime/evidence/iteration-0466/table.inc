/* Map resource initialized after the fresh BSP format probe. Never select
 * a physical archive or a script profile here. The engine owns FS order. */
#include <float.h>
#include <stdlib.h>
enum { C1_DAMAGE_LOCATION_COUNT=19, C1_DAMAGE_SCRIPT_LOCATION=2 };
static const char *const cod1DamageNames[C1_DAMAGE_LOCATION_COUNT]={
    "none","helmet","head","neck","torso_upper","torso_lower",
    "right_arm_upper","left_arm_upper","right_arm_lower","left_arm_lower",
    "right_hand","left_hand","right_leg_upper","left_leg_upper",
    "right_leg_lower","left_leg_lower","right_foot","left_foot","gun"
};
static struct {
    uint64_t epoch;
    int loaded;
    float values[C1_DAMAGE_LOCATION_COUNT];
} cod1DamageTable;
static void DamageTableReset(void){
    memset(&cod1DamageTable,0,sizeof(cod1DamageTable));
}
static int DamageTableOwner(uint64_t epoch){
    return epoch&&epoch==cod1EntityEpoch&&epoch==cod1DamageTable.epoch&&
        cod1EntityActive&&G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER;
}
int G_Cod1DamageTableCurrent(uint64_t epoch){
    return cod1EntityReady&&cod1DamageTable.loaded&&DamageTableOwner(epoch);
}
/* 200750AB accepts decimal prefixes including D exponents. A modern
 * strtod may additionally consume hex, infinity and NaN. Limit the prefix
 * before conversion. Overflow is outside the admitted calculation domain. */
static int DamageTableNumber(const char *text,float *out){
    char token[BIG_INFO_STRING];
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
    /* Every token byte consumed one byte of a bounded Info value. */
    token[n]=0;
    number=strtod(token,NULL);
    if(!isfinite(number)||number>FLT_MAX||number< -FLT_MAX)return 0;
    *out=(float)number;
    return 1;
}
/* 1 published, 0 failure on this map, -1 ownership changed during a trap.
 * Claim the epoch before opening so no callback can reload the same epoch.
 * The file handle belongs to this invocation, including all error paths. */
int G_Cod1DamageTableBegin(void){
    static const char header[]="LOCDMGTABLE";
    const int prefix=(int)sizeof(header)-1;
    char data[BIG_INFO_STRING];
    fileHandle_t file=0;
    uint64_t epoch=cod1EntityEpoch;
    int size,count,i,ok=0;
    if(!epoch||!cod1EntityActive||cod1EntityReady||cod1DamageTable.epoch||
       !G_Cod1MapEntities()||g_gametype.integer!=GT_SINGLE_PLAYER)return 0;
    cod1DamageTable.epoch=epoch;
    size=trap_FS_FOpenFile("info/ai_lochit_dmgtable",&file,FS_READ);
    if(!DamageTableOwner(epoch)||!file||size<prefix)goto done;
    count=trap_FS_ReadCount(data,prefix,file);
    if(!DamageTableOwner(epoch)||count!=prefix||memcmp(data,header,prefix))goto done;
    size-=prefix;
    if(size>=BIG_INFO_STRING)goto done;
    count=trap_FS_ReadCount(data,size,file);
    if(count==size){data[size]=0;ok=1;}
done:
    if(file)trap_FS_FCloseFile(file);
    if(!DamageTableOwner(epoch)||cod1EntityReady)return -1;
    if(!ok||!Info_Validate(data))return 0;
    for(i=0;i<C1_DAMAGE_LOCATION_COUNT;++i){
        const char *s=Info_ValueForKey(data,cod1DamageNames[i]);
        float value=i==C1_DAMAGE_LOCATION_COUNT-1?0.0f:1.0f;
        if(*s&&!DamageTableNumber(s,&value))return 0;
        cod1DamageTable.values[i]=value;
    }
    cod1DamageTable.loaded=1;
    return 1;
}
