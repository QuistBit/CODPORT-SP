/* GAME 3B3A0..3BEF5. A driver sweeps a constant capsule. The six
 * suspension traces and the model's trigger bounds are separate shapes. */
#ifndef BG_COD1_VEHICLE_MOVE14_H
#define BG_COD1_VEHICLE_MOVE14_H
#include "bg_cod1_vehicle_drive14.h"
#include "bg_cod1_actor_slide.h"

typedef struct {
    C1APQuery query;
    void *user;
    int pass;
    uint32_t mask;
    int ground,walking;
    float normal[3];
} C1VD14World;

static int C1VD14_Trace(const C1VD14World *w,const float *s,const float *e,C1APTrace *hit){
    static const float lo[3]={-75,-75,0},hi[3]={75,75,150};
    return C1APVec(s)&&C1APVec(e)&&C1APQueryHull(w->query,w->user,s,e,lo,hi,w->pass,w->mask,hit);
}
static void C1VD14_Clip(float *out,const float *v,const float *n){
    const float x=v[0],y=v[1],z=v[2];
    double dot;
    /* 3B3A0 projects mostly horizontal travel onto walkable ground.
     * On other surfaces the two factors are separately rounded constants. */
    if(n[2]>=0.7f&&(double)z*z<=(double)x*x+(double)y*y){
        out[2]=(float)(-(double)x*n[0]-(double)y*n[1]);
        out[0]=(float)((double)x*n[2]);out[1]=(float)((double)y*n[2]);
        return;
    }
    dot=(double)x*n[0]+(double)y*n[1]+(double)z*n[2];
    dot*=dot<0?1.01f:0.99009901285171508789f;
    out[0]=(float)(x-dot*n[0]);out[1]=(float)(y-dot*n[1]);out[2]=(float)(z-dot*n[2]);
}
/* 3B450 probes all face, edge and corner neighbours in native order.
 * Only the first open probe starts a one-unit downward trace. */
static int C1VD14_Recover(const C1VD14World *w,float p[3],C1APTrace *hit){
    static const signed char offsets[][3]={
        {0,0,1},{-1,0,1},{0,-1,1},{1,0,1},{0,1,1},
        {-1,0,0},{0,-1,0},{1,0,0},{0,1,0},
        {0,0,-1},{-1,0,-1},{0,-1,-1},{1,0,-1},{0,1,-1},
        {-1,-1,1},{1,-1,1},{1,1,1},{-1,1,1},
        {-1,-1,0},{1,-1,0},{1,1,0},{-1,1,0},
        {-1,-1,-1},{1,-1,-1},{1,1,-1},{-1,1,-1}
    };
    float start[3],end[3];
    for(unsigned i=0;i<sizeof(offsets)/sizeof(offsets[0]);i++){
        for(unsigned j=0;j<3;j++)start[j]=p[j]+offsets[i][j];
        if(!C1VD14_Trace(w,start,start,hit))return -1;
        if(hit->startsolid)continue;
        memcpy(end,start,12);end[2]-=1;
        if(!C1VD14_Trace(w,start,end,hit))return -1;
        memcpy(p,hit->end,12);
        return 1;
    }
    return 0;
}
static int C1VD14_Ground(C1VD14World *w,float *p,const float *v){
    C1APTrace tr;
    float start[3],end[3];
    int ok;
    memcpy(start,p,12);memcpy(end,p,12);
    start[2]+=0.25f;end[2]-=0.25f;
    w->walking=w->ground=0;
    if(!C1VD14_Trace(w,start,end,&tr))return 0;
    if(tr.allsolid){
        ok=C1VD14_Recover(w,p,&tr);
        if(ok<=0)return ok==0;
    }
    if(tr.fraction==1)return 1;
    if(v[2]>0&&(double)tr.normal[1]*v[1]+(double)tr.normal[0]*v[0]+(double)tr.normal[2]*v[2]>10)return 1;
    w->ground=1;w->walking=tr.normal[2]>=0.7f;
    memcpy(w->normal,tr.normal,12);
    return 1;
}
/* Resolve the first opposing plane, clipping a second time for an edge.
 * A third opposing plane stops the move instead of continuing along it. */
static int C1VD14_Resolve(float *v,float *fall,float planes[5][3],unsigned count){
    float a[3],b[3],dir[3],dot;
    unsigned i,j,k;
    for(i=0;i<count;i++)if(C1APDot021(planes[i],v)<0.1f)break;
    if(i==count)return 1;
    C1VD14_Clip(a,v,planes[i]);C1VD14_Clip(b,fall,planes[i]);
    for(j=0;j<count;j++){
        if(j==i||C1APDot210(a,planes[j])>=0.1f)continue;
        C1VD14_Clip(a,a,planes[j]);C1VD14_Clip(b,b,planes[j]);
        if(C1APDot021(a,planes[i])>=0)continue;
        C1APCross(dir,planes[i],planes[j]);C1APNormalize(dir,dir);
        dot=(float)((double)dir[0]*v[0]+(double)dir[1]*v[1]+(double)dir[2]*v[2]);
        for(k=0;k<3;k++)a[k]=(float)((double)dir[k]*dot);
        dot=(float)C1APDot210(dir,fall);
        for(k=0;k<3;k++)b[k]=(float)((double)dir[k]*dot);
        for(k=0;k<count;k++)if(k!=i&&k!=j&&C1APDot021(a,planes[k])<0.1f)return 0;
    }
    memcpy(v,a,12);memcpy(fall,b,12);
    return 1;
}
/* 3B6A0. A clear first trace skips the step trial. A blocked slide
 * requests it, including a startsolid or exhausted plane budget. */
