/* Controlled service responses only in the probe translation unit.
   actor_look, Session clocks and the physical Actor have production code. */
static int test_prep(C1ALCall*,C1ActorPoseRead*);
static int test_matrix(C1ALCall*,const char*,float*);
static int test_trace(const cod1LocationTraceRequest_t*,cod1LocationTraceResult_t*);
static int test_area(const cod1SpatialAreaQuery_t*,int*,int,int*);
static unsigned test_revision(void);
static int test_find(const char*);
static const cwDef_t *test_get(int);
#define ActorLookPrepareQuery test_prep
#define ActorLookTagMatrix test_matrix
#define trap_Cod1LocationTrace test_trace
#define trap_Cod1SpatialArea test_area
#define CW_RegistryRevision test_revision
#define CW_Find test_find
#define CW_Get test_get
