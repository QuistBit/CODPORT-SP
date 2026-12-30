/* Production map adapter. Only the ready-map input is controlled. */
#include "g_spawn.c"
GscEntityFieldHost campaign(void) {
    return Cod1CampaignFields();
}
void select_world(void) {
    g_cod1MapEntities = qtrue;
}
