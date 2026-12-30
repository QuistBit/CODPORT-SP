/* Only a local playerstate event owns the input correction. Entity
 * presentation can replay the same event, including for other clients. */
static void CG_Cod1StanceEvent(centity_t *cent,int event) {
    char temp[32];
    if(cent!=&cg.predictedPlayerEntity)return;
    trap_Cvar_VariableStringBuffer("cl_stanceTemp",temp,sizeof(temp));
    if(atoi(temp))return;
    trap_Cvar_Set("cl_stance",event==EV_COD1_STANCE_PRONE?"2":event==EV_COD1_STANCE_CROUCH?"1":"0");
}
