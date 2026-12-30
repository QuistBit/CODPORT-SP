/* Internal GAME interface for the explicit render range vehicle exercise. */
#ifndef G_COD1_RENDER_VEHICLE_H
#define G_COD1_RENDER_VEHICLE_H
#include "g_cod1_vehicle.h"
typedef struct {
    const char *definition,*model,*occupant,*clip;
    int x,y,z,yaw;
} rtVehicleExample_t;

/* The range owns the selection. Only a supported, active E choice may
 * produce a non-null entry. The strings are constant fixture data. */
const rtVehicleExample_t *G_RenderTestVehicleSelection(void);
const char *G_RenderTestVehicleOpen(GscEntityRef *);
int G_RenderTestVehicleStep(const GscEntityRef *,int *settled);
int G_RenderTestVehicleClose(void);
#endif
