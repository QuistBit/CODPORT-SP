/* Only a hit in the existing plan is callback-free by construction.
 * On a miss Cod1ActorBspCohortCurrent must try the full path in the
 * ordinary caller. Do not refresh or remember a plan while selecting. */
int G_Cod1PostCohortReaders(GscMapExecutionCertificate actors,GscMapExecutionCertificate nodes,
    int (*actorProgram)(void*,uint64_t,uint64_t),int (*nodeProgram)(void*,uint64_t,uint64_t)){
    return actors.current==Cod1ActorBspCohortCurrent&&nodes.current==Cod1NodeScriptMapCurrent&&
        actorProgram==Cod1ActorProgramCurrent&&nodeProgram==Cod1ActorProgramCurrent&&
        Cod1CohortHeader(actors.receipt)&&Cod1CohortPlanCurrent(actors.receipt);
}
