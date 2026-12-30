#ifndef BG_COD1_PATH_GOAL_H
#define BG_COD1_PATH_GOAL_H
#include "bg_cod1_path_follow.h"
/* The goal is point zero, the current end is the last live point.
 * 60DE0 shifts both the live prefix and any retained point suffix. */
static void C1PGShift(unsigned char*p,int drop){
 int current,total,i;
 if(!drop)return;
 current=C1PFShort(p,0x380)-drop;
 total=C1PFShort(p,0x382)-drop;
 C1PFSetShort(p,0x380,current);
 C1PFSetShort(p,0x382,total);
 for(i=0x384;i<=0x388;i+=2){
  int value=C1PFShort(p,i);
  if(i==0x384&&value<0)continue;
  if(i==0x388&&value<drop)C1PFSetWord(p,0x3b4,0);
  C1PFSetShort(p,i,value<drop?0:value-drop);
 }
 if(current>1)memmove(p,p+drop*28,total*28);
 else{
  memcpy(p,p+0x3c8,12);C1PFSetShort(p,0x382,1);
  C1PFSetWord(p,0x3c4,0);memset(p+12,0,12);C1PFSetWord(p,24,UINT32_MAX);
 }
 memcpy(p+0x38c,p,12);
 C1PFSetWord(p,0x3b8,C1PFWord(p,0x3b8)&~4u);
 C1PFSetWord(p,0x3d4,0);
}
static float C1PGLength(const unsigned char*p,unsigned base){
 float x=(float)((double)C1PFFloat(p,base)-C1PFFloat(p,0));
 float y=(float)((double)C1PFFloat(p,base+4)-C1PFFloat(p,4));
 return (float)sqrt((double)y*y+(double)x*x);
}
static void C1PGSubtract(unsigned char*p,double amount){
 double distance=(double)C1PFFloat(p,0x3b4)-amount;
 C1PFSetFloat(p,0x3b4,distance<0?0:(float)distance);
}
/* 60EF0 clips the path at the first exit from the goal cylinder.
 * An origin outside the cylinder rejects the path. Invalid geometry
 * never commits a partial change. */
static int C1PGClip(unsigned char*path,const float*goal,float radius,int*accepted){
 unsigned char p[C1PF_BYTES];
 int i,count;
 float squared,z,offset=0,length,diff;
 double dx,dy,distance;
 unsigned k;
 if(!path||!goal||!accepted||!isfinite(radius)||radius<0||radius>1000000||
    !C1MMP14_Vec(goal))return 0;
 count=C1PFShort(path,0x380);
 if(!count){*accepted=1;return 1;}
 if(!C1PFData(path,goal))return 0;
 memcpy(p,path,sizeof(p));squared=(float)((double)radius*radius);
 dx=(double)goal[0]-C1PFFloat(p,0x3c8);dy=(double)goal[1]-C1PFFloat(p,0x3cc);
 z=(float)((double)goal[2]-C1PFFloat(p,0x3d0));
 if(dy*dy+dx*dx>squared||(double)z*z>6400){*accepted=0;return 1;}
 for(i=count-2;i>=0;i--){
  unsigned o=28*i;
  dx=(double)goal[0]-C1PFFloat(p,o);dy=(double)goal[1]-C1PFFloat(p,o+4);
  z=(float)((double)goal[2]-C1PFFloat(p,o+8));
  distance=dy*dy+dx*dx-squared;
  if(distance<=0&&(double)z*z<=6400)continue;
  if((float)distance>0){
   double dot=dy*C1PFFloat(p,o+16)+dx*C1PFFloat(p,o+12);
   double value=dot*dot-(float)distance;
   double inv,first;
   if(value<0&&value>-.001f)value=0;
   if(value<0||C1PFFloat(p,o+20)<=0)return 0;
   inv=1.0/C1PFFloat(p,o+20);
   first=(-dot-sqrt(value))*inv;
   offset=(float)(first<-.001f?(sqrt(value)-dot)*inv:first);
  }
  if(fabsf(z)>80){
   double height=(double)C1PFFloat(p,o+36)-C1PFFloat(p,o+8);
   double vertical;
   if(!height)return 0;
   vertical=((double)z-(z>0?80:-80))/height;
   if(offset<vertical)offset=(float)vertical;
  }
  if(!isfinite(offset))return 0;
  if(offset<=.001f){C1PGShift(p,i);break;}
  if(i==C1PFShort(p,0x388))C1PGSubtract(p,(double)offset*C1PFFloat(p,o+20));
  if(offset>=.999f||i==C1PFShort(p,0x386)-1){C1PGShift(p,i+1);break;}
  C1PGShift(p,i);C1PFSetWord(p,24,UINT32_MAX);
  for(k=0;k<12;k+=4){
   double base=C1PFFloat(p,k);
   double delta=(double)C1PFFloat(p,k+28)-base;
   if(k==8)delta=(float)delta;
   C1PFSetFloat(p,k,(float)(base+(double)offset*delta));
  }
  length=C1PGLength(p,28);
  diff=(float)((double)C1PFFloat(p,20)-length);
  C1PFSetFloat(p,20,length);memcpy(p+0x38c,p,12);
  C1PFSetWord(p,0x3b8,C1PFWord(p,0x3b8)&~4u);C1PFSetWord(p,0x3d4,0);
  if(!C1PFShort(p,0x388))C1PGSubtract(p,diff);
  if(C1PFShort(p,0x380)==2){
   length=C1PGLength(p,0x3c8);C1PFSetFloat(p,0x3c4,length);
   if(!length){
    C1PFSetFloat(p,0x3d0,C1PFFloat(p,8));C1PFSetShort(p,0x380,1);
    C1PFSetShort(p,0x384,0);C1PFSetShort(p,0x388,0);C1PFSetWord(p,0x3b4,0);
   }
  }
  break;
 }
 if(!C1PFData(p,goal))return 0;
 memcpy(path,p,sizeof(p));*accepted=1;return 1;
}
/* 61300 tests one point per think, starting at the moving end.
 * A clear point after a two-point step requires one test back toward
 * the actor before choosing the new goal. */
typedef int (*C1PGTrace)(void*ctx,const float eye[3],int*visible);
static int C1PGSight(unsigned char*path,const float*origin,int*point,int*step,
 C1PGTrace trace,void*ctx,int*pending){
 int count,index,current,seen=-1;
 float eye[3];
 if(!path||!origin||!point||!step||!trace||!pending||
    !C1PFData(path,origin))return 0;
 count=C1PFShort(path,0x380);
 if(*point<0||*point>count+1||(*step!=-2&&*step!=-1&&*step!=1)||
    (*step==-1&&*point!=1))return 0;
 index=*point+*step;
 if(index<0||index>=count)return 0;
 current=index==count-1;
 memcpy(eye,path+(current?0x3c8:index*28),12);
 eye[2]=(float)((double)eye[2]+64);
 if(!C1MMP14_Vec(eye)||!trace(ctx,eye,&seen)||(unsigned)seen>1)return 0;
 if(seen&&*step==-2&&!current){
  *point=index;*step=1;*pending=1;return 1;
 }
 if(seen||*step==1){
  C1PGShift(path,seen?index:*point);
 }else if(!index){
  if(!C1PFRetire(path,path,origin))return 0;
  C1PFSetWord(path,0x380,0);
 }else{
  *point=index;if(index==1)*step=-1;
  *pending=1;return 1;
 }
 *pending=0;return 1;
}
#endif
