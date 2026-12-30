#if defined(GAMEDLL) && defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static int cod1BoundRunning,cod1BoundNested;
#include "bg_cod1_link_move.h"
extern int G_Cod1LinkCommand(pmove_t *);

/* Use the existing post-timer consumer. No replay through ordinary
 * movement is legal after a rejected or partially completed command. */
static int PM_Cod1AfterTimer(pmove_t *m,const pml_t *slice,int requested){
    (void)requested;
    if(pm!=m || slice!=&pml)return 0;
    PM_Weapon();
    return 1;
}
int PM_Cod1BoundRun(pmove_t *move,int (*current)(void *),void *owner){
    cod1ProneOrientation_t pose={0};
    cod1LinkProfile_t profile={&pose,85,1,1,0,0,PM_Cod1AfterTimer,current,owner};
    /* No implicit permissions. This isolated proposal does not activate
     * contacts, lean inputs or historical prone-angle traces. */
    if(!cod1BoundRunning || !move || !move->ps || !current || !owner ||
       (move->cmd.wbuttons&(WBUTTON_LEANLEFT|WBUTTON_LEANRIGHT)) ||
       move->ps->leanf!=0 || (move->ps->pm_flags&PMF_COD1_PRONE) ||
       move->ps->mins[2]!=-24 || move->ps->standViewHeight!=36 ||
       move->ps->crouchViewHeight!=16 || !isfinite(move->ps->cod1EyeHeight))
        return C1LC_UNAVAILABLE;
    pm=move;
    return PM_Cod1LinkCommand(move,&profile);
}
#endif
