/* Internal calculation only. Callers must supply the actual GAME receiver,
 * loaded table, current lease and queue. No mutation, callback, or permission
 * to accept a script call. 32F50 / 18800 / 4E7F0 / 4E860 / 4E950. */
#ifndef C1_SCRIPT_DAMAGE_PLAN_H
#define C1_SCRIPT_DAMAGE_PLAN_H
#include "g_cod1_actor_critical_core.h"
#include <math.h>
#include <stdint.h>
enum { SD_ACTOR=1,SD_PLAYER,SD_ENTITY };
typedef struct {
    int32_t amount,take,after;
    int prevented,hasDirection;
    float request[3],direction[3];
} C1ScriptDamage;
static int SDQueueValid(const cod1ActorCriticalState_t *q){
    int i;
    if(!Cod1ActorCriticalStackValid(q)||q->top<0||q->command_count<0||
       q->command_count>COD1_CRITICAL_COMMAND_CAPACITY)return 0;
    for(i=0;i<=q->top;i++)if(q->stack[i]<=0||q->stack[i]>11)return 0;
    for(i=0;i<q->command_count;i++){
        int op=q->commands[i].operation,state=q->commands[i].state;
        if(op<1||op>3||state<0||state>11||((op==3)!=(state==0)))return 0;
    }
    return 1;
}
static int SDNormalize(float v[3]){
    double x=v[0],y=v[1],z=v[2],sum=x*x+y*y+z*z;
    float length,factor;int i;
    if(!isfinite(sum)||sum>3.4028234663852886e38)return -1;
    length=(float)sqrt((double)(float)sum);
    if(!length)return 0;
    factor=(float)(1.0/length);
    for(i=0;i<3;i++)v[i]=(float)((double)v[i]*factor);
    return 1;
}
/* Prequalified, damageable receivers without protection. Client origin is
 * the player state origin. Pass the original source point, never a direction. */
static int SDPlan(int kind,float amount,const float origin[3],const float point[3],
                  int32_t health,int allowDeath,float coefficient,
                  const cod1ActorCriticalState_t *q,C1ScriptDamage *out){
    C1ScriptDamage p={0};
    int i;double scaled;
    if(!origin||!point||!out||kind<SD_ACTOR||kind>SD_ENTITY||health<=0||
       !isfinite(amount)||amount< -2147483648.0||amount>=2147483648.0)return 0;
    if(kind==SD_ACTOR){
        if(!SDQueueValid(q)||!isfinite(coefficient)||coefficient<0)return 0;
    }else if(q)return 0;
    p.amount=(int32_t)amount;
    for(i=0;i<3;i++){
        double d=(double)origin[i]-point[i];
        if(!isfinite(d)||fabs(d)>3.4028234663852886e38)return 0;
        p.request[i]=(float)d;
    }
    p.hasDirection=SDNormalize(p.request);
    if(p.hasDirection<0)return 0;
    if(p.hasDirection){
        for(i=0;i<3;i++)p.direction[i]=p.request[i];
        if(SDNormalize(p.direction)!=1)return 0;
    }
    scaled=kind==SD_ACTOR?(double)p.amount*coefficient:(double)p.amount;
    if(scaled< -2147483648.0||scaled>=2147483648.0)return 0;
    p.take=scaled<1?1:(int32_t)scaled;
    if(kind==SD_ACTOR&&p.take>=health&&!allowDeath){
        for(i=0;i<=q->top;i++)if(q->stack[i]==9||q->stack[i]==11){
            p.prevented=1;p.take=health-1;break;
        }
    }
    p.after=health-p.take;
    *out=p;
    return 1;
}
/* After the damage notification the receiver and health MUST be read
 * again. The lethal floor is applied only then, before death notification. */
static int SDDeath(int32_t observed,int32_t *health){
    if(!health)return -1;
    *health=observed< -999?-999:observed;
    return observed<=0;
}
enum { SD_INVALID=-1,SD_NO_CHANGE,SD_PENDING,SD_EXIT_REQUIRED };
/* Pure queue projection at entry to the state operation, after native
 * callbacks. A real exit is mandatory above base on death. No exit is
 * simulated here. Zero direction never authorizes reading actor scratch. */
static int SDQueuePlan(const cod1ActorCriticalState_t *input,int killed,int active,
                       int actualTop,cod1ActorCriticalState_t *out){
    cod1ActorCriticalState_t q;
    int i;
    if(!out||!SDQueueValid(input)||active<1||active>11||actualTop<0||
       actualTop>=COD1_CRITICAL_STACK_CAPACITY||(killed!=0&&killed!=1))return SD_INVALID;
    if(killed){
        if(active==6)return SD_NO_CHANGE;
        if(actualTop)return SD_EXIT_REQUIRED;
        q=*input;
        q.command_count=0;q.top=0;q.stack[0]=6;
        if(!Cod1ActorCriticalAppend(&q,1,6))return SD_INVALID;
    }else{
        /* Admission starts above base, unlike 4E7F0. Pruning applies to
         * the first 7 or 8 and everything above it, before the push. */
        for(i=1;i<=input->top;i++)if(input->stack[i]==9||input->stack[i]==11)return SD_NO_CHANGE;
        q=*input;
        for(i=1;i<=q.top;i++)if(q.stack[i]==7||q.stack[i]==8)break;
        while(q.top>=i){
            if(!Cod1ActorCriticalAppend(&q,3,0))return SD_INVALID;
            --q.top;
        }
        if(q.top+1>=COD1_CRITICAL_STACK_CAPACITY||!Cod1ActorCriticalAppend(&q,2,7))return SD_INVALID;
        q.stack[++q.top]=7;
    }
    *out=q;
    return SD_PENDING;
}
#endif
