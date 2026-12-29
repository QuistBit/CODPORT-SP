#ifndef COD1_SOUND_CATALOG_H
#define COD1_SOUND_CATALOG_H
#include <stdint.h>
/* A single owner-thread GAME instance holds its decoded CSV buffer.
 * A standalone read always checks current bytes. A native frame invocation
 * may share the image established by its first read until an invalidation.
 * FS never stores a pointer to the GAME buffer. */
#define COD1_SOUND_CATALOG_API 0x43534101
#define G_COD1_ALIAS_TABLES 1054
#define G_COD1_ALIAS_WAVES 1055
#define C1SA_MEMBERS 16
#define C1SA_PATH 256
#define C1SA_WAVS 64
#define C1SA_BUDGET (1024u * 1024u)

typedef struct {
    char path[C1SA_PATH];
    unsigned offset, size;
} cod1AliasTable_t;

typedef struct {
    unsigned generation, count, used;
    cod1AliasTable_t csv[C1SA_MEMBERS];
    char decoded[C1SA_BUDGET];
} cod1AliasCatalog_t;

typedef struct {
    unsigned count;
    char path[C1SA_WAVS][C1SA_PATH];
} cod1AliasWaves_t;

int FS_Cod1AliasTables(cod1AliasCatalog_t *out, int bytes);
/* ENGINE private. The invocation is never supplied by a GAME argument. */
int FS_Cod1AliasTablesForCall(cod1AliasCatalog_t *out, int bytes, uint64_t invocation);
void FS_Cod1AliasInvalidateView(void);
int FS_Cod1AliasWaves(const cod1AliasWaves_t *in, int bytes);
int FS_Cod1AliasWavesForCall(const cod1AliasWaves_t *in, int bytes, uint64_t invocation);
int G_Cod1AcceptAliasCatalog(int marker, int tables, int waves);
int G_Cod1AliasCatalogActive(void);
int trap_Cod1AliasTables(cod1AliasCatalog_t *out, int bytes);
int trap_Cod1AliasWaves(const cod1AliasWaves_t *in, int bytes);
#endif
