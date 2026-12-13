#include <stdio.h>
#include <stdlib.h>
#include "scripted_link.h"
#define CHECK(v) do {if(!(v)){printf("FAIL line %d %s\n",__LINE__,#v);exit(1);}}while(0)
typedef struct {
    float q[2],translation[3];
    c1asr14Pose_t corrected,world;
    c1asr14Record_t record;
} update_t;
typedef struct {
    update_t step;
    float parent[6],delta[12],local[12];
} bound_t;
typedef struct {
    c1asr14Record_t initial;
    float rate,parent[6],reference[12];
    bound_t bound[2];
    float detach[6];
    c1asr14Record_t detached;
    update_t unbound;
} trial_t;
enum {CORRECT,DELTA,WORLD,LOCAL,BASE,POSITION,SIGNED,AFTER,COUNT};
static double peak[COUNT];
static void compare(int k,const float *a,const float *b,int n){
    for(int j=0;j<n;j++){
        double d=fabs((double)a[j]-b[j]);
        CHECK(isfinite(d));
        if(d>peak[k])peak[k]=d;
        if(d>.0004)printf("mismatch group=%d j=%d %.9g %.9g\n",k,j,a[j],b[j]);
        CHECK(d<=.0004);
    }
}
static void pose(int k,const c1asr14Pose_t *a,const c1asr14Pose_t *b){
    compare(k,a->origin,b->origin,3);compare(k,a->angles,b->angles,3);
}
static void record(const c1asr14Record_t *a,const c1asr14Record_t *b){
    compare(BASE,a->matrix,b->matrix,9);compare(BASE,a->origin,b->origin,3);
    compare(POSITION,a->positionCorrection,b->positionCorrection,3);
    compare(SIGNED,a->angleCorrection,b->angleCorrection,3);
    CHECK(!memcmp((const unsigned char*)a+72,(const unsigned char*)b+72,32));
}
static void test(const trial_t *s){
    c1asr14Record_t r=s->initial,orig;
    c1asr14Pose_t x;
    c1elFollow_t out,old;
    float ref[12],parent[12],delta[12],bad[12];
    CHECK(C1EL_Frame(s->parent,s->parent+3,parent) && C1EL_Inverse(parent,ref));
    compare(DELTA,ref,s->reference,12);
    for(int i=0;i<2;i++){
        const bound_t *b=s->bound+i;
        const update_t *u=&b->step;
        CHECK(C1ASR14_UpdatePose(&r,u->q,u->translation,s->rate,&x));
        compare(CORRECT,x.origin,u->corrected.origin,3);
        compare(CORRECT,x.angles,u->corrected.angles,3);
        CHECK(C1EL_Frame(b->parent,b->parent+3,parent));
        CHECK(C1EL_Multiply(ref,parent,delta));
        compare(DELTA,delta,b->delta,12);
        CHECK(C1EL_FollowRecord(&x,ref,parent,parent,&out));
        pose(WORLD,&out.pose,&u->world);
        compare(LOCAL,out.local,b->local,12);
        r.firstUpdate=1;
        record(&r,&u->record);
    }
    CHECK(C1EL_Frame(s->detach,s->detach+3,parent));
    old=out;orig=r;
    memcpy(bad,parent,48);bad[10]=NAN;
    CHECK(!C1EL_FollowRecord(&x,ref,parent,bad,&out));
    CHECK(!memcmp(&out,&old,sizeof(out)));
    CHECK(!C1EL_DetachRecord(&r,ref,bad) && !memcmp(&orig,&r,sizeof(r)));
    r.mode=1;
    CHECK(!C1EL_DetachRecord(&r,ref,parent));
    r.mode=0;CHECK(!memcmp(&orig,&r,sizeof(r)));
    CHECK(C1EL_DetachRecord(&r,ref,parent));
    record(&r,&s->detached);
    CHECK(C1ASR14_UpdatePose(&r,s->unbound.q,s->unbound.translation,s->rate,&x));
    pose(AFTER,&x,&s->unbound.world);record(&r,&s->unbound.record);
}
int main(void){
    trial_t s;
    FILE *f=fopen("samples.bin","rb");
    CHECK(f && sizeof(s)==1064);
    for(int i=0;i<6;i++){
        CHECK(fread(&s,1,sizeof(s),f)==sizeof(s));
        test(&s);
    }
    CHECK(fgetc(f)==EOF && !ferror(f));fclose(f);
    printf("PASS 6 records 12 linked 6 detach 6 unbound 18 refusals\n");
    printf("correct delta world local base position signed after\n");
    for(int k=0;k<COUNT;k++)printf("%.9g%c",peak[k],k==COUNT-1?'\n':' ');
    return 0;
}
