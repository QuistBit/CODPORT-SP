#include <assert.h>
#include <stdio.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_stance_move.h"
#include "mode.inc"
#include "linked.inc"
#include "add.inc"
void command(const char *);
void startInput(void),makeInput(usercmd_t *),snapshotBan(int),checkKeys(void);
int writes(void),lookups(void),permanent(void),temporary(void),jumping(void);
void deliver(playerState_t *,playerState_t *),reconcile(playerState_t *),remote(void);
void passPS(playerState_t *,playerState_t *,playerState_t *),passCmd(usercmd_t *,usercmd_t *);
static playerState_t recent;
static int kind(int event){
    return event?140+event-EV_COD1_STANCE_STAND:0;
}
static int stanceBits(int n){return n==2?16384:n?32768:0;}
static void send(playerState_t *state,playerState_t *prior){
    playerState_t decoded={0};
    passPS(state,prior,&decoded);
    deliver(&decoded,prior);
    recent=decoded;
}
static void action(const char *name){
    usercmd_t raw,c;
    if(atoi(name)){
        playerState_t ps=recent;
        BG_AddPredictableEventToPlayerstate(EV_COD1_STANCE_STAND+atoi(name)-140,0,&ps);
        send(&ps,&recent);
    }else command(name);
    makeInput(&raw);passCmd(&raw,&c);
    assert(c.wbuttons&WBUTTON_COD1_STANCE);
    printf("A %s %d %d %d %d\n",name,permanent(),temporary(),stanceBits(BG_Cod1LinkRequest(&c)),jumping());
}
static void request(int old,int want,int denied,int held){
    playerState_t ps={0};pmove_t m={0};
    m.ps=&ps;
    m.cmd.wbuttons=WBUTTON_COD1_STANCE|(want==2?WBUTTON_COD1_PRONE:0);
    m.cmd.upmove=want==1?-127:0;
    ps.stats[STAT_COD1_MODE]=denied<<COD1_STANCE_PERMISSION_SHIFT;
    int next=BG_Cod1OrdinaryRequest(&m,old,want);
    assert(next==BG_Cod1LinkRequest(&m.cmd));
    assert(!ps.eventParms[0]);
    printf("O %d %d %d %d %d %d %d\n",old,want,denied,held,stanceBits(next),ps.eventSequence,kind(ps.events[0]));
}
static void init(playerState_t *ps,pmove_t *m,int mode,int old,int denied){
    ps->cod1LinkMode=mode;m->ps=ps;
    ps->stats[STAT_COD1_MODE]=denied<<COD1_STANCE_PERMISSION_SHIFT;
    if(old)ps->pm_flags=PMF_DUCKED;
    VectorSet(ps->mins,-15,-15,-24);VectorSet(ps->maxs,15,15,48);
    ps->standViewHeight=36;ps->crouchViewHeight=16;ps->deadViewHeight=-16;
    ps->cod1EyeHeight=ps->cod1EyeTarget=old?40:60;
}
static void bound(int mode,int old,int want,int denied,int held){
    playerState_t ps={0};pmove_t m={0};pml_t local={0};
    int intent;
    init(&ps,&m,mode,old,denied);
    m.cmd.wbuttons=WBUTTON_COD1_STANCE|(want==2?WBUTTON_COD1_PRONE:0);
    m.cmd.upmove=want==1?-127:0;m.cmd.serverTime=1050;
    local.msec=50;local.frametime=.05f;
    intent=BG_Cod1LinkRequest(&m.cmd);
    assert(BG_Cod1LinkEnterMove(&m,&local,mode));
    assert(BG_Cod1LinkStance(&m,&local,&intent,1)>=0);
    printf("B %d %d %d %d %d %d %d %d %d\n",mode,old,want,denied,held,ps.pm_flags&PMF_DUCKED?2:0,
           stanceBits(intent),ps.eventSequence,kind(ps.events[0]));
}
static void checkLoop(int linked,int held){
    int start=writes(),before=lookups(),intent;
    playerState_t ps=recent,prior;
    pmove_t m={0};pml_t local={0};usercmd_t cmd;
    command("goprone");
    if(held)command("+prone");
    snapshotBan(5);
    makeInput(&cmd);passCmd(&cmd,&m.cmd);
    intent=BG_Cod1LinkRequest(&m.cmd);
    assert(intent==2);
    init(&ps,&m,linked,0,linked?0:4);
    prior=ps;
    if(linked){
        local.msec=50;local.frametime=.05f;
        assert(BG_Cod1LinkEnterMove(&m,&local,1));
        assert(BG_Cod1LinkStance(&m,&local,&intent,1)==C1LS_STAND);
        assert(BG_Cod1LinkStance(&m,&local,&intent,1)==C1LS_OK);
    }else{
        assert(BG_Cod1CheckStance(&m));assert(BG_Cod1CheckStance(&m));
    }
    assert(ps.eventSequence==prior.eventSequence+1);
    send(&ps,&prior);
    assert(lookups()==before+1 && writes()==start+!held);
    deliver(&ps,&ps);
    makeInput(&cmd);passCmd(&cmd,&m.cmd);
    assert(BG_Cod1LinkRequest(&m.cmd)==(held?2:0) && permanent()==(held?2:0));
    if(held){command("-prone");assert(!temporary() && permanent()==2);}
    assert(lookups()==before+1 && writes()==start+!held);
    printf("L %d %d %d %d\n",linked,held,permanent(),writes()-start);
}
int main(void){
    assert(EV_MAX_EVENTS<=256 && EV_COD1_STANCE_PRONE==EV_COD1_STANCE_STAND+2);
    setvbuf(stdout,NULL,_IONBF,0);
    startInput();
    #include "cases.inc"
    checkKeys();
    for(int l=0;l<=1;l++)for(int h=0;h<=1;h++)checkLoop(l,h);
    int prior=writes(),before=lookups();
    remote();assert(writes()==prior && lookups()==before);
    recent.events[(recent.eventSequence-1)&(MAX_EVENTS-1)]=EV_COD1_STANCE_CROUCH;
    reconcile(&recent);reconcile(&recent);
    assert(writes()==prior+1 && lookups()==before+1 && permanent()==1);
    /* The main reconciliation path in CG_TransitionPlayerState uses the
     * previous playerState_t. Exercise a replaced ID in the same slot. */
    playerState_t next=recent;
    next.events[(next.eventSequence-1)&(MAX_EVENTS-1)]=EV_COD1_STANCE_STAND;
    send(&next,&recent);
    deliver(&next,&recent);
    assert(writes()==prior+2 && lookups()==before+2 && permanent()==0);
    /* Ownership at delivery, including a key edge after command creation. */
    playerState_t delayed=recent;
    BG_AddPredictableEventToPlayerstate(EV_COD1_STANCE_PRONE,0,&delayed);
    command("+movedown");
    send(&delayed,&recent);
    assert(!permanent() && writes()==prior+2 && lookups()==before+3);
    BG_AddPredictableEventToPlayerstate(EV_COD1_STANCE_CROUCH,0,&delayed);
    command("-movedown");
    send(&delayed,&recent);
    assert(permanent()==1 && writes()==prior+3 && lookups()==before+4);
    printf("events %d %d %d lookups %d writes %d\n",EV_COD1_STANCE_STAND,EV_COD1_STANCE_CROUCH,EV_COD1_STANCE_PRONE,lookups(),writes());
    return 0;
}