static int C1VD14_Slide(const C1VD14World *w,float p[3],float v[3],int gravity){
    float fall[3]={0},planes[5][3],end[3],time=0.05f;
    unsigned count=0,i,j,bump;
    C1APTrace tr;
    if(gravity){
        memcpy(fall,v,12);fall[2]-=40;
        v[2]=(float)(((double)fall[2]+v[2])*0.5);
        if(w->ground)C1VD14_Clip(v,v,w->normal);
    }
    if(w->ground)memcpy(planes[count++],w->normal,12);
    C1APNormalize(planes[count++],v);
    for(bump=0;bump<4;bump++){
        for(i=0;i<3;i++)end[i]=(float)((double)time*v[i]+p[i]);
        if(!C1VD14_Trace(w,p,end,&tr))return -1;
        if(tr.startsolid){v[2]=0;return 1;}
        if(tr.fraction>0)memcpy(p,tr.end,12);
        if(tr.fraction==1)break;
        time=(float)((double)time-(double)tr.fraction*time);
        if(count>=5){memset(v,0,12);return 1;}
        for(i=0;i<count;i++)if(C1APDot021(tr.normal,planes[i])>0.99f)break;
        if(i<count){
            for(j=0;j<3;j++)v[j]+=tr.normal[j];
            continue;
        }
        memcpy(planes[count++],tr.normal,12);
        if(!C1VD14_Resolve(v,fall,planes,count)){memset(v,0,12);return 1;}
    }
    if(gravity)memcpy(v,fall,12);
    return bump!=0;
}
static int C1VD14_Step(const C1VD14World *w,float *p,float *v,int gravity){
    float start[3],velocity[3],end[3],up;
    C1APTrace tr;
    int slide;
    memcpy(start,p,12);memcpy(velocity,v,12);
    slide=C1VD14_Slide(w,p,v,gravity);
    if(slide<=0)return slide==0;
    memcpy(end,start,12);end[2]-=18;
    if(!C1VD14_Trace(w,start,end,&tr))return 0;
    if(v[2]>0&&(tr.fraction==1||tr.normal[2]<0.7f))return 1;
    end[2]=start[2]+18;
    if(!C1VD14_Trace(w,start,end,&tr))return 0;
    if(tr.startsolid)return 1;
    memcpy(p,tr.end,12);memcpy(v,velocity,12);up=p[2];
    if(C1VD14_Slide(w,p,v,gravity)<0)return 0;
    memcpy(end,p,12);end[2]=(float)(((double)start[2]-up)+p[2]);
    if(!C1VD14_Trace(w,p,end,&tr))return 0;
    if(!tr.startsolid)memcpy(p,tr.end,12);
    if(tr.fraction<1)C1VD14_Clip(v,v,tr.normal);
    return 1;
}
__declspec(noinline) static int C1VD14_MoveBody(C1VD14World *world,float *origin,float *v){
    float before[3],length;
    if(!C1VD14_Ground(world,origin,v))return 0;
    if(!world->walking){
        if(world->ground)C1VD14_Clip(v,v,world->normal);
        return C1VD14_Step(world,origin,v,1);
    }
    memcpy(before,v,12);
    length=(float)sqrt((double)v[0]*v[0]+(double)v[1]*v[1]+(double)v[2]*v[2]);
    C1VD14_Clip(v,before,world->normal);
    if(C1APDot021(before,v)>0){
        C1APNormalize(v,v);
        for(unsigned i=0;i<3;i++)v[i]*=length;
    }
    return (v[0]==0&&v[1]==0)||C1VD14_Step(world,origin,v,0);
}
/* No alias to the live controller crosses a trace. The GAME adapter owns
 * the map, time, driver, command and vehicle leases around each callback. */
static int C1VD14_Move(C1V14Record *v,C1APQuery query,void *user,uint32_t mask){
    unsigned char env[108];uint32_t mx,nearMx=0x1f80;unsigned short cw=0x027f;
    C1VD14World world={0};
    float origin[3],velocity[3];
    int ok;
    if(!v||!query||!mask||v->entity<0||v->entity>=2046||
       !C1APVec(v->origin)||!C1APVec(v->velocity))return 0;
    if(v->velocity[0]==0&&v->velocity[1]==0&&v->velocity[2]==0)return 1;
    world.query=query;world.user=user;world.mask=mask;world.pass=v->entity;
    memcpy(origin,v->origin,12);memcpy(velocity,v->velocity,12);
    __asm fnsave env
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearMx
    ok=C1VD14_MoveBody(&world,origin,velocity);
    __asm ldmxcsr mx
    __asm frstor env
    if(!ok||!C1APVec(origin)||!C1APVec(velocity))return 0;
    memcpy(v->origin,origin,12);memcpy(v->velocity,velocity,12);
    return 1;
}
#endif
