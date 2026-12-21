#ifndef BG_COD1_FRIENDLY14_H
#define BG_COD1_FRIENDLY14_H
#include <math.h>
#include <stdint.h>

/* GAME 1DA60, 1DCA0 and CGAME 10670. The server alone owns the target
 * and use deadline. The two bits are independent of cursor hints. */
enum {
    C1FF14_BLOCK = 0x00400000,
    C1FF14_HIDE = 0x00800000,
    C1FF14_BITS = C1FF14_BLOCK | C1FF14_HIDE
};
typedef struct { int focused, flags; } C1FF14Aim;

/* This port sends 16-bit pm_flags. Carry the pair in two unused bits of
 * STAT_COD1_EDGES, leaving all existing movement and weapon bits intact.
 * The request bit is local to GAME and consumed before snap publication. */
enum {
    C1FF14_REQUEST = 0x0800,
    C1FF14_PACKED = C1FF14_BITS >> 10,
    C1FF14_KEEP = C1FF14_PACKED | C1FF14_REQUEST
};
static int C1FF14Pack(int edges,int flags){
    return (edges&~C1FF14_PACKED)|((flags&C1FF14_BITS)>>10);
}
static int C1FF14Flags(int edges){
    return (edges&C1FF14_PACKED)<<10;
}
static int C1FF14Gate(int*edges,int*delay,int server){
    if(!(C1FF14Flags(*edges)&C1FF14_BLOCK))return 0;
    *delay=0;
    if(server)*edges|=C1FF14_REQUEST;
    return 1;
}
static int C1FF14Consume(int*edges){
    if(!(*edges&C1FF14_REQUEST))return 0;
    *edges&=~C1FF14_REQUEST;
    return 1;
}

static int C1FF14Icon(int flags){
    return (flags&C1FF14_BITS)==C1FF14_BLOCK;
}

/* Subtract before rounding to single precision, in native Z,Y,X order. */
static int C1FF14Range(const float a[3],const float b[3],float limit,int inclusive){
    double x,y,z,d;
    int result;
#if defined(_MSC_VER) && defined(_M_IX86)
    unsigned char saved[108];
    uint32_t mx,nearest=0x1f80;
    const unsigned short cw=0x027f;
    __asm fnsave saved
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearest
#endif
    x=(double)a[0]-b[0];y=(double)a[1]-b[1];z=(double)a[2]-b[2];
    d=sqrt((z*z+y*y)+x*x);
    result=inclusive?d<=limit:d<limit;
#if defined(_MSC_VER) && defined(_M_IX86)
    __asm ldmxcsr mx
    __asm frstor saved
#endif
    return result;
}

/* The trace must be the first physical hit, never the first friendly
 * entity along a ray. 1DC76 handles trigger_lookat separately. */
static C1FF14Aim C1FF14Classify(const float eye[3],const float target[3],
    float limit,uint32_t contents,uint32_t surface,int playerTeam,
    int sentient,int team,int actor,int dontAvoidPlayer,uint32_t clipmask){
    static const int enemy[4]={0,2,1,0};
    C1FF14Aim result={0};
    if(!(contents&0x4000u)||(surface&0x10u)||(unsigned)playerTeam>=4||
       (sentient&&team==enemy[playerTeam]))return result;
    result.focused=1;
    if(C1FF14Range(target,eye,limit,0)){
        result.flags=C1FF14_BLOCK;
        if(actor&&(dontAvoidPlayer||!(clipmask&0x02000000u)))result.flags|=C1FF14_HIDE;
    }
    return result;
}

/* 1DCA0 measures from the player origin and accepts equality. It never
 * tests HIDE or useable. The Actor's own scripts decide what to do. */
static int C1FF14Request(int flags,int actor,int health,int now,int deadline,
    const float player[3],const float target[3],float limit){
    return (flags&C1FF14_BLOCK)&&actor&&health>0&&deadline<=now&&
           C1FF14Range(target,player,limit,1);
}
#endif
