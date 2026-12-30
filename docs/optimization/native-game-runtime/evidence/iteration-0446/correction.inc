/* Different event IDs are necessary: prediction reconciliation compares
 * event IDs and can replace a correction in the same sequence slot. */
static void BG_Cod1StanceCorrection(pmove_t *m,int stance) {
    int event=stance==2?EV_COD1_STANCE_PRONE:(stance?EV_COD1_STANCE_CROUCH:EV_COD1_STANCE_STAND);
    m->cmd.wbuttons&=~WBUTTON_COD1_PRONE;
    if(stance==2){m->cmd.wbuttons|=WBUTTON_COD1_PRONE;m->cmd.upmove=0;}
    else if(stance==1)m->cmd.upmove=-127;
    else if(m->cmd.upmove<0)m->cmd.upmove=0;
    BG_AddPredictableEventToPlayerstate(event,0,m->ps);
}
static int BG_Cod1OrdinaryRequest(pmove_t *m,int old,int want) {
    int next=BG_Cod1PermittedStance((unsigned)m->ps->stats[STAT_COD1_MODE]>>COD1_STANCE_PERMISSION_SHIFT,old,want);
    if(next>=0 && next!=want)BG_Cod1StanceCorrection(m,next);
    return next;
}
