#ifndef BG_COD1_BADPLACE_H
#define BG_COD1_BADPLACE_H
#include <math.h>
#include <stdint.h>
#include <string.h>
#include "../qcommon/cod1_angle_normalize14.h"

/* GAME 368D0/369B0 -> 57AD0. The stored volume is seven floats. Only
 * the command sees the full height and the direction plus two offsets. */
typedef struct {
 float origin[3],radius,halfHeight,start,end;
} C1BPShape;

static int C1BPDuration(float seconds,int *out){
 float ms=(float)((double)seconds*1000.0);
 if(!out||!isfinite(ms)||(double)ms<-2147483648.0||(double)ms>2147483647.0)return 0;
#if defined(_MSC_VER) && defined(_M_IX86)
 {
  double bias=0.499999999068677425384521484375;
  int result;
  __asm fld ms
  __asm fadd bias
  __asm fistp result
  *out=result;
 }
#else
 *out=(int)nearbyint((double)ms+0.499999999068677425384521484375);
#endif
 return 1;
}
static int C1BPVector(const float *p){
 return p&&isfinite(p[0])&&isfinite(p[1])&&isfinite(p[2]);
}
static float C1BPYaw(float x,float y){
 double radians;
 float yaw;
 if(!x&&!y)return 0;
#if defined(_MSC_VER) && defined(_M_IX86)
 __asm fld y
 __asm fld x
 __asm fpatan
 __asm fstp radians
#else
 radians=atan2((double)y,x);
#endif
 /* GAME 0E6F0 divides by the binary32 value of pi widened to double. */
 yaw=(float)(radians*180.0/3.1415927410125732421875);
 return yaw<0?(float)((double)yaw+360):yaw;
}
static int C1BPDefine(C1BPShape *out,const float *origin,float radius,float height,
                      const float *direction,float right,float left){
 C1BPShape s;
 if(!out||!C1BPVector(origin)||!isfinite(radius)||!isfinite(height))return 0;
 memcpy(s.origin,origin,12);
 s.radius=radius;
 s.halfHeight=(float)((double)height*0.5);
 s.start=0;
 s.end=360;
 if(direction){
  float yaw,a,b;
  if(!C1BPVector(direction)||!isfinite(right)||!isfinite(left)||right<0||left<0)return 0;
  yaw=C1BPYaw(direction[0],direction[1]);
  a=(float)((double)yaw-right);
  b=(float)((double)yaw+left);
  if((double)b-a<360.0&&(!C1AngleNormalize14(a,&s.start)||!C1AngleNormalize14(b,&s.end)))return 0;
 }
 *out=s;
 return 1;
}

/* GAME 72810. Plane normals and the sector's center of area belong to the
 * entire pass. Keep the binary32 stores at the comparisons and trig inputs. */
