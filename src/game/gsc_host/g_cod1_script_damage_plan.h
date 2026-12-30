/* Internal calculation only. Callers must supply the actual GAME receiver,
 * loaded table, current lease and queue. No mutation, callback, or permission
 * to accept a script call. 32F50 / 18800 / 4E7F0 / 4E860 / 4E950. */
#ifndef C1_SCRIPT_DAMAGE_PLAN_H
#define C1_SCRIPT_DAMAGE_PLAN_H
#include "g_cod1_actor_critical_core.h"
#include <math.h>
#include <stdint.h>
#include <string.h>
enum { SD_ACTOR=1,SD_PLAYER,SD_ENTITY };
typedef struct {
    int32_t amount,take,after;
    int prevented,hasDirection,hasActorVector;
    float request[3],direction[3];
} C1ScriptDamage;
/* A lethal hit during protected animation may only reduce health to one.
 * Pin that hit on its Actor allocation, including a hit with zero take.
 * Later impacts cannot redirect the already pending death. */
static void SDDeferImpact(const C1ScriptDamage *p,int32_t *pending,int *valid,float saved[3]){
    if(!p->prevented||*pending)return;
    *pending=1;
    *valid=p->hasDirection||p->hasActorVector;
    if(*valid)memcpy(saved,p->direction,sizeof(p->direction));
}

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
/* Common 18800 and 4E7F0 integer commit plan. Caller has validated the
 * receiver, stack, coefficient and direction independently. */
static int SDTake(int kind,int32_t health,int allowDeath,float coefficient,
                  const cod1ActorCriticalState_t *q,C1ScriptDamage p,C1ScriptDamage *out){
    int i;double scaled;
    scaled=kind==SD_ACTOR?(double)p.amount*coefficient:(double)p.amount;
    if(scaled< -2147483648.0||scaled>=2147483648.0)return 0;
    p.take=scaled<1?1:(int32_t)scaled;
    if(kind==SD_ACTOR&&p.take>=health&&!allowDeath){
        for(i=0;i<=q->top;i++)if(q->stack[i]==9||q->stack[i]==11){
            /* A nonpositive protected receiver needs signed delivery,
             * outside the admitted positive event transport. */
            if(health<=0)return 0;
            p.prevented=1;p.take=health-1;break;
        }
    }
    if(health<INT32_MIN+p.take)return 0;
    p.after=health-p.take;
    *out=p;
    return 1;
}
/* 48BD0 passes a shot vector directly. Normalize once in 18800. The
 * helmet substitution is driven by the entity state at +10. */
static int SDBulletPlan(int32_t amount,const float vector[3],unsigned flags,unsigned location,
                        const float *table,unsigned count,int32_t health,int allowDeath,
                        const cod1ActorCriticalState_t*q,C1ScriptDamage*out,unsigned*resolved){
    C1ScriptDamage p={0};
    int i;
    if(!vector||!table||!out||!resolved||amount<=0||!SDQueueValid(q))return 0;
    /* A live physical hit can reach the active death handler again. */
    if(health<=0&&q->stack[q->top]!=6)return 0;
    if(location==1&&(flags&0x2000u))location=2;
    if(location>=count||!isfinite(table[location])||table[location]<0)return 0;
    p.amount=amount;
    for(i=0;i<3;i++)p.request[i]=p.direction[i]=vector[i];
    if(SDNormalize(p.direction)!=1)return 0;
    p.hasDirection=1;
    if(!SDTake(SD_ACTOR,health,allowDeath,table[location],q,p,out))return 0;
    *resolved=location;
    return 1;
}
/* 191EB passes the converted signed amount and a non-null vector even
 * at zero distance. E2E1 writes three zeroes on zero length. 18AAE applies
 * the minimum after the location scale, before the death protection check. */
static int SDAreaPlan(int32_t amount,const float vector[3],float coefficient,
                      int32_t health,int allowDeath,const cod1ActorCriticalState_t*q,C1ScriptDamage*out){
    C1ScriptDamage p={0};
    int i,valid;
    if(!vector||!out||!SDQueueValid(q)||(health<=0&&q->stack[q->top]!=6)||
       !isfinite(coefficient)||coefficient<0)return 0;
    p.amount=amount;p.hasDirection=1;
    for(i=0;i<3;i++)p.request[i]=p.direction[i]=vector[i];
    valid=SDNormalize(p.direction);
    if(valid<0)return 0;
    if(!valid)for(i=0;i<3;i++)p.direction[i]=0;
    return SDTake(SD_ACTOR,health,allowDeath,coefficient,q,p,out);
}
/* Prequalified, damageable receivers without protection. Client origin is
 * the player state origin. Pass the original source point, never a direction. */
static int SDPlan(int kind,float amount,const float origin[3],const float point[3],
                  int32_t health,int allowDeath,float coefficient,
                  const cod1ActorCriticalState_t *q,C1ScriptDamage *out){
    C1ScriptDamage p={0};
    int i;
    if(!origin||!point||!out||kind<SD_ACTOR||kind>SD_ENTITY||(health<=0&&kind!=SD_ACTOR)||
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
    return SDTake(kind,health,allowDeath,coefficient,q,p,out);
}
/* GAME_RUN_FRAME -> resumed VM -> native origin -> DoDamage. For the
 * x86 guest call layout with entry ESP = 4 mod 16, the Actor input at
 * entry-380 overlaps the saves of the typed VM vector allocation. Its
 * first words are the block order and byte count. The signed conversion
 * at 84140 spills its nearest-even residual over the third word, except
 * for a rounded zero (the VM slot remains unknown in that case).
 *
 * Model this layout with values, never host stack bytes. This is data for
 * Actor+224 only. The entity at +168/+228 still received a NULL vector. */
static void SDInlineOrigin(C1ScriptDamage *p,int direct,float amount,
                           const float origin[3],const float point[3]){
    enum { unitBytes=8,vectorBytes=sizeof(uint16_t)+3*sizeof(float) };
    uint32_t words[3]={0,vectorBytes,0};
    int64_t nearest;
    double delta;
    float residual;
    if(!p||direct!=1||!origin||!point||p->take<=0||p->hasDirection||p->hasActorVector||
       memcmp(origin,point,3*sizeof(float))||!isfinite(amount)||
       amount< -2147483648.0||amount>=2147483648.0||(int32_t)amount!=p->amount)return;
    nearest=p->amount;
    delta=(double)amount-nearest;
    if(delta>0.5||(delta==0.5&&(nearest&1)))++nearest;
    if(delta< -0.5||(delta== -0.5&&(nearest&1)))--nearest;
    if(!nearest)return;
    residual=(float)((double)amount-nearest);
    while((unitBytes<<words[0])<vectorBytes)++words[0];
    memcpy(words+2,&residual,sizeof(residual));
    memcpy(p->direction,words,sizeof(words));
    p->hasActorVector=1;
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
    int result;
    if(!out||!SDQueueValid(input)||active<1||active>11||actualTop<0||
       actualTop>=COD1_CRITICAL_STACK_CAPACITY||(killed!=0&&killed!=1))return SD_INVALID;
    if(killed){
        if(active==6)return SD_NO_CHANGE;
        if(actualTop)return SD_EXIT_REQUIRED;
        q=*input;
        q.command_count=0;q.top=0;q.stack[0]=6;
        if(!Cod1ActorCriticalAppend(&q,1,6))return SD_INVALID;
    }else{
        q=*input;
        result=Cod1ActorPlanPush(&q,7);
        if(result<=0)return result<0?SD_INVALID:SD_NO_CHANGE;
    }
    *out=q;
    return SD_PENDING;
}
#endif
