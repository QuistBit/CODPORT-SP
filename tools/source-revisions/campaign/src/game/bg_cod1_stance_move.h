/* Included only by bg_pmove.c and headless tests. */
/* Different event IDs are necessary: prediction reconciliation compares
 * event IDs and can replace a correction in the same sequence slot. */
static void BG_Cod1StanceEvent(pmove_t *m,int stance) {
    int event=stance==2?EV_COD1_STANCE_PRONE:(stance?EV_COD1_STANCE_CROUCH:EV_COD1_STANCE_STAND);
    BG_AddPredictableEventToPlayerstate(event,0,m->ps);
}
static void BG_Cod1StanceCorrection(pmove_t *m,int stance) {
    m->cmd.wbuttons&=~WBUTTON_COD1_PRONE;
    if(stance==2){m->cmd.wbuttons|=WBUTTON_COD1_PRONE;m->cmd.upmove=0;}
    else if(stance==1)m->cmd.upmove=-127;
    else if(m->cmd.upmove<0)m->cmd.upmove=0;
    BG_Cod1StanceEvent(m,stance);
}
static int BG_Cod1OrdinaryRequest(pmove_t *m,int old,int want) {
    int next=BG_Cod1PermittedStance((unsigned)m->ps->stats[STAT_COD1_MODE]>>COD1_STANCE_PERMISSION_SHIFT,old,want);
    if(next>=0 && next!=want)BG_Cod1StanceCorrection(m,next);
    return next;
}
/* Ordinary rise tests the standing volume first, then crouch only if
 * rising from prone. A collision rejection reports the old stance but
 * leaves the permission-adjusted command intact for the next substep. */
static qboolean BG_Cod1Fits(pmove_t *m,float top) {
    trace_t tr;
    vec3_t hi;
    VectorCopy(m->maxs,hi);
    hi[2]=top;
    m->trace(&tr,m->ps->origin,m->mins,hi,m->ps->origin,m->ps->clientNum,m->tracemask);
    return !tr.allsolid;
}

/* Same stock profile as PM_CheckDuck. Use the eye state at entry,
 * before the caller advances it. The midpoint still uses the tall box. */
static int BG_Cod1ProneTop(const playerState_t *ps,int now) {
    cod1PostureState_t eye={0};
    cod1PostureInput_t in={0};
    if(ps->cod1EyeHeight==11)return 30;
    if(!ps->cod1EyeStart)return 50;
    eye.target=ps->cod1EyeTarget;
    eye.down=ps->cod1EyeDown;
    in.prone_time=in.rise_time=400;
    return (double)now-ps->cod1EyeStart>CP_Duration(&eye,&in)/2?30:50;
}
static qboolean BG_Cod1CheckStance(pmove_t*m){
 playerState_t*s=m->ps;int old,want;float feet;const float height[3]={s->maxs[2]-s->mins[2],50,30};static const int eyes[3]={60,40,11};
 if(!(m->cmd.wbuttons&WBUTTON_COD1_STANCE) && !(s->pm_flags&PMF_COD1_PRONE))return qfalse;
 if(s->pm_type!=PM_NORMAL || (s->eFlags&EF_MG42_ACTIVE)){s->pm_flags&=~PMF_COD1_PRONE;return qfalse;}
 VectorCopy(s->mins,m->mins);VectorCopy(s->maxs,m->maxs);feet=m->mins[2];
 /* Original CoD1 default horizontal bounds: -15 .. +15.
  * Keep the RTCW vertical origin convention (feet offset) unchanged. */
 m->mins[0]=m->mins[1]=-15.0f;
 m->maxs[0]=m->maxs[1]=15.0f;
 old=(s->pm_flags&PMF_COD1_PRONE)?2:((s->pm_flags&PMF_DUCKED)?1:0);
 want=(m->cmd.wbuttons&WBUTTON_COD1_PRONE)?2:(m->cmd.upmove<0?1:0);
 if((m->cmd.buttons&BUTTON_TALK) || (s->pm_flags&PMF_IGNORE_INPUT) || !(m->cmd.wbuttons&WBUTTON_COD1_STANCE))want=old;
 /* Apply the same ordinary permission arbitration in GAME and prediction.
  * The original reports an impossible three-way ban when movement consumes it,
  * not while sequential script setters are still running. */
 if(!(s->pm_flags&PMF_IGNORE_INPUT) && !(m->cmd.buttons&BUTTON_TALK) && (m->cmd.wbuttons&WBUTTON_COD1_STANCE))
  want=BG_Cod1OrdinaryRequest(m,old,want);
 if(want<0){Com_Error(ERR_DROP,"All stances disallowed for player");return qfalse;}
 /* Swimming/ladder prone requires its own original transition behavior. */
 if(want==2 && (m->waterlevel>1 || (s->pm_flags&PMF_LADDER)))want=1;
 if(want<old && !BG_Cod1Fits(m,feet+height[want])){
  if(old==2 && want==0 && BG_Cod1Fits(m,feet+height[1]))want=1;
  else {
   want=old;
   if(!m->cmd.cod1StanceTemporary)BG_Cod1StanceEvent(m,old);
  }
 }
 s->pm_flags&=~(PMF_COD1_PRONE|PMF_DUCKED);
 if(want)s->pm_flags|=PMF_DUCKED;
 if(want==2)s->pm_flags|=PMF_COD1_PRONE;
 m->maxs[2]=feet+(want==2?BG_Cod1ProneTop(s,m->cmd.serverTime):height[want]);s->viewheight=(int)feet+eyes[want];
 /* Cannot jump through a ceiling when a requested rise was rejected. */
 if(want && m->cmd.upmove>0)m->cmd.upmove=0;
 return qtrue;
}
