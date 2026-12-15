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
