#ifndef COD1_SOUND_CATALOG_H
#define COD1_SOUND_CATALOG_H
/* A single owner-thread GAME instance holds its decoded CSV buffer.
 * Each ENGINE read either establishes a new generation or proves equality
 * with the previous one using current bytes. The buffer is not retained by FS. */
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
int FS_Cod1AliasWaves(const cod1AliasWaves_t *in, int bytes);
int G_Cod1AcceptAliasCatalog(int marker, int tables, int waves);
int G_Cod1AliasCatalogActive(void);
int trap_Cod1AliasTables(cod1AliasCatalog_t *out, int bytes);
int trap_Cod1AliasWaves(const cod1AliasWaves_t *in, int bytes);
#endif
