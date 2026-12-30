/* GAME 3F0B0, 3F1E0 and CGAME D9A0. The vehicle cache is separate
 * from the friend cache. Keep one slot per GAME pool index. */
#ifndef BG_COD1_VEHICLE_COMPASS14_H
#define BG_COD1_VEHICLE_COMPASS14_H
#include "bg_cod1_script_entity.h"
#include <math.h>
#include <stdint.h>

enum { C1VCM14_COUNT=32, C1VCM14_FLAG=512, C1VCM14_AGE=800 };
/* The port carries the PVS slot in the vehicle snapshot. The single
 * off-screen word uses two unused, signed 16-bit cells of the SP
 * snapshot copy, outside the holdable item enum and the item bitset.
 * Never set them on the authoritative inventory or in multiplayer. */
enum { C1VCM14_LOW=14, C1VCM14_HIGH=15 };
_Static_assert((int)HI_NUM_HOLDABLE<=C1VCM14_LOW&&MAX_HOLDABLE>C1VCM14_HIGH,
               "SP compass transport overlaps item inventory");
static int C1VCM14_Slot(const entityState_t *s) {
    unsigned i;
    if(!s||s->eType!=ET_GENERAL||s->density!=COD1_VEHICLE_NET_MARKER||
       s->modelindex<=0||!s->effect2Time||!(s->effect1Time|s->effect3Time))return -1;
    i=(unsigned)s->otherEntityNum2-C1VCM14_FLAG;
    return i<C1VCM14_COUNT?(int)i:-1;
}

static void C1VCM14_Write(playerState_t *ps,uint32_t value) {
    ps->holdable[C1VCM14_LOW]=(int)((value&65535u)^32768u)-32768;
    ps->holdable[C1VCM14_HIGH]=(int)((value>>16)^32768u)-32768;
}
static uint32_t C1VCM14_Read(const playerState_t *ps) {
    return ((uint32_t)ps->holdable[C1VCM14_LOW]&65535u)|
           ((uint32_t)ps->holdable[C1VCM14_HIGH]<<16);
}

static int C1VCM14_Delta(double v,int *out) {
    if(!isfinite(v)||v < -2147483648.0||v>=2147483648.0)return 0;
    *out=(int)v;return 1;
}
/* The integer conversion truncates after +0.5 even for negative values.
 * Clip the ray against the asymmetric box, keeping the other coordinate
 * proportional. The negative endpoint decodes to -1020. */
static float C1VCM14_Ratio(int d) {
    return d>1024?1024.0f/d:d< -1022?-1022.0f/d:1.0f;
}
static uint32_t C1VCM14_Bin(int d) {
    if(d>1024)d=1024;
    if(d< -1022)d= -1022;
    return (uint32_t)((d+2)/4+255);
}
static uint32_t C1VCM14_Pack(unsigned i,const float eye[3],const float origin[3],float yaw) {
    int x,y,heading;
    float rx,ry;
    if(i>=C1VCM14_COUNT||!eye||!origin||
       !C1VCM14_Delta((double)origin[0]-eye[0]+0.5,&x)||
       !C1VCM14_Delta((double)(float)(origin[1]-eye[1])+0.5,&y)||
       !C1VCM14_Delta((double)yaw*(float)(256.0/360.0),&heading))return 0;
    rx=C1VCM14_Ratio(x);ry=C1VCM14_Ratio(y);
    if(rx<ry)y=(int)((double)y*rx);
    if(ry<rx)x=(int)((double)x*ry);
    return i|(C1VCM14_Bin(x)<<6)|(C1VCM14_Bin(y)<<15)|((uint32_t)heading<<24);
}

typedef struct {
    int used,time,direction;
    float x,y,yaw;
} C1VCM14_Marker;
static int C1VCM14_Position(C1VCM14_Marker *m,int time,float x,float y,float yaw,int direction) {
    if(time<0||!isfinite(x)||!isfinite(y)||!isfinite(yaw))return 0;
    m->used=1;m->time=time;m->x=x;m->y=y;m->yaw=yaw;m->direction=direction;return 1;
}
static int C1VCM14_Unpack(C1VCM14_Marker *cache,int now,const float origin[3],uint32_t word) {
    unsigned i=word&63u;
    int x=(int)((word>>6)&511u)*4-1020,y=(int)((word>>15)&511u)*4-1020;
    float yaw=((int)((word>>24)^128u)-128)*(360.0f/256.0f);
    if(!word||!cache||!origin||i>=C1VCM14_COUNT)return 0;
    if(x==1024||x== -1020||y==1024||y== -1020){
        float inv=1.0f/(float)sqrt((double)(x*x+y*y));
        return C1VCM14_Position(cache+i,now,x*inv,y*inv,yaw,1);
    }
    return C1VCM14_Position(cache+i,now,origin[0]+x,origin[1]+y,yaw,0);
}
static int C1VCM14_Current(C1VCM14_Marker *m,int now) {
    if(!m->used)return 0;
    if(now<m->time||now-m->time>C1VCM14_AGE){m->used=0;return 0;}
    return 1;
}
#endif
