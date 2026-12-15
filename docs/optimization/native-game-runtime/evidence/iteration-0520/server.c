/* Real server bank and immutable model resource. Controlled file services. */
#include "candidate-src/src/server/server.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "candidate-src/src/server/sv_cod1_precache.inc"
server_t sv;
static int allocations,active,files,freed;
static int rejectFile;
qboolean CM_HasV59(void){return qtrue;}
void *Z_Malloc(int n){assert(n>0);allocations++;active++;return calloc(1,n);}
void Z_Free(void *p){if(p){assert(active>0);active--;free(p);}}
int FS_ReadFile(const char *path,void**out){
    int len;
    assert(out&&(!strncmp(path,"xmodel/",7)||!strncmp(path,"xmodelparts/",12)));
    if(rejectFile){*out=NULL;return -1;}
    printf("?%s\n",path);
    assert(fread(&len,4,1,stdin)==1&&len>0&&len<16000000);
    *out=malloc(len+1);assert(*out&&fread(*out,1,len,stdin)==(size_t)len);
    ((byte*)*out)[len]=0;files++;return len;
}
void FS_FreeFile(void*p){assert(p);free(p);freed++;}
void server_clear(int missing){
    SV_Cod1PrecacheClearScene();
    sv.serverId++;sv.state=SS_LOADING;
    rejectFile=missing;
    assert(!active&&files==freed);
}
void server_close(void){sv.state=SS_GAME;}
int server_read(void){return files;}
int server_alloc(void){return allocations;}
