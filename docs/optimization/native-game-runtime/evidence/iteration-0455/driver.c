#include "wire.inc"
#include "cg_cod1_link_view.h"
void send455(void *,const float *);
void *engine455(void);
void command455(FILE *);
static c1lvHistory_t history;
playerState_t *pair455(const playerState_t *,const playerState_t *,int,int,unsigned,int,int);
int view455(c1lvHistory_t *,void *);
void ring455(void);
static int rows,words,transfers,totalBits,callbacks;

static FILE *f;
static void emit(const void *p,size_t n){assert(fwrite(p,n,1,f)==1);}
static void value(int v){emit(&v,4);}
static void fields(const playerState_t *p){
    value(p->cod1LinkMode);value(p->bobCycle);
    emit(p->origin,12);emit(p->velocity,12);emit(p->cod1LinkAngles,12);
    emit(p->viewangles,12);emit(p->delta_angles,12);
}
static void wire(playerState_t *prior,playerState_t *ps,playerState_t *dest){
    byte data[32768]={0};
    msg_t msg;
    MSG_Init(&msg,data,sizeof(data));
    MSG_WriteDeltaPlayerstate(&msg,prior,ps);
    int end=msg.bit;
    assert(!msg.overflowed && end>0);
    MSG_BeginReading(&msg);
    memset(dest,0x43,sizeof(*dest));
    MSG_ReadDeltaPlayerstate(&msg,prior,dest);
    assert(msg.bit==end && msg.readcount<=msg.cursize);
    assert(dest->cod1LinkMode==ps->cod1LinkMode && dest->bobCycle==ps->bobCycle);
    assert(!memcmp(dest->origin,ps->origin,12)&&!memcmp(dest->velocity,ps->velocity,12));
    assert(!memcmp(dest->cod1LinkAngles,ps->cod1LinkAngles,12));
    assert(!memcmp(dest->viewangles,ps->viewangles,12));
    for(int k=0;k<3;k++)assert(dest->delta_angles[k]==(ps->delta_angles[k]&65535));
    transfers++;totalBits+=end;
}
static void *engine;
static void row(playerState_t *first,playerState_t *last,int ta,int draw,int mask,int latest,int reset){
    playerState_t a,b;
    wire(NULL,first,&a);wire(&a,last,&b);
    if(reset){engine=engine455();}
    value(ta);value(draw);value(mask);value(latest);value(reset);fields(&a);fields(&b);
    playerState_t *state=pair455(&a,&b,ta,draw,mask,latest,reset);
    fields(state);
    int sent=view455(&history,engine);
    value(sent);value(history.primed);emit(history.inverse,36);
    emit(state->viewangles,12);
    command455(f);
    callbacks+=sent;words+=3;rows++;
}
int main(void){
    playerState_t frames[18],a={0},b={0};
    FILE *ps=fopen("../iteration-0454/joint/paired-plain/ps.bin","rb");
    assert(sizeof(playerState_t)==1568 && ps && fread(frames,sizeof(frames),1,ps)==1 && getc(ps)==EOF);
    fclose(ps);
    f=fopen("out.bin","wb");assert(f);
    for(int k=0;k<18;k+=3){
        row(frames+k,frames+k+1,1000,1025,0,1,1);
        row(frames+k,frames+k+1,1000,1050,0,1,0);
        row(frames+k+1,frames+k+2,1000,1025,0,1,0);
    }
    a.bobCycle=248;b.bobCycle=8;
    VectorSet(a.origin,1,2,-3);VectorSet(b.origin,-4,5,6);
    VectorSet(a.velocity,1.25f,22,-3);VectorSet(b.velocity,-10,5.75f,90);
    VectorSet(a.viewangles,11,-22,3);VectorSet(b.viewangles,13,-12,-6);
    VectorSet(b.delta_angles,256,512,1024);
    VectorSet(a.cod1LinkAngles,170,-170,10);VectorSet(b.cod1LinkAngles,-170,170,30);
    b.cod1LinkMode=1;
    row(&a,&b,1000,1000,0,0,1);
    row(&a,&b,1000,1010,0x4000,1,0);
    row(&a,&b,1000,1025,0,1,0);
    row(&a,&b,1000,1030,0,1,0);
    row(&a,&b,1000,1030,0,1,0);
    row(&a,&b,1000,1031,0,0,0);
    row(&a,&b,1000,1040,0x8000,1,0);
    row(&a,&b,1000,1041,0,0,0);
    row(&a,&b,1000,1050,0,1,0);
    row(&a,&b,1000,1012,0x20000,1,0);
    row(&a,&b,1000,1017,0,1,0);
    b.cod1LinkMode=5;
    row(&a,&b,1000,1010,0,1,0);
    b.cod1LinkMode=1;
    row(&a,&b,1000,1020,0,1,0);
    row(&a,&b,1050,1020,0,1,0);
    row(&a,&b,1100,1020,0,1,0);
    row(&a,&b,1000,990,0,1,0);
    row(&a,&b,1000,1060,0,1,0);
    VectorClear(a.cod1LinkAngles);VectorSet(b.cod1LinkAngles,180,-180,720);
    VectorSet(a.viewangles,0,175,10);VectorSet(b.viewangles,-4,-175,8);
    row(&a,&b,1000,1025,0,1,1);
    row(&a,&b,1000,1043,0,1,0);
    assert(!fclose(f));ring455();
    printf("rows=%d exchanges=%d bits=%d submissions=%d command_words=%d\n",rows,transfers,totalBits,callbacks,words);
    return 0;
}
