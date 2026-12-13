/* E0430 allocation/control cases, unchanged publication and retirement checks. */
#define main priorControl
#include "baseline.inc"
#undef main
#include <io.h>
#include <fcntl.h>
typedef struct {
    float tag,implicit,record,step,height;
    float original[6],offset[6],parent[6],row[4][3];
    float reference[12],local[12],basis[12],delta[12],normal[6];
    float previous[3],accum[3],scale[3],position[3],angles[3],final[3];
} sample_t;
enum {PARENT,INVERSE,LOCAL,DELTA,POSITION,ANGLES,VIEW,PREVIOUS,ACCUM,H_OUTPUT,VECTOR,COUNT};
static double peak[COUNT];
static void compare(int group,const float *a,const float *b,int n){
    for(int k=0;k<n;k++){
        double x=fabs((double)a[k]-b[k]);
        CHECK(isfinite(x));
        if((group==ANGLES || group==PREVIOUS || (group==H_OUTPUT&&k>2)) && x>180)x=fabs(x-360);
        if(peak[group]<x)peak[group]=x;
    }
}
static void place(gentity_t *entity,const float *f){
    memcpy(entity->r.currentOrigin,f,12);
    memcpy(entity->r.currentAngles,f+3,12);
}
static void existing(const sample_t *s){
    gentity_t *c=g_entities+144,*p=g_entities+145;
    place(p,s->parent);
    if(!s->step){
        EntityLinksReset();
        memset(c,0,2*sizeof(*c));
        child=allocate(144,"script_origin");parent=allocate(145,"script_model");
        G_Cod1EntityLinkOriginBorn(&child);
        place(c,s->original);place(p,s->parent);
        GscEntityLinkRequest q={0};
        char error[256]={0};
        const GscEntityLinkHost *host=G_Cod1EntityLinkHost();
        q.operation=GSC_ENTITY_LINK_ATTACH;q.parent=parent;q.child=child;q.now_ms=level.time;
        q.explicit_offsets=!s->implicit;q.argc=q.explicit_offsets?4:1;
        if(!s->implicit){memcpy(q.origin,s->offset,12);memcpy(q.angles,s->offset+3,12);}
        CHECK(host->invoke(host->user,&q,error,sizeof(error),current,&level));
    }
    int prior=published;
    CHECK(G_Cod1EntityLinkRunEntity(c)&&published==prior+1);
    float got[6];
    memcpy(got,c->r.currentOrigin,12);memcpy(got+3,c->r.currentAngles,12);
    compare(H_OUTPUT,got,s->normal,6);
    CHECK(!memcmp(got,c->s.pos.trBase,12)&&!memcmp(got+3,c->s.apos.trBase,12));
    CHECK(c->s.pos.trType==TR_INTERPOLATE&&c->s.apos.trType==TR_INTERPOLATE);
    if(s->step==3)CHECK(ask(child,GSC_ENTITY_UNLINK,0,""));
}
static void one(void){
    sample_t s;
    float frame[12],local[12],inverse[12],delta[12]={0},world[12],angles[3];
    c1elPlayerView_t playerView={0};
    for(int step=0;step<4;step++){
        CHECK(sizeof(s)==428&&fread(&s,sizeof(s),1,stdin)==1&&s.step==step);
        int named=s.tag!=0;
        CHECK(C1EL_Parent(s.parent,s.parent+3,named,named?s.row:NULL,frame));
        compare(PARENT,frame,s.basis,12);
        if(!step){
            const float *source=s.implicit?s.original:s.offset;
            CHECK(C1EL_Bind(s.record||s.implicit?frame:NULL,!s.implicit,source,source+3,local,s.record?inverse:NULL));
            if(s.record)compare(INVERSE,inverse,s.reference,12);
            memcpy(playerView.previous,s.previous,12);memcpy(playerView.accumulated,s.accum,12);
        }
        compare(LOCAL,local,s.local,12);
        if(s.record){
            CHECK(C1EL_Multiply(inverse,frame,delta));
            compare(DELTA,delta,s.delta,12);
        }
        CHECK(C1EL_Multiply(local,frame,world)&&C1EL_Angles(world,angles));
        compare(POSITION,world+9,s.normal,3);
        compare(ANGLES,angles,s.normal+3,3);
        c1elPlayerView_t before=playerView;
        CHECK(C1EL_Player(world,s.height,s.scale,&playerView,&playerView));
        compare(VIEW,playerView.position,s.position,3);
        compare(PREVIOUS,playerView.previous,s.angles,3);
        compare(ACCUM,playerView.accumulated,s.final,3);
        if(step==2)CHECK(!memcmp(&before,&playerView,sizeof(before)));
        if(step==3)CHECK(!memcmp(world+9,playerView.position,12));
        if(!named)existing(&s);
    }
    float tail[27];
    CHECK(fread(tail,4,27,stdin)==27);
    if(s.record){
        float v[3];
        for(int i=0;i<3;i++)v[i]=delta[i]+2*delta[i+3]-3*delta[i+6];
        compare(DELTA,delta,tail+12,12);
        compare(VECTOR,v,tail+24,3);
    }
}
static void controls(void){
    float zero[3]={0},m[12],out[12],scale[3]={1,1,1};
    c1elPlayerView_t prior={{0},{180,-180,720},{0}},view;
    CHECK(C1EL_Frame(zero,zero,m));
    CHECK(!C1EL_Parent(zero,zero,1,NULL,out));
    CHECK(!C1EL_Bind(NULL,0,zero,zero,out,NULL));
    CHECK(!C1EL_Bind(NULL,1,zero,zero,out,m));
    CHECK(C1EL_Player(m,60,scale,&prior,&view));
    CHECK(view.accumulated[0]==-180&&view.accumulated[1]==180&&view.accumulated[2]==0);
    prior=view;
    CHECK(!C1EL_Player(m,NAN,scale,&prior,&view)&&!memcmp(&prior,&view,sizeof(view)));
    scale[1]=INFINITY;
    CHECK(!C1EL_Player(m,60,scale,&prior,&view)&&!memcmp(&prior,&view,sizeof(view)));
    m[2]=NAN;
    CHECK(!C1EL_Player(m,60,zero,&prior,&view)&&!memcmp(&prior,&view,sizeof(view)));
}
int main(void){
    _setmode(_fileno(stdin),_O_BINARY);
    CHECK(priorControl()==0);
    retire=published=0;
    controls();
    for(int i=0;i<12;i++)one();
    CHECK(published==16&&fgetc(stdin)==EOF);
    printf("world comparisons=48 existing=%d\n",published);
    for(int i=0;i<COUNT;i++)printf("%d %.12g\n",i,peak[i]);
    for(int i=0;i<COUNT;i++)CHECK(peak[i]<0.00025);
    return 0;
}
