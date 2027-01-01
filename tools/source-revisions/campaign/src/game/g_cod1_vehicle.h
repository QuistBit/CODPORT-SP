#ifndef G_COD1_VEHICLE_H
#define G_COD1_VEHICLE_H
#include "g_cod1_entity_host.h"
int G_Cod1VehicleOriginField(const GscEntityRef *,const float [3]);
int G_Cod1VehicleScriptSnapshot(const GscEntityRef *,GscTreeModel *,float *);
int G_Cod1VehicleScriptHealth(const GscEntityRef *,int,GscStringCastValue *,
    const GscStringCastValue *,int (*)(void *),void *);
int G_Cod1VehicleScriptTree(const GscEntityRef *,GscTreeModel *);
int G_Cod1VehicleScriptTag(const GscEntityRef *,const GscTreeModel *,const char *,int,cod1ScriptTagResult_t *);
/* Synchronous private edit of a copied list. The edit revalidates the
 * physical owner after every registration call. */
typedef int (*cod1VehiclePartEdit_t)(void *,cod1ScriptParts_t *,int (*)(void *),void *);
int G_Cod1VehicleChangeParts(const GscEntityRef *,cod1VehiclePartEdit_t,void *,
                             int (*)(void *),void *,char *,size_t);
int G_Cod1VehiclePartsRelink(const GscEntityRef *,const GscTreeModel *,const GscTreeModel *,unsigned);
int G_Cod1VehicleSetModel(const GscEntityRef *,const char *,char *,size_t);
int G_Cod1VehicleMapCleanup(void);
int G_Cod1VehicleBeforeFree(const GscEntityRef*);
/* Ordinary G_FreeEntity phases: entry, unlinked, resources retired, memset. */
int G_Cod1VehicleFreePhase(const GscEntityRef*,int);
int G_Cod1VehicleHandoffCurrent(const GscEntityRef*);
int G_Cod1VehicleEntityHandoff(const GscEntityRef*);
int G_Cod1VehicleBodyPublished(const GscEntityRef*);
int G_Cod1VehicleScriptBody(const GscEntityRef*);
int G_Cod1VehicleDeleteBody(const GscEntityRef*,const GscEntityRef*,int released);
int G_Cod1VehicleBodyTag(const GscEntityRef *,const GscTreeModel *,const char *,int,cod1ScriptTagResult_t *);
int G_Cod1VehicleThreadCurrent(const GscEntityRef*,uint64_t);
int G_Cod1VehicleThreadRead(const GscEntityRef*,GscEntityExecutionCertificate*);
#endif
