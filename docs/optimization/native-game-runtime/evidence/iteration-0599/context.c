/* Production map adapter and registry. The map-ready switch and clock
 * are the only map inputs, with an isolated, read-only resource directory. */
#include "g_spawn.c"
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include "gsc_host/g_cod1_campaign_config47.h"
void dllEntry(int(QDECL*)(int,...));
#include "bg_cod1_weapondef.h"
static int QDECL engine(int cmd,...){
    va_list ap;int ok=0;
    va_start(ap,cmd);
    switch(cmd){
    case G_CVAR_VARIABLE_INTEGER_VALUE:{
        const char *k=va_arg(ap,const char*);
        if(!strcmp(k,C1CP47_FeatureName(C1CP47_F_ENABLE)))ok=1;
        else if(!strcmp(k,C1CP47_FeatureName(C1CP47_F_MODE)))ok=43;
        else assert(!strcmp(k,"savegame_loading"));
        break;}
    case G_PRINT:break;
    case G_ERROR:fprintf(stderr,"%s\n",va_arg(ap,const char*));exit(2);
    default:fprintf(stderr,"unhandled service %d\n",cmd);exit(2);
    }
    va_end(ap);return ok;
}
static int WCList(void*u,char*out,int cap){FILE*f;size_t n,i;int count=0,bad;(void)u;f=fopen("weapons-list.bin","rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;if(bad||!n||n>=(size_t)cap||out[n-1])return -1;for(i=0;i<n;i++)if(!out[i])count++;return count;}
static int WCRead(void*u,const char*path,char*out,int cap){FILE*f;size_t n;int bad;(void)u;f=fopen(path,"rb");if(!f)return -1;n=fread(out,1,(size_t)cap,f);bad=ferror(f)||!feof(f);if(fclose(f))bad=1;return bad||n>=(size_t)cap?-1:(int)n;}
static int WCLoaded(void*u){(void)u;return 1;}
char tag[128],answer[128];
static unsigned version;
void boot(void){
    cwTableHost_t bank={NULL,WCLoaded,WCList,WCRead};
    dllEntry(engine);g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
    level.gentities=g_entities;level.clients=g_clients;level.num_entities=MAX_CLIENTS;
    G_Cod1EntityMapBegin();G_Cod1EntityMapReady();
    assert(CW_LoadOriginalTable(&bank)==48&&CW_Count()==48);
    version=CW_RegistryRevision();
    assert(version&&G_Cod1EntityMapEpoch());
    for(int i=0;i<CW_Count();++i){
        const cwDef_t *item=CW_Get(i);
        const char *key=CW_String(item,"radiantName");
        if(key&&key[0]&&strlen(key)<128&&item->name[0]&&strlen(item->name)<128){
            strcpy(tag,item->name);strcpy(answer,key);
            return;
        }
    }
    abort();
}
void gameTime(int n){level.previousTime=level.time;level.time=n;}
void endMap(void){
    assert(CW_Count()==48&&CW_RegistryRevision()==version);
    CW_ResetRegistry();
    G_Cod1EntityMapEnd();assert(!G_Cod1EntityMapEpoch());
}
