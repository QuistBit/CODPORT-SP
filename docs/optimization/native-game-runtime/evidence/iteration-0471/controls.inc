/* Only an unclocked record can be admitted in this component. */
typedef struct {int used;cod1ActorLease_t lease;uint64_t runtime,catalog;} C1GARecord;
static C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];
static struct {uint64_t epoch,revision;} cod1ScriptedResources;
static struct {int busy;} cod1ControllerOperation,cod1GenericOperation,cod1NormalOperation,cod1NormalUpdate,actorStop;
static void *cod1FaceFrameOperation;
static int ActorScriptedReady(uint64_t e){return e&&e==cod1ScriptedResources.epoch;}
static int ActorRecordClockState(const C1GARecord *g){return -1;}
