/* GAME 20063010. Read signed cursors and round once at the caller's
 * AddFloat. +3C4 replaces the first retained leg only at count - 2. */
static int ActorFloatRouteLength(const unsigned char*p,float*out){
 int count=C1PFShort(p,0x380),low,high,j;
 double total;
 if(!count){*out=0;return 1;}
 low=C1PFShort(p,0x386);high=C1PFShort(p,0x388);
 if(count<1||count>32||low<0||low>=count||high<low||high>=count)return 0;
 total=(double)C1PFFloat(p,0x3b4)+C1PFFloat(p,0x3ac);
 if(high!=low){
  j=high-1;
  if(j==count-2){total+=C1PFFloat(p,0x3c4);--j;}
  for(;j>=low;--j)total+=C1PFFloat(p,28*j+20);
 }
 if(!isfinite(total)||total<0||total>FLT_MAX)return 0;
 *out=(float)total;
 return 1;
}
/* GAME 20068F40. +278 is a 3D velocity. The threshold is strictly
 * greater than one. With a path, +70C is the current horizontal aim. */
static int ActorFloatRouteAngle(int count,const float aim[2],const float velocity[3],float yaw,float*out){
 double a,b,c;
 float heading,delta;
 if(count>0){a=aim[0];b=aim[1];}
 else{
  c=velocity[2];b=velocity[1];a=velocity[0];
  if(!isfinite(a)||!isfinite(b)||!isfinite(c))return 0;
  if(!((a*a+b*b)+c*c>1.0)){*out=0;return 1;}
 }
 if(!isfinite(a)||!isfinite(b)||!isfinite(yaw))return 0;
 /* The QWORD divisor at GAME 2009A288 is exactly promoted binary32 pi. */
 heading=(a==0.0&&b==0.0)?0.0f:(float)(atan2(b,a)*180.0/3.1415927410125732421875);
 if(heading<0)heading+=360.0f;
 delta=heading-yaw;
 while(delta>180.0f){float prior=delta;delta-=360.0f;if(delta==prior)return 0;}
 while(delta< -180.0f){float prior=delta;delta+=360.0f;if(delta==prior)return 0;}
 *out=delta;return 1;
}
