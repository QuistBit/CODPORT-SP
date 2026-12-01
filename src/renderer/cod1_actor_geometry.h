#ifndef COD1_ACTOR_GEOMETRY_H
#define COD1_ACTOR_GEOMETRY_H
/* CPU-skinned model-space payload. The frame arena owns both referenced
 * arrays. Numeric API and renderer descriptors share only this vertex layout. */
typedef struct {float xyz[3],normal[3],uv[2];} c1aa14Vertex_t;
#endif
