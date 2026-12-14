/* Local evaluation of one published six-word pose. The owning snapshot
 * and its publication clock remain outside this numeric operation.
 * active support (disabled!=0) still participates in client pose creation. */
static __declspec(noinline) void SampleHalfAngle(float degrees,float *s,float *c){
 unsigned bits=0x3c0efa35;float factor,radians,cosine,sine;
 memcpy(&factor,&bits,4);radians=(float)((double)degrees*factor);
 __asm {
  fld radians
  fsincos
  fstp dword ptr cosine
  fstp dword ptr sine
 }
 *s=sine;*c=cosine;
}
static int EvaluateClientPose(c1apr14State_t*copy,int now,int claimed,float out[8]){
 float f,q[8]={0},x,y,u,v;
 if(!copy->disabled&&!C1APR14_Active(copy,now))return 0;
 if(!claimed)return 1;
 f=(float)C1APR14_Fraction(copy,now);
 SampleHalfAngle((float)((double)f*copy->bodyPitch),&y,&v);
 if(copy->disabled){
  SampleHalfAngle((float)((double)f*copy->feetPitch),&x,&u);
  q[0]=(float)((double)v*x+0.0);
  q[1]=(float)((double)u*y+0.0);
  q[2]=(float)(0.0-(double)x*y+0.0);
  q[3]=(float)((double)v*u+0.0);
 }else{q[1]=y;q[3]=v;}
 q[7]=(float)((double)f*copy->height);
 memcpy(out,q,sizeof(q));
 return 2;
}
