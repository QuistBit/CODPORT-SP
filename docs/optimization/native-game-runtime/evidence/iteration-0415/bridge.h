/* Test-only synchronous adapter. Resource addresses stay in the paired
 * component and are never passed through an ENGINE syscall. */
#include "normal.h"
typedef struct {
    cod1SpatialActorKey_t key;
    uint64_t topology,revision,definition,runtime,program,catalog;
    unsigned index;
} Access;
typedef struct {c1asr14Record_t value; int present;} Record;
typedef struct {char name[128],payload[128]; unsigned resume;float used;} Step;
extern int issue(const Access *,const EntityCatalog *,int,Record *,NormalStart *,const char *);
extern int advance(const Access *,const EntityCatalog *,int,int,Step *);
extern int present(const Access *,int);
