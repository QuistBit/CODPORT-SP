/* C1V14Record+13C is a bank of six signed material indices. It is
 * distinct from the two arrays of suspension floats that precede it. */
_Static_assert(offsetof(C1V14Record,wheelSurface)==0x13c,"vehicle wheel materials");
_Static_assert(offsetof(C1V14Record,targetActive)==0x188,"controller target field");
static int C1V14_Wheels(int type){return type==0?4:type==1?6:0;}
static int C1V14_WheelIndex(int type,const char*name){
 static const char*const names[]={"front_left","front_right","back_left","back_right","middle_left","middle_right"};
 int count=C1V14_Wheels(type);
 if(name)for(int i=0;i<count;i++)if(!strcmp(name,names[i]))return i;
 return -1;
}
/* Only a supplied trace from the wheel owner can feed this stage. No
 * inferred contact from origin, ground material or the model name. */
static int C1V14_WheelContact(int type,unsigned i,float fraction,uint32_t flags,int32_t*out){
 if(!out||i>=(unsigned)C1V14_Wheels(type)||!isfinite(fraction)||fraction<0||fraction>1)return 0;
 *out=fraction<1?(int32_t)C1Surface14_Index(flags):0;
 return 1;
}
static const char*C1V14_WheelName(int32_t value){
 return value?C1Surface14_Name(value):"none";
}
/* GAME 40410 consumes the entity's speed, not the path target or
 * controller+188. Two binary32 operands have an exact PC53 product. */
static int C1V14_Mph(float speed,uint32_t*out){
 const uint32_t factor=0x3d68ba2e;
 uint32_t raw;
 unsigned char env[108];unsigned short cw=0x027f;
 if(!out)return 0;
 memcpy(&raw,&speed,4);
 if((raw&0x7fffffffu)>=0x7f800000u)return 0;
 __asm {
  fnsave env
  fldcw cw
  fld dword ptr speed
  fmul dword ptr factor
  fstp dword ptr raw
  frstor env
 }
 *out=raw;return 1;
}
