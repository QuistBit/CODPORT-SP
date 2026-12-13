#include <assert.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "mode.inc"
#include "bg_cod1_link_stance.h"
#include <stdio.h>
#include "bg_cod1_stance_move.h"
static int blocked,count;
static float top;
void QDECL Com_Error(int level,const char *error,...){abort();}
static void fit(trace_t *hit,const vec3_t start,const vec3_t mins,const vec3_t maxs,
                const vec3_t end,int owner,int mask) {
    assert(!memcmp(start,end,12));
    assert(mins[0]==-15 && mins[1]==-15 && mins[2]==-24);
    assert(maxs[0]==15 && maxs[1]==15 && ++count==1);
    top=maxs[2]-mins[2];
    memset(hit,0,sizeof(*hit));
    hit->startsolid=blocked?qtrue:qfalse;
    hit->fraction=1;
}
int main(void){
    FILE *f=fopen("joint/paired-plain/input.bin","rb");
    playerState_t ps;
    int samples=0;
    assert(f && sizeof(ps)==1560);
    while(fread(&ps,sizeof(ps),1,f)==1){
        const int mode[]={0,1,0,0,0,1,0,0};
        const int want[]={0,0,0,1,0,1,0,0};
        if(ps.cod1LinkMode!=1 || ps.cod1EyeHeight!=60)continue;
        assert(ps.pm_type==PM_NORMAL && ps.maxs[2]==48 && ps.mins[2]==-24);
        for(int j=0;j<8;j++){
            pmove_t m={0};
            pml_t local={0};
            int intent;
            m.ps=&ps;m.trace=fit;ps.cod1LinkMode=mode[j];
            m.cmd.wbuttons=WBUTTON_COD1_STANCE;
            m.cmd.serverTime=1100+j*50;m.cmd.upmove=want[j]?-127:0;
            local.frametime=.05f;local.msec=50;
            blocked=j==6;count=0;top=0;
            if(mode[j]){
                intent=BG_Cod1LinkRequest(&m.cmd);
                assert(BG_Cod1LinkStance(&m,&local,&intent,1)==C1LS_OK);
            } else assert(BG_Cod1CheckStance(&m));
            assert(count==(j==4 || j==6 || j==7));
            assert(m.maxs[0]==15 && m.maxs[1]==15 && ps.maxs[2]==48);
            printf("%d %d %d %d %d %d %d %d\n",samples,j,mode[j],want[j],ps.pm_flags&PMF_DUCKED?2:0,
                   (int)(m.maxs[2]-m.mins[2]),ps.viewheight+24,(int)top);
        }
        samples++;
    }
    assert(samples==10);
    fclose(f);
    return 0;
}
