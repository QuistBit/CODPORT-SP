#include <assert.h>
#include <stdio.h>
#include <io.h>
#include <fcntl.h>
#include "q_shared.h"
#include "bg_public.h"
#define V59_EMBEDDED
#include "v59_collision.h"
#include "bg_cod1_stance_trace.h"
static v59_world *codWorld;
static v59_context *codContext;
static cvar_t enabled,*codPlayerClip=&enabled;
static int fallbackQueries,shapeFallbacks,warnedRotation,tiltedFallbacks,nativeQueries;
static void CM_Cod1DiagReport(void){}
static void CI_TraceSurface(trace_t *hit,unsigned surface){(void)hit;(void)surface;}
void QDECL Com_Printf(const char *fmt,...){(void)fmt;}
void QDECL Com_Error(int code,const char *fmt,...){abort();}
#include "world.inc"
static void check(int model,const v59_brush_info *b,int hull,int *different,int *picked){
    vec3_t a,z,lo={-6,-6,-6},hi={6,6,6};
    int before=hull?MASK_PLAYERSOLID:MASK_DEADSOLID;
    int after=hull?BG_Cod1HullMask(COD1_PLAYER_MASK):COD1_SUPPORT_MASK;
    if(hull){VectorSet(lo,-15,-15,0);VectorSet(hi,15,15,50);}
    for(int k=0;k<3;k++)a[k]=z[k]=(b->mins[k]+b->maxs[k])*.5f;
    a[2]=b->maxs[2]+30;z[2]=b->maxs[2]-30;
    trace_t oldHit,newHit;
    assert(CM_TraceV59Internal(&oldHit,a,z,lo,hi,model,before,1,NULL,qtrue));
    if(!model)assert(CM_Cod1NativeWorldTrace(&newHit,a,z,lo,hi,after,1));
    else assert(CM_TraceV59Internal(&newHit,a,z,lo,hi,model,after,1,NULL,qfalse));
    if(newHit.fraction!=oldHit.fraction || newHit.startsolid!=oldHit.startsolid || newHit.allsolid!=oldHit.allsolid ||
       newHit.contents!=oldHit.contents)(*different)++;
    if(newHit.fraction<1 && (newHit.contents&0x10) && !(newHit.contents&before))(*picked)++;
}
int main(void){
    int bytes;
    unsigned char *map;
    char error[512]={0};
    enabled.integer=1;
    _setmode(_fileno(stdin),_O_BINARY);
    while(fread(&bytes,4,1,stdin)==1){
        assert(bytes>0 && bytes<200000000);
        map=malloc(bytes);
        assert(map && fread(map,1,bytes,stdin)==(size_t)bytes);
        codWorld=v59_load(map,bytes,error,sizeof(error));
        if(!codWorld){fprintf(stderr,"%s\n",error);return 1;}
        codContext=v59_context_create(codWorld);
        assert(codContext);
        int selected[2]={0},diff[2]={0},hits[2]={0},count=0;
        nativeQueries=shapeFallbacks=tiltedFallbacks=0;
        for(int model=0;model<v59_model_count(codWorld);model++){
            int first,n,surfaces;
            assert(!v59_model_brush_range(codWorld,model,&first,&n,&surfaces));
            for(int j=first;j<first+n;j++){
                v59_brush_info b;
                assert(!v59_get_brush(codWorld,j,&b));
                if(!(b.contents&COD1_SUPPORT_MASK)||(b.contents&MASK_DEADSOLID))continue;
                selected[model!=0]++;
                for(int k=0;k<2;k++)check(model,&b,k,&diff[k],&hits[k]);
                count++;
            }
        }
        vec3_t zero={0},lo={-6,-6,-6},hi={6,7,6};
        trace_t out={0};out.fraction=.375f;
        sphere_t tilt={0};tilt.offset[0]=1;
        assert(!CM_Cod1NativeWorldTrace(&out,zero,zero,lo,hi,COD1_SUPPORT_MASK,1));
        assert(out.fraction==.375f);
        hi[1]=6;
        assert(!CM_TraceV59Internal(&out,zero,zero,lo,hi,0,COD1_SUPPORT_MASK,1,&tilt,qfalse));
        assert(!CM_TraceV59Internal(&out,zero,zero,lo,hi,510,COD1_SUPPORT_MASK,1,NULL,qfalse));
        assert(shapeFallbacks==1 && tiltedFallbacks==1 && nativeQueries==count*4);
        printf("%d %d %d %d %d %d %d\n",selected[0],selected[1],diff[0],diff[1],hits[0],hits[1],nativeQueries);
        v59_context_free(codContext);codContext=NULL;
        v59_free(codWorld);codWorld=NULL;free(map);
    }
    return 0;
}
