/* 4E060 uses the same planned-stack operation for states 7..11. DF20
 * scans the entire tail before DF80 removes anything. Zero entries in
 * both five-element tables are values, not terminators. Slot 0 is skipped.
 * Only the state controller owns the separate current stack and callbacks. */
static int Cod1ActorPlanPush(cod1ActorCriticalState_t *s,int requested){
    static const unsigned char deny[5][5]={
        {9,11,0,0,0},{11,0,0,0,0},{0,0,0,0,0},{7,11,0,0,0},{9,0,0,0,0}
    };
    static const unsigned char prune[5][5]={
        {7,8,0,0,0},{8,0,0,0,0},{7,8,9,10,11},{7,8,9,10,11},{7,8,9,10,11}
    };
    cod1ActorCriticalState_t staged;
    int i,j,first=-1;
    if(requested<7||requested>11||!Cod1ActorCriticalStackValid(s))return COD1_CRITICAL_HELD;
    for(i=1;i<=s->top;i++){
        const int row=s->stack[i];
        for(j=0;j<5;j++)if(row==deny[requested-7][j])return 0;
        if(first<0)for(j=0;j<5;j++)if(row==prune[requested-7][j]){first=i;break;}
    }
    staged=*s;
    while(first>=0 && staged.top>=first){
        if(!Cod1ActorCriticalAppend(&staged,3,0))return COD1_CRITICAL_HELD;
        --staged.top;
    }
    if(staged.top>=COD1_CRITICAL_STACK_CAPACITY-1 ||
       !Cod1ActorCriticalAppend(&staged,2,requested))return COD1_CRITICAL_HELD;
    staged.stack[++staged.top]=requested;
    *s=staged;
    return 1;
}
static int Cod1ActorCriticalPushState(cod1ActorCriticalState_t*s){
    return Cod1ActorPlanPush(s,COD1_CRITICAL_STATE);
}
