/* Per-map GAME data for the local BSP viewer. Contains placements only. */
#ifndef G_COD1_RENDER_BSP_H
#define G_COD1_RENDER_BSP_H
typedef struct {
    int source, hasOrigin;
    vec3_t origin,angles;
    char classname[32];
} RT_BspPose;
typedef struct {
    int active,records,models;
    char map[MAX_QPATH];
    RT_BspPose start,brush[MAX_INLINE_MODELS];
} RT_BspState;
extern RT_BspState rtBsp;
int G_RenderBspStart(int restart);
int G_RenderBspIndex(const char *model);
#endif
