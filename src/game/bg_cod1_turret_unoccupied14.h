#ifndef BG_COD1_TURRET_UNOCCUPIED14_H
#define BG_COD1_TURRET_UNOCCUPIED14_H
/* Original22960 unlinked, no client/Actor owner, no target branch. Mode2
 * automatic enemy selection is deliberately outside this value component.
 * The caller supplies actual owner/target absence, native think scheduling,
 * and publishes returned sound/state effects under the original lifetime.
 * It is not firing permission or a replacement for the actual world owner. */
#include "bg_cod1_turret_constructor14.h"
#include "../qcommon/cod1_actor_scripted_math14.h"
typedef struct {float controls[3];int32_t nextThink;uint8_t loopSound,stopEventSound,notifyStateChange,reserved;} C1TU14Projection;
static double C1TU14_Approach(float current,float desired,float step,int*reached){
 float d=C1ASM14_Difference(desired,current);
 if(d>step){d=step;*reached=0;}
 else if(d< -step){d=-step;*reached=0;}
 return (double)current+d;
}
/* GAME20CA0. Both the unoccupied gun and an unsettled mount lower
 * toward rest with 200-degree rates. Tracking can supply weapon rates. */
/* 22209 needs the native result of all three approaches, including
 * correction. Equality at either end of the step is a completed turn.
 * Return -1 only for invalid inputs. */
static int C1TU14_Drive(float controls[3],uint32_t*flags,float limit,
                         float pitch,float yaw,float pitchRate,float yawRate){
 unsigned char env[108];uint32_t mx,nearMx=0x1f80,bits;const unsigned short cw=0x027f;
 float original,effective,step,bounded;
 double next;
 int reached=1;
 uint32_t f;
 if(!controls||!flags||!C1TS14_Finite(pitch)||!C1TS14_Finite(yaw)||
    !(pitchRate>=0&&pitchRate<=360&&yawRate>=0&&yawRate<=360)||
    !C1TS14_Finite(limit)||C1TS14_Overlap(controls,12,flags,sizeof(*flags)))return -1;
 for(unsigned i=0;i<3;i++){memcpy(&bits,controls+i,4);if((bits&0x7fffffffu)>0x45610000u)return -1;}
 f=*flags;
 __asm fnsave env
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 original=controls[0];effective=(float)((double)original+controls[2]);
 if((f&0x300u)==0x300u&&pitchRate<360)pitchRate=360;
 step=(float)((double)pitchRate*(double).05f);
 effective=(float)C1TU14_Approach(effective,pitch,step,&reached);
 controls[1]=(float)C1TU14_Approach(controls[1],yaw,(float)((double)yawRate*(double).05f),&reached);
 bounded=effective;
 if(f&0x200u){
  if(f&0x400u){if(effective<limit)bounded=limit;else f&=~0x100u;}
  else{if(effective>limit)bounded=limit;else f&=~0x100u;}
 }
 next=C1TU14_Approach(original,bounded,step,&reached);
 controls[0]=(float)next;controls[2]=(float)((double)effective-next);
 __asm ldmxcsr mx
 __asm frstor env
 *flags=f;return reached;
}
static int C1TU14_Steer(float controls[3],uint32_t*flags,float limit,
                         float pitch,float yaw,float pitchRate,float yawRate){
 return C1TU14_Drive(controls,flags,limit,pitch,yaw,pitchRate,yawRate)>=0;
}
static int C1TU14_Update(const C1TS14Record*input,const float controls[3],int now,C1TS14Record*out,C1TU14Projection*projection){
 C1TS14Record r;C1TU14Projection p;unsigned i;
 if(!input||!controls||!out||!projection||now<0||now>2147483597||input->inuse!=1||input->targetEntity||((input->flags&3)==2)||input->state<0||input->state>2||!C1TS14_Finite(input->restPitch)||!C1TS14_Finite(input->pitchLimit))return 0;
 if(C1TS14_Overlap(out,sizeof(*out),projection,sizeof(*projection))||C1TS14_Overlap(projection,sizeof(*projection),input,sizeof(*input))||C1TS14_Overlap(out,sizeof(*out),controls,12)||C1TS14_Overlap(projection,sizeof(*projection),controls,12))return 0;
 for(i=0;i<3;i++){uint32_t bits;memcpy(&bits,controls+i,4);if((bits&0x7fffffffu)>0x45610000u)return 0;}
 r=*input;memset(&p,0,sizeof(p));memcpy(p.controls,controls,12);p.nextThink=now+50;
 if(r.soundMsec>0){p.loopSound=r.loopSound;r.soundMsec-=50;if(r.soundMsec<=0&&r.stopSound){p.loopSound=0;p.stopEventSound=r.stopSound;}}
 if(r.flags&1){
  uint32_t flags=(uint32_t)r.flags;
  if(!C1TU14_Steer(p.controls,&flags,r.pitchLimit,r.restPitch,0,200,200))return 0;
  r.flags=(int32_t)flags;
 }else{
  r.flags&=~0x48;r.previousTarget=0;p.notifyStateChange=r.state!=0;r.state=0;
 }
 *out=r;*projection=p;return 1;
}
#endif
