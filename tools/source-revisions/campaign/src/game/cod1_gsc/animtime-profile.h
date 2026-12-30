#ifndef R243_ANIMTIME_PROFILE_H
#define R243_ANIMTIME_PROFILE_H
#include <string.h>
/* Explicit typed animation query. Reply is the original stored float32 phase. */
#define R243_ANIMTIME_METHOD 1504
typedef struct {
 GscEntityRef entity;uint64_t program,runtime,catalog,task,call;
 int now;GscAnimationLengthRequest animation;
} R243AnimTimeRequest;
typedef struct {uint32_t bits;} R243AnimTimeReply;
typedef struct {
 void*user;int(*validate)(void*,const GscEntityRef*);
 int(*query)(void*,const R243AnimTimeRequest*,R243AnimTimeReply*,char*,size_t,int(*)(void*),void*);
} R243AnimTimeHost;
int R243ProgramSelectAnimTime(GscProgram*);
int R243RuntimeSelectAnimTime(GscRuntime*,const R243AnimTimeHost*);
int R243AnimTimeExactCallCurrent(const R243AnimTimeRequest*,int(*)(void*),void*);
int R243AnimTimeValidationRefCurrent(const GscEntityRef*);
int R243AnimTimeNativeBuffersCurrent(const R243AnimTimeRequest*,const R243AnimTimeReply*,const char*,size_t,int(*)(void*),void*);
int R243AnimTimeSessionBuffersCurrent(const R243AnimTimeRequest*,const R243AnimTimeReply*,const char*,size_t,int(*)(void*),void*);
const R243AnimTimeHost*R243GameAnimTimeHost(void);
int R243GameAnimTimeMapCertificate(GscMapExecutionCertificate*);
int R243GameAnimTimeComponentTarget(char*,size_t,GscEntityRef*);
const GscEntityHost*G_Cod1EntityHost(void);
int R243AnimTimeSessionHostTimeCurrent(const R243AnimTimeRequest*,int);
struct GscSession;
/* Borrowed only for a synchronous map read. No command, frame permit,
 * clock ownership, playback rights or persistent entity pointers. */
typedef struct {
 const R243AnimTimeRequest *request;
 R243AnimTimeReply *reply;
 char *error;size_t cap;
 int(*current)(void*);void *context;
 uint64_t serial;
 int host;
} Cod1TimeRead;
typedef struct {
 uint64_t source,definition;
 unsigned declared,index,parent,nodes;
} Cod1TimeView;
static int Cod1ValidPhase(uint32_t bits){
 return bits<=UINT32_C(0x3f800000)||bits==UINT32_C(0x80000000);
}
Cod1TimeView Cod1VMTimeView(const GscRuntime*,const GscAnimationCatalog*,GscMapExecutionCertificate,
 const R243AnimTimeRequest*,int(*)(void*),void*,int,uint32_t);
Cod1TimeView Cod1SessionTimeView(struct GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 const GscActorPresenceHost*,const Cod1TimeRead*,int,uint32_t);
int Cod1SessionTimeTake(const Cod1TimeRead*);
int Cod1SessionTimeValidate(const Cod1TimeRead*);
const R243AnimTimeHost*Cod1GameMapTimeHost(void);
int gsc_session_select_r243_animtime(struct GscSession*,const R243AnimTimeHost*,char*,size_t);
#endif
