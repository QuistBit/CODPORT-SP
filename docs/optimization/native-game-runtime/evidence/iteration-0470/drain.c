#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include "g_cod1_actor_state_consumer_core.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"%d %s\n",__LINE__,#c);exit(1);}}while(0)
static int number(void){int n=0;CHECK(scanf("%d",&n)==1);return n;}
static int invoke(void *ctx,int phase,int state,int related,int *out){
    int *left=ctx;
    CHECK((*left)-- > 0);
    CHECK(phase==number());CHECK(state==number());CHECK(related==number());
    *out=number();
    return 1;
}
static void fill(int *top,int32_t *dst){
    *top=number()-1;
    CHECK(*top>=0&&*top<COD1_CRITICAL_STACK_CAPACITY);
    for(int i=0;i<=*top;++i)dst[i]=number();
}
int main(void){
    int count=number(),callbacks=0;
    for(int i=0;i<count;++i){
        cod1ActorActualState_t a={0};cod1ActorCriticalState_t q={0};
        int time=number(),remaining;
        a.base_entered_ms=number();
        fill(&a.top,a.stack);fill(&q.top,q.stack);
        q.command_count=number();
        CHECK(q.command_count==1);
        q.commands[0].operation=number();q.commands[0].state=number();
        remaining=number();callbacks+=remaining;
        cod1ActorStateCallbacks_t host={&remaining,invoke};
        CHECK(Cod1ActorStateConsume(&a,&q,time,&host));
        CHECK(!remaining&&!q.command_count&&a.base_entered_ms==number());
        CHECK(a.top==q.top&&a.top+1==number());
        for(int j=0;j<=a.top;++j)CHECK(a.stack[j]==q.stack[j]&&a.stack[j]==number());
    }
    printf("PASS drains=%d callbacks=%d\n",count,callbacks);
    return 0;
}
