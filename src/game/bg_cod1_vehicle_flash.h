/* The event is stationary. Eight existing, full precision snapshot vectors
 * carry two independent tag matrices. clientNum is only eight bits. */
#ifndef BG_COD1_VEHICLE_FLASH_H
#define BG_COD1_VEHICLE_FLASH_H
#include "bg_cod1_vehicle_ordnance.h"
#include <math.h>

static int C1VO14_FlashValid(const C1VFire14Muzzle *m){
    int i,j,k;
    const float (*a)[3]=m->axis;
    for(i=0;i<3;i++){
        if(!isfinite(m->origin[i]))return 0;
        for(j=i;j<3;j++){
            double dot=0;
            for(k=0;k<3;k++)dot+=(double)a[i][k]*a[j][k];
            if(!(fabs(dot-(i==j))<=.001))return 0;
        }
    }
    return fabs((double)a[0][0]*((double)a[1][1]*a[2][2]-(double)a[1][2]*a[2][1])
               +(double)a[0][1]*((double)a[1][2]*a[2][0]-(double)a[1][0]*a[2][2])
               +(double)a[0][2]*((double)a[1][0]*a[2][1]-(double)a[1][1]*a[2][0])-1.)<=.001;
}
static int C1VO14_WriteFlash(entityState_t *s,int owner,int item,int event,
                            const C1VFire14Muzzle *m,int count){
    int word=C1VO14_Word(item,event);
    if(!s||!m||!word||!event||owner<=0||owner>=ENTITYNUM_WORLD||s->number<=0||
       s->number>=ENTITYNUM_WORLD||s->number==owner||count!=(event==0x9f?1:2)||
       !C1VO14_FlashValid(m)||(count==2&&!C1VO14_FlashValid(m+1)))return 0;
    s->eType=ET_EVENTS+EV_FIRE_WEAPON;
    s->otherEntityNum=owner;s->eventParm=item;s->time2=word;s->weapon=WP_NONE;
    s->pos.trType=s->apos.trType=TR_STATIONARY;
    VectorCopy(m[0].origin,s->pos.trBase);
    VectorCopy(m[0].axis[0],s->origin);VectorCopy(m[0].axis[1],s->origin2);
    VectorCopy(m[0].axis[2],s->angles);
    if(count==2){
        VectorCopy(m[1].origin,s->apos.trBase);
        VectorCopy(m[1].axis[0],s->angles2);VectorCopy(m[1].axis[1],s->pos.trDelta);
        VectorCopy(m[1].axis[2],s->apos.trDelta);
    }else{
        VectorClear(s->apos.trBase);VectorClear(s->angles2);
        VectorClear(s->pos.trDelta);VectorClear(s->apos.trDelta);
    }
    return 1;
}
static int C1VO14_ReadFlash(const entityState_t *s,C1VFire14Muzzle m[2]){
    C1VFire14Muzzle copy[2]={0};
    int event,item,count;
    if(!s||!m||s->eType!=ET_EVENTS+EV_FIRE_WEAPON||s->weapon!=WP_NONE||
       s->number<=0||s->number>=ENTITYNUM_WORLD||s->otherEntityNum<=0||
       s->otherEntityNum>=ENTITYNUM_WORLD||s->otherEntityNum==s->number||
       s->pos.trType!=TR_STATIONARY||s->apos.trType!=TR_STATIONARY)return 0;
    event=((unsigned)s->time2>>8)&255;
    item=C1VO14_Item(s->time2,event);
    if(!event||!item||s->eventParm!=item)return 0;
    count=event==0x9f?1:2;
    VectorCopy(s->pos.trBase,copy[0].origin);
    VectorCopy(s->origin,copy[0].axis[0]);VectorCopy(s->origin2,copy[0].axis[1]);
    VectorCopy(s->angles,copy[0].axis[2]);
    if(count==2){
        VectorCopy(s->apos.trBase,copy[1].origin);
        VectorCopy(s->angles2,copy[1].axis[0]);VectorCopy(s->pos.trDelta,copy[1].axis[1]);
        VectorCopy(s->apos.trDelta,copy[1].axis[2]);
    }
    if(!C1VO14_FlashValid(copy)||(count==2&&!C1VO14_FlashValid(copy+1)))return 0;
    m[0]=copy[0];m[1]=copy[1];
    return count;
}
#endif
