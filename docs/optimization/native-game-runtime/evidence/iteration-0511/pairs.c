#include <assert.h>
#include <stdio.h>
#include "bg_cod1_drop_queue.h"
#include "old.inc"
typedef struct {
    unsigned eye[3],one[3],two[3],rest[3];
    int opening,stale,original,early,entity,stamp,handler,clear;
} Result;
static const Result rows[]={
#include "queue.inc"
};
int main(void){
    int wrong=0,k;
    for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
        const Result*r=rows+k;
        c1dqEntry bank[32]={0};
        oldqEntry old[32]={0};
        float eye[3];
        c1dqPlan plan={0};
        oldqPlan other={0};
        memcpy(eye,r->eye,12);
        for(int i=0;i<32;i++){
            bank[i].entity=i==r->opening?0:150+i;
            bank[i].inuse=i!=r->stale;
            memcpy(bank[i].origin,i==0?r->one:i==1?r->two:r->rest,12);
        }
        assert(sizeof(old)==sizeof(bank));
        memcpy(old,bank,sizeof(bank));
        assert(OldPlan(old,eye,17050,&other));
        assert(other.slot==(unsigned)r->early);
        wrong+=other.slot!=(unsigned)r->original;
        assert(C1DQ_Plan(bank,eye,17050,&plan));
        assert(plan.slot==(unsigned)r->original&&plan.clearStale==r->clear);
        assert(plan.evictEntity==(unsigned)r->entity&&plan.nextThink==r->stamp);
        assert((plan.evictEntity?9:0)==r->handler);
        assert(!memcmp(old,bank,sizeof(bank)));
    }
    assert(k==163&&wrong==50);
    printf("PASS %d queue decisions, %d old mismatches\n",k,wrong);
    return 0;
}
