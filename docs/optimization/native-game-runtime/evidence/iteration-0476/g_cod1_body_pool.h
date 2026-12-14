/* Body row selection for a stable, prevalidated pool. The input positions
 * are current world positions of each entity, independent of trajectory.
 * A choice contains identities only. It never frees a slot or a tree. */
#ifndef G_COD1_BODY_POOL_H
#define G_COD1_BODY_POOL_H
#include <float.h>
typedef struct {
    GscEntityRef entity;
    uint64_t tree;
    float position[3];
} C1BodyEntry;
typedef struct {
    unsigned index;
    uint64_t bankTree,incomingTree;
    GscEntityRef incoming,previous;
} C1BodyChoice;
static int C1BodyDistance(const float *player,const float *pos,float *out){
    float x=(float)((double)player[0]-pos[0]);
    float y=(float)((double)player[1]-pos[1]);
    float z=(float)((double)player[2]-pos[2]);
    float d=(float)(((double)z*z+(double)y*y)+(double)x*x);
    if(!(d>=0 && d<=FLT_MAX))return 0;
    *out=d;
    return 1;
}
static int C1BodyChoose(const C1BodyEntry *rows,unsigned cap,const float *player,
                        GscEntityRef incoming,uint64_t tree,C1BodyChoice *out){
    unsigned i,index=0;
    float best=-1.0f;
    if(!rows||!player||!out||!cap||cap>64||!incoming.epoch||!incoming.generation||
       incoming.slot>=ENTITYNUM_WORLD||!tree)return 0;
    for(i=0;i<cap;i++){
        float distance;
        const C1BodyEntry *row=&rows[i];
        if(!row->tree||row->tree==tree)return 0;
        if(!row->entity.epoch){
            if(row->entity.generation||row->entity.slot)return 0;
            index=i;break;
        }
        if(row->entity.epoch!=incoming.epoch||!row->entity.generation||
           row->entity.slot>=ENTITYNUM_WORLD||row->entity.slot==incoming.slot||
           !C1BodyDistance(player,row->position,&distance))return 0;
        if(distance>best){best=distance;index=i;}
    }
    out->incoming=incoming;out->incomingTree=tree;
    out->index=index;out->previous=rows[index].entity;out->bankTree=rows[index].tree;
    return 1;
}
/* After external retirement, reject replacement rows, reallocated entities
 * and changed trees. Passing this check does not authenticate a prior free,
 * the global table revision, asset references or the transfer phase. */
static int C1BodyChoiceMatchesVacancy(const C1BodyChoice *p,const C1BodyEntry *rows,
                                     unsigned cap,GscEntityRef current,uint64_t tree){
    const C1BodyEntry *r;
    if(!p||!rows||cap>64||p->index>=cap||!current.epoch||!current.generation||
       !ActorRefEqual(&p->incoming,&current)||!tree||tree!=p->incomingTree)return 0;
    r=rows+p->index;
    return r->tree && p->bankTree==r->tree && !r->entity.epoch &&
           !r->entity.generation && !r->entity.slot;
}
#endif