typedef struct {
 C1BPShape shape;
 float plane[2][3],center[2];
 float radius2,height2,outerRadius2,outerHeight2;
 int narrow,full,zero;
} C1BPVolume;
static void C1BPAxes(float degrees,float *c,float *s){
 float radians=(float)((double)degrees*0.01745329238474369f);
#if defined(_MSC_VER) && defined(_M_IX86)
 float x,y;
 __asm fld radians
 __asm fsincos
 __asm fstp x
 __asm fstp y
 *c=x;*s=y;
#else
 *c=(float)cos((double)radians);*s=(float)sin((double)radians);
#endif
}
static float C1BPSquare(float a){return (float)((double)a*a);}
static int C1BPPrepare(C1BPVolume *out,const C1BPShape *s){
 C1BPVolume v={0};
 float span,mid,x,y,factor,dist;
 if(!out||!s||!C1BPVector(s->origin)||!isfinite(s->radius)||!isfinite(s->halfHeight)||
    !(s->start>=0&&s->start<=360)||!(s->end>=0&&s->end<=360))return 0;
 v.shape=*s;
 C1BPAxes(s->start,&x,&y);
 v.plane[0][0]=-y;v.plane[0][1]=x;
 C1BPAxes(s->end,&x,&y);
 v.plane[1][0]=y;v.plane[1][1]=-x;
 for(int k=0;k<2;k++){
  float *p=v.plane[k];
  p[2]=(float)((double)p[0]*s->origin[0]+(double)p[1]*s->origin[1]);
  if(!isfinite(p[2]))return 0;
 }
 span=(float)((double)s->end-s->start);
 if(span<0)span=(float)((double)span+360.0);
 v.full=s->start==0&&s->end==360;
 v.narrow=span<180;
 v.zero=span==0;
 mid=(float)((double)span*0.5+s->start);
 C1BPAxes(mid,&x,&y);
 /* For a zero span the native ratio is unordered. Its distance test
  * never discards a link. Avoid generating an invalid FP exception. */
 factor=v.zero?0:(float)(sin((double)span*0.008726646192371845f)/span*76.39437055824273);
 dist=(float)((double)factor*s->radius);
 v.center[0]=(float)((double)x*dist+s->origin[0]);
 v.center[1]=(float)((double)y*dist+s->origin[1]);
 v.radius2=C1BPSquare(s->radius);
 v.height2=C1BPSquare(s->halfHeight);
 v.outerRadius2=C1BPSquare((float)((double)s->radius+256.0));
 v.outerHeight2=C1BPSquare((float)((double)s->halfHeight+128.0));
 if(!isfinite(v.center[0])||!isfinite(v.center[1])||!isfinite(v.outerRadius2)||
    !isfinite(v.outerHeight2)||!isfinite(v.radius2)||!isfinite(v.height2))return 0;
 *out=v;
 return 1;
}
typedef struct {float dx,dy,dz,r2,d2;} C1BPSource;
static double C1BPDistance2(const float *p,const float *q){
 float x=(float)((double)p[0]-q[0]),y=(float)((double)p[1]-q[1]);
 return (double)x*x+(double)y*y;
}
static int C1BPSourceNear(const C1BPVolume *v,const float *a,C1BPSource *from){
 const float *o=v->shape.origin;
 from->dx=(float)((double)a[0]-o[0]);
 from->dy=(float)((double)a[1]-o[1]);
 from->dz=(float)((double)a[2]-o[2]);
 from->r2=(float)((double)from->dx*from->dx+(double)from->dy*from->dy);
 if(from->r2>=v->outerRadius2||C1BPSquare(from->dz)>=v->outerHeight2)return 0;
 from->d2=(float)C1BPDistance2(v->center,a);
 return 1;
}
static int C1BPCrosses(const C1BPVolume *v,const C1BPSource *from,const float *a,const float *b){
 float x=(float)((double)b[0]-a[0]),y=(float)((double)b[1]-a[1]);
 float z=(float)((double)b[2]-a[2]),enter,leave,h0,h1,root,length,disc;
 float projection=(float)(-((double)x*from->dx+(double)y*from->dy));
 if(projection<=0)return 0;
 length=(float)((double)x*x+(double)y*y);
 disc=(float)((double)projection*projection-(double)(float)((double)from->r2-v->radius2)*length);
 if(disc<=0||!length)return 0;
 root=(float)sqrt((double)disc);
 enter=(float)(((double)projection-root)/length);
 if(enter>=1)return 0;
 h0=(float)((double)enter*z+from->dz);
 if((double)h0*h0<=v->height2)return 1;
 leave=(float)(((double)root+projection)/length);
 if(leave>=1)return 0;
 h1=(float)((double)leave*z+from->dz);
 return (double)h1*h1<=v->height2||(double)h0*h1<0;
}
static int C1BPHalfPlane(const float *p,const float *a){
 return (float)(((double)p[0]*a[0]+(double)p[1]*a[1])-p[2])>=0;
}
static int C1BPEnters(const C1BPVolume *v,const C1BPSource *from,const float *a,const float *b){
 float h=v->shape.halfHeight,dz;
 int first,second;
 /* Directed: the target must be at least as close to the center of area.
  * The source distance was stored, the target distance is still wide. */
 if(!v->zero&&C1BPDistance2(v->center,b)>from->d2)return 0;
 dz=(float)((double)b[2]-v->shape.origin[2]);
 if(from->dz>=h?dz>=h:(from->dz<=-h&&dz<=-h))return 0;
 if(from->r2>v->radius2&&(float)C1BPDistance2(b,v->shape.origin)>v->radius2&&
    !C1BPCrosses(v,from,a,b))return 0;
 if(v->full)return 1;
 first=C1BPHalfPlane(v->plane[0],a)||C1BPHalfPlane(v->plane[0],b);
 second=C1BPHalfPlane(v->plane[1],a)||C1BPHalfPlane(v->plane[1],b);
 return v->narrow?(first&&second):(first||second);
}
#endif
