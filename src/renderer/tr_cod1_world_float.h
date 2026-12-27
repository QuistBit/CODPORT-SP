/* This identifier is internal and never accepted from an MD3 file.
 * The header keeps the existing single-frame bounds and shader selection.
 * The immutable payload uses the same float primitive as skeletal poses. */
#ifndef TR_COD1_WORLD_FLOAT_H
#define TR_COD1_WORLD_FLOAT_H
#define C1_FLOAT_IDENT 0x43314647
#define C1_WORLD_IDENT 0x43315347

/* Both internal formats keep the v14 distance bands ahead of the frame.
 * Bytes referenced by offsets remain self-contained on the short path. */
typedef struct {
    md3Header_t layout;
    float distance[3];
} cod1WorldHeader_t;

typedef struct {
    md3Surface_t layout;
    md3Shader_t material;
    srfCod1ActorGeometry_t geometry;
} cod1FloatSurface_t;
#endif
