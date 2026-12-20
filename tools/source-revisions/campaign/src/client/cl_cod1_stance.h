/* Permanent stance is shared with CGAME through the engine Cvar service.
 * Physical holds override it and survive corrections without overwriting it. */
#include "../game/bg_cod1_stance.h"
static cvar_t *cod1Stance;
static kbutton_t cod1ProneKey,cod1CrouchKey;
static int cod1LastSpawn=-1,cod1LastTime=-1;
static int CL_Cod1HeldStance(void) {
    return cod1ProneKey.active?2:(cod1CrouchKey.active || kb[KB_DOWN].active)?1:0;
}
static void CL_Cod1UpdateTemp(void) {
    Cvar_Set("cl_stanceTemp",CL_Cod1HeldStance()?"1":"0");
}
static void CL_Cod1ClearHolds(void) {
    memset(&cod1ProneKey,0,sizeof(cod1ProneKey));
    memset(&cod1CrouchKey,0,sizeof(cod1CrouchKey));
    if(cod1Stance)CL_Cod1UpdateTemp();
}
static void CL_Cod1StanceReset(void) {
    int spawn;
    if(!cl.snap.valid)return;
    spawn=cl.snap.ps.persistant[PERS_SPAWN_COUNT];
    if(cod1LastSpawn>=0 && (cod1LastSpawn!=spawn || cl.snap.serverTime<cod1LastTime)) {
        Cvar_Set("cl_stance","0");
        CL_Cod1ClearHolds();
    }
    cod1LastSpawn=spawn;
    cod1LastTime=cl.snap.serverTime;
}
static void CL_Cod1SetStance(int n) {
    if(!CL_Cod1HeldStance() && n>=0 && n<=2)Cvar_Set("cl_stance",n==2?"2":n?"1":"0");
}
static void IN_Cod1Prone(void){CL_Cod1StanceReset();CL_Cod1SetStance(2);}
static void IN_Cod1Crouch(void){CL_Cod1StanceReset();CL_Cod1SetStance(1);}
static void IN_Cod1Stand(void){CL_Cod1StanceReset();CL_Cod1SetStance(0);}
static void IN_Cod1ToggleProne(void){CL_Cod1StanceReset();CL_Cod1SetStance(cod1Stance->integer==2?0:2);}
static void IN_Cod1ToggleCrouch(void){CL_Cod1StanceReset();CL_Cod1SetStance(cod1Stance->integer==1?0:1);}
static void IN_Cod1ProneDown(void){CL_Cod1StanceReset();IN_KeyDown(&cod1ProneKey);CL_Cod1UpdateTemp();}
static void IN_Cod1ProneUp(void){IN_KeyUp(&cod1ProneKey);CL_Cod1UpdateTemp();}
static void IN_Cod1CrouchDown(void){CL_Cod1StanceReset();IN_KeyDown(&cod1CrouchKey);CL_Cod1UpdateTemp();}
static void IN_Cod1CrouchUp(void){IN_KeyUp(&cod1CrouchKey);CL_Cod1UpdateTemp();}
static void IN_Cod1DownDown(void){CL_Cod1StanceReset();IN_DownDown();CL_Cod1UpdateTemp();}
static void IN_Cod1DownUp(void){IN_DownUp();CL_Cod1UpdateTemp();}
static void IN_Cod1LowerStance(void){CL_Cod1StanceReset();if(cod1Stance->integer<2)CL_Cod1SetStance(cod1Stance->integer+1);}
static void IN_Cod1RaiseStance(void){CL_Cod1StanceReset();if(cod1Stance->integer>0)CL_Cod1SetStance(cod1Stance->integer-1);}
static void IN_Cod1MoveUp(void) {
    CL_Cod1StanceReset();
    if(CL_Cod1HeldStance())return;
    if(cod1Stance->integer>0)IN_Cod1RaiseStance();
    else IN_UpDown();
}
static void IN_Cod1StandDown(void) {
    int low;
    CL_Cod1StanceReset();
    if(CL_Cod1HeldStance())return;
    low=cod1Stance->integer || (cl.snap.ps.pm_flags&(PMF_DUCKED|PMF_COD1_PRONE));
    IN_Cod1Stand();
    if(!low)IN_UpDown();
}
static void IN_Cod1StandUp(void){IN_UpUp();}
static void CL_Cod1StanceMove(usercmd_t *cmd) {
    int held=CL_Cod1HeldStance();
    int target=held?held:cod1Stance->integer;
    cmd->cod1StanceTemporary=(byte)(held!=0);
    /* Joystick input is still carried by the legacy axis. A released
     * down key can leave a partial axis sample, not a held stance. */
    if(!held && cl.joystickAxis[AXIS_UP]<0 && cmd->upmove<0)target=1;
    if(!held && cl.joystickAxis[AXIS_UP]>0 && cmd->upmove>0){CL_Cod1SetStance(0);target=0;}
    /* Permission selection belongs to movement on the current PS. */
    cmd->wbuttons&=~WBUTTON_COD1_PRONE;
    cmd->wbuttons|=WBUTTON_COD1_STANCE;
    if(target==2){cmd->wbuttons|=WBUTTON_COD1_PRONE;cmd->upmove=0;}
    else if(target==1)cmd->upmove=-127;
    else if(cmd->upmove<0)cmd->upmove=0;
}
static void CL_Cod1StanceCommands(void){
 cod1Stance=Cvar_Get("cl_stance","0",CVAR_TEMP);
 Cvar_Get("cl_stanceTemp","0",CVAR_TEMP);
 CL_Cod1UpdateTemp();
 Cmd_AddCommand("lowerstance",IN_Cod1LowerStance);
 Cmd_AddCommand("raisestance",IN_Cod1RaiseStance);
 Cmd_AddCommand("goprone",IN_Cod1Prone);Cmd_AddCommand("gocrouch",IN_Cod1Crouch);Cmd_AddCommand("gostand",IN_Cod1Stand);
 Cmd_AddCommand("toggleprone",IN_Cod1ToggleProne);Cmd_AddCommand("togglecrouch",IN_Cod1ToggleCrouch);
 Cmd_AddCommand("+prone",IN_Cod1ProneDown);Cmd_AddCommand("-prone",IN_Cod1ProneUp);
 Cmd_AddCommand("+crouch",IN_Cod1CrouchDown);Cmd_AddCommand("-crouch",IN_Cod1CrouchUp);
 Cmd_AddCommand("+gostand",IN_Cod1StandDown);Cmd_AddCommand("-gostand",IN_Cod1StandUp);
 Cmd_AddCommand("+gocrouch",IN_Cod1CrouchDown);Cmd_AddCommand("-gocrouch",IN_Cod1CrouchUp);
}
