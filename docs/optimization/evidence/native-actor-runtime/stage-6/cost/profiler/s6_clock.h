#ifndef S6_COST_H
#define S6_COST_H
#define S6_ACTOR 1
#define S6_VM 2
#define S6_REQUEST 4
#define S6_NATIVE 8
enum {S6_OTHER,S6_AI,S6_MOTION,S6_TREE,S6_XANIM,S6_DOBJ,S6_COLLISION,S6_NOTES,S6_OWNER,S6_PUBLISH,S6_LOG,
      S6_RUN,S6_CALL,S6_ARGV,S6_NATIVE_BODY,S6_EVENT,S6_GC,S6_COW,S6_INTERN,S6_FRAME,S6_LOCAL,S6_VALUE,S6_PHASE,S6_GUARD,S6_GUARD_MAIN,S6_GUARD_PREFIX,S6_CTL_SOURCE,S6_CTL_RUNTIME,S6_CTL_REGISTRY,S6_ROOT_CACHE,S6_COUNT};
typedef struct { int kind,actor,native,entered;const char *request;long long start; } S6Scope;
enum {S6_PATH_OTHER,S6_PATH_MAIN,S6_PATH_PREFIX};
extern int S6ControllerPath;
extern int S6Active;
extern const char *S6Request;
S6Scope S6Enter(int kind,int flags,const char *name,int descriptor,const char *body);
void S6Leave(S6Scope s);
void S6RootBegin(int now);
void S6RootEnd(void);
#endif
