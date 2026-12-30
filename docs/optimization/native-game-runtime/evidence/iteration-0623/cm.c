#include "geometry.inc"
#include "q_shared.h"
#define CAPSULE_MODEL_HANDLE 510
#define BOX_MODEL_HANDLE 511
static v59_world *codWorld;
static v59_context *codContext;
#include "cm_cod1_path_world_sight.inc"
static int synthetic;
qboolean CM_HasV59(void) { return codWorld && codContext ? qtrue : qfalse; }
int CM_NumInlineModels(void) { return codWorld->nmodels; }

int selectMap(const char *id, int emit) {
    if ((synthetic=!strcmp(id,"fixture")) != 0) {
        static model models[4];
        codWorld=fixture();
        codWorld->nmodels=4;
        codWorld->models=models;
        models[1].ranges[4]=1;
        models[1].ranges[5]=1;
        models[2].ranges[3]=3;
        models[3].ranges[2]=2;
        models[3].ranges[3]=1;
    } else {
        char error[512]={0};
        size_t bytes;
        unsigned char *p=read_map(id,&bytes);
        if (!p) return 0;
        codWorld=v59_load(p,bytes,error,sizeof(error));
        free(p);
        if (!codWorld) {fprintf(stderr,"%s\n",error);return 0;}
    }
    codContext=v59_context_create(codWorld);
    if (!codContext) return 0;
    if (emit) geometry(codWorld);
    return 1;
}
void releaseMap(void) {
    v59_context_free(codContext);
    if (!synthetic) v59_free(codWorld);
    codContext=NULL;
    codWorld=NULL;
}
