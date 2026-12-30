#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g_cod1_actor_critical_core.h"
#include "g_cod1_actor_scripted_queue_core.h"
#include "g_cod1_actor_traverse_core.h"
#include "gsc_host/g_cod1_script_damage_plan.h"
typedef struct {
    int state,accepted;
    cod1ActorCriticalState_t before,after;
} Sample;
int main(void){
    Sample test;
    int seen[5]={0},blocked[5]={0},callers[5]={0};
    int i,k;
    FILE*f=fopen("states.bin","rb");
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);
    assert(sizeof(test)==288 && f);
    while(fread(&test,sizeof(test),1,f)==1){
        cod1ActorCriticalState_t q=test.before;
        int n=test.state,accepted;
        assert(n>=7 && n<=11);
        ++seen[n-7];
        accepted=Cod1ActorPlanPush(&q,n);
        assert(accepted==test.accepted && !memcmp(&q,&test.after,sizeof(q)));
        if(!accepted)++blocked[n-7];
        q=test.before;
        switch(n){
        case 7:
            if(!SDQueueValid(&test.before))continue;
            accepted=SDQueuePlan(&test.before,0,4,0,&q);
            break;
        case 8:accepted=Cod1ActorCriticalPushState(&q);break;
        case 9:accepted=Cod1ActorScriptedQueuePush(&q);break;
        case 10:continue;
        case 11:accepted=C1TraversePush(&q);break;
        default:abort();
        }
        assert(accepted==test.accepted && !memcmp(&q,&test.after,sizeof(q)));
        ++callers[n-7];
    }
    assert(feof(f));fclose(f);
    for(i=0;i<5;i++){
        assert(seen[i]==1630);
        printf("queue %d %d %d %d\n",7+i,seen[i],blocked[i],callers[i]);
    }
    for(i=0;i<7;i++)for(k=0;k<4;k++){
        cod1ActorCriticalState_t original={0},q;
        int requested=7+i;
        original.stack[0]=4;
        if(k==0)original.top=6;
        if(k==1)original.top=-2;
        if(k==2)original.command_count=13;
        if(k==3){original.top=5;for(int j=1;j<=5;j++)original.stack[j]=1;}
        q=original;
        assert(Cod1ActorPlanPush(&q,requested)==COD1_CRITICAL_HELD && !memcmp(&q,&original,sizeof(q)));
    }
    puts("PASS 8150 + 28");
    return 0;
}
