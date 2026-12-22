#ifndef R243_ACTOR_FLOAT_PROFILE_H
#define R243_ACTOR_FLOAT_PROFILE_H
#include <stdint.h>
#define R243_ACTOR_FLOAT_PATH 1502
#define R243_ACTOR_FLOAT_ENEMY 1503
#define COD1_ACTOR_MOTION_ANGLE 1550
typedef struct {GscEntityRef entity;uint64_t program,runtime,catalog,task,call;int now;uint32_t method;} R243ActorFloatRequest;
enum { COD1_FLOAT_VALUE=1, COD1_FLOAT_UNDEFINED=2 };
typedef struct {uint32_t bits,kind;} R243ActorFloatReply;
typedef struct {void*user;int(*validate)(void*,const GscEntityRef*);int(*query)(void*,const R243ActorFloatRequest*,R243ActorFloatReply*,char*,size_t,int(*)(void*),void*);} R243ActorFloatHost;
static unsigned R243ActorFloatMask(unsigned method){return method==R243_ACTOR_FLOAT_PATH?1u:method==R243_ACTOR_FLOAT_ENEMY?2u:method==COD1_ACTOR_MOTION_ANGLE?4u:0u;}
/* Distances remain finite and nonnegative. A signed heading is bounded
 * by the native angle-subtraction result, including both half turns. */
static int ActorFloatReplyValid(unsigned method,R243ActorFloatReply reply){
 uint32_t bits=reply.bits,magnitude=bits&0x7fffffffu;
 if(reply.kind==COD1_FLOAT_UNDEFINED)return method==R243_ACTOR_FLOAT_ENEMY&&!bits;
 if(reply.kind!=COD1_FLOAT_VALUE||!R243ActorFloatMask(method))return 0;
 if(method==R243_ACTOR_FLOAT_ENEMY)return bits<=UINT32_C(0x4cbebc20);
 if(method==COD1_ACTOR_MOTION_ANGLE)return magnitude<=0x43340000u;
 return !(bits&0x80000000u) && magnitude<0x7f800000u;
}
int R243ProgramSelectActorFloat(GscProgram*,unsigned);
int R243RuntimeSelectActorFloat(GscRuntime*,const R243ActorFloatHost*);
int R243ActorFloatExactCallCurrent(const R243ActorFloatRequest*,int(*)(void*),void*);
int R243ActorFloatValidationRefCurrent(const GscEntityRef*);
unsigned Cod1ActorFloatValidationMethod(const GscEntityRef*);
int Cod1ActorFloatVMReadIdentity(const R243ActorFloatRequest*,int(*)(void*),void*);
int Cod1ActorFloatConsume(const R243ActorFloatRequest*,const R243ActorFloatReply*,const char*,size_t,int(*)(void*),void*,int);
int Cod1ActorFloatReadClose(const R243ActorFloatRequest*,int(*)(void*),void*);
int Cod1ActorFloatGraphBound(const R243ActorFloatRequest*,uint64_t,uint64_t,void(*)(uint64_t),GscMapExecutionCertificate,int);
int G_Cod1NodeGraphPathRead(const R243ActorFloatRequest*,uint64_t);
int G_Cod1ActorFloatPathCurrent(const R243ActorFloatRequest*,uint64_t,int);
int R243ActorFloatRuntimeMaskCurrent(const GscRuntime*,unsigned);
int R243ActorFloatNativeBuffersCurrent(const R243ActorFloatRequest*,const R243ActorFloatReply*,const char*,size_t,int(*)(void*),void*);
int R243ActorFloatSessionBuffersCurrent(const R243ActorFloatRequest*,const R243ActorFloatReply*,const char*,size_t,int(*)(void*),void*);
const R243ActorFloatHost*R243GameActorFloatHost(void);
int R243ActorFloatSessionHostTimeCurrent(const R243ActorFloatRequest*,int);
struct GscSession;
int gsc_session_select_r243_actor_float(struct GscSession*,const R243ActorFloatHost*,char*,size_t);
int gsc_session_select_r243_actor_float_methods(struct GscSession*,const R243ActorFloatHost*,unsigned,char*,size_t);
#endif
