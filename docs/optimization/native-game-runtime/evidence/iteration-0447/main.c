#include <assert.h>
#include <stdio.h>
#include "q_shared.h"
#include "bg_public.h"
#include "bg_local.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_posture_state.h"
#include "bg_cod1_stance_move.h"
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
static int block,probes[2],count;
static void probe(trace_t *t,const vec3_t start,const vec3_t mins,const vec3_t maxs,const vec3_t end,int id,int mask) {
    int top=(int)(maxs[2]-mins[2]);
    assert(!memcmp(start,end,sizeof(vec3_t)) && !id && mask==MASK_PLAYERSOLID);
    assert(mins[0]==-15 && maxs[0]==15 && mins[1]==-15 && maxs[1]==15);
    assert(count<2 && (top==50 || top==72));
    probes[count++]=top;
    memset(t,0,sizeof(*t));
    t->fraction=1;
    t->startsolid=block==4;
    t->allsolid=!!(block&(top==72?1:2));
}
static int input(usercmd_t *cmd){
    return stanceBits((cmd->wbuttons&WBUTTON_COD1_PRONE)?2:(cmd->upmove<0))|(cmd->cod1StanceTemporary<<9);
}
static void setup(pmove_t *m,playerState_t *ps,int old,int ban,int elapsed){
    m->ps=ps;m->trace=probe;m->tracemask=MASK_PLAYERSOLID;
    ps->pm_flags=PMF_DUCKED|(old==2?PMF_COD1_PRONE:0);
    ps->stats[STAT_COD1_MODE]=ban<<COD1_STANCE_PERMISSION_SHIFT;
    VectorSet(ps->mins,-15,-15,-24);VectorSet(ps->maxs,15,15,48);
    ps->cod1EyeHeight=ps->cod1EyeTarget=old==2?11:40;
    if(elapsed>=0){
        ps->cod1EyeStart=m->cmd.serverTime-elapsed;
        ps->cod1EyeDown=1;ps->cod1EyeHeight=25;
    }
    count=0;probes[0]=probes[1]=0;
}
static void check(int old,int want,int denied,int held,int blocked,int elapsed){
    pmove_t m={0};playerState_t ps={0};usercmd_t c={0};
    block=blocked;
    c.serverTime=1050;
    c.wbuttons=WBUTTON_COD1_STANCE|(want==2?WBUTTON_COD1_PRONE:0);
    c.upmove=want==1?-127:0;
    c.cod1StanceTemporary=(byte)held;
    passCmd(&c,&m.cmd);
    setup(&m,&ps,old,denied,elapsed);
    assert(BG_Cod1CheckStance(&m) && ps.eventSequence<=2);
    assert(!ps.eventParms[0] && !ps.eventParms[1]);
    printf("%d %d %d %d %d %d %d %d %d %d %d %d %d %d\n",old,want,denied,held,blocked,elapsed,
        input(&m.cmd),(ps.pm_flags&PMF_COD1_PRONE)?2:!!(ps.pm_flags&PMF_DUCKED),ps.eventSequence,
        kind(ps.events[0]),kind(ps.events[1]),probes[0],probes[1],(int)(m.maxs[2]-m.mins[2]));
}
static void loop(int held){
    playerState_t ps={0};pmove_t m={0};usercmd_t cmd,next;
    command("gocrouch");
    if(held)command("+movedown");
    makeInput(&cmd);passCmd(&cmd,&m.cmd);
    assert(input(&m.cmd)==(32768|(held<<9)));
    setup(&m,&ps,2,0,-1);
    block=2;
    assert(BG_Cod1CheckStance(&m) && count==1);
    assert(ps.eventSequence==!held && input(&m.cmd)==input(&cmd));
    /* Release before the snapshot. The absence of the event on a
     * temporary request must survive the change in physical key state. */
    if(held)command("-movedown");
    playerState_t zero={0};
    send(&ps,&zero);
    makeInput(&cmd);passCmd(&cmd,&next);
    assert(input(&next)==(held?32768:16384));
    /* Same movement command, later substep. Space now available. */
    block=0;m.cmd.serverTime+=50;
    assert(BG_Cod1CheckStance(&m) && count==2 && !(ps.pm_flags&PMF_COD1_PRONE));
    assert((ps.pm_flags&PMF_DUCKED) && ps.eventSequence==!held);
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    usercmd_t a={0},b;
    a.cld=1742;a.wbuttons=255;a.cod1AimValid=1;
    a.cod1WeaponAngles[0]=-6;a.cod1WeaponAngles[1]=38;
    for(int k=0;k<8;k++){
        a.serverTime+=k==4?65536:50;
        if(k==4)a.angles[0]=213;
        a.cod1StanceTemporary=(k/2)&1;
        passCmd(&a,&b);
    }
    #include "cases.inc"
    startInput();
    loop(1);loop(0);
    printf("events %d %d %d writes %d lookups %d\n",EV_COD1_STANCE_STAND,EV_COD1_STANCE_CROUCH,EV_COD1_STANCE_PRONE,writes(),lookups());
    return 0;
}
