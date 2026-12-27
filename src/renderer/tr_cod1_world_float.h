/* This identifier is internal and never accepted from an MD3 file.
 * The header keeps the existing single-frame bounds and shader selection.
 * The immutable payload uses the same float primitive as skeletal poses. */
#ifndef TR_COD1_WORLD_FLOAT_H
#define TR_COD1_WORLD_FLOAT_H
#define C1_FLOAT_IDENT 0x43314647
typedef struct {
    md3Surface_t layout;
    md3Shader_t material;
    srfCod1ActorGeometry_t geometry;
} cod1FloatSurface_t;
#endif
