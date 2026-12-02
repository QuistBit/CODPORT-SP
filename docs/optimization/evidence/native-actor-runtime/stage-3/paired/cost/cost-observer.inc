
/* Private Windows x86 GAME diagnostic. The route is bounded by script markers
 * offline. No retail/game assets or server-tick decisions depend on this file. */
#include <stdio.h>
#include <stdlib.h>
typedef struct {
    int tick,kind;
    unsigned units,physical,ordinal;
    char tag[128];
} C1BoneRow;
static C1BoneRow boneRows[512];
static unsigned boneUsed,boneLost;
void C1BoneCost(int kind,unsigned units,unsigned physical,unsigned ordinal,const char *tag){
    C1BoneRow *r;
    if(boneUsed==sizeof(boneRows)/sizeof(boneRows[0])){boneLost++;return;}
    r=boneRows+boneUsed++;r->tick=level.time;r->kind=kind;r->units=units;r->physical=physical;r->ordinal=ordinal;
    r->tag[0]=0;
    if(tag)strcpy(r->tag,tag);
}
void C1BoneFlush(void){
    static FILE *file;
    if(boneUsed||boneLost){
        const char *path;
        if(!file&&(path=getenv("CODPORT_DOBJ_COUNTS"))!=NULL)file=fopen(path,"wb");
        if(file){
            if(boneLost){C1BoneRow lost={0};lost.kind=-1;lost.units=boneLost;fwrite(&lost,sizeof(lost),1,file);}
            fwrite(boneRows,sizeof(boneRows[0]),boneUsed,file);
            fflush(file);
        }
        boneUsed=boneLost=0;
    }
}
