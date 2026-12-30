#include <assert.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "mode.inc"
#include "bg_cod1_link_stance.h"
void CONSUME(playerState_t *ps,int time,int want,unsigned *row) {
    pmove_t m={0};
    pml_t local={0};
    int intent,result;
    local.msec=50;local.frametime=.05f;
    m.ps=ps;m.cmd.serverTime=time;
    m.cmd.wbuttons=WBUTTON_COD1_STANCE;
    if(want==2)m.cmd.wbuttons|=WBUTTON_COD1_PRONE;
    if(want==1)m.cmd.upmove=-127;
    intent=BG_Cod1LinkRequest(&m.cmd);
    assert(intent==want);
    assert(BG_Cod1LinkEnterMove(&m,&local,ps->cod1LinkMode));
    result=BG_Cod1LinkStance(&m,&local,&intent,1);
    assert(result>=0 && !memcmp(m.mins,ps->mins,12) && m.maxs[0]==15 && m.maxs[1]==15);
    assert(ps->mins[2]==-24 && ps->maxs[2]==48 && ps->groundEntityNum==ENTITYNUM_NONE);
    row[0]=want;
    row[1]=(unsigned)(m.maxs[2]-m.mins[2]);
    row[2]=ps->viewheight+24;
    memcpy(row+3,&ps->cod1EyeHeight,4);
    row[4]=ps->cod1EyeStart;
    row[5]=ps->cod1EyeTarget;
    row[6]=ps->cod1EyeDown;
    row[7]=(ps->pm_flags&PMF_COD1_PRONE)?1:(ps->pm_flags&PMF_DUCKED)?2:0;
    if(result!=C1LS_OK){
        row[8]++;
        row[9]=result==C1LS_STAND?140:141;
    }
}
