/* Internal Win32 ENGINE state. No VM, GAME or wire layout changes. */
#ifndef COD1_AMBIENT_WARM_H
#define COD1_AMBIENT_WARM_H
#include "cod1_sound_catalog.h"
typedef struct {
    void *stream;
    char path[MAX_OSPATH],partial[MAX_OSPATH];
} cod1WarmFile_t;
int FS_Cod1WarmTables(cod1AliasCatalog_t *out);
int FS_Cod1WarmInput(const char *path,unsigned char **out,int limit);
int FS_Cod1WarmAbsent(const char *key);
int FS_Cod1WarmStage(cod1WarmFile_t *file,const char *key,const unsigned char *data,int size);
void FS_Cod1WarmDiscard(cod1WarmFile_t *file);
int FS_Cod1WarmPublish(cod1WarmFile_t *file,const char *key,int (*current)(const void *),const void *user);
#endif
