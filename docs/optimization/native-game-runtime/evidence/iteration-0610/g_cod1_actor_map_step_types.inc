/* SELECT has returned. This storage is owned by the phase-six operation. */
#include "g_cod1_map_clock.h"
typedef struct {
 C1MCRequest frame;
 C1MCPrepared owner;
 c1XAnimTree_t before;
 C1NormalRecord record;
 const C1NormalRecord*address;
 uint64_t selection,aux;
 int mapped;
} C1MapControllerStep;
