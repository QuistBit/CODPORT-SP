/* Large wings, canopies and other bind poses cannot be encoded at 1/64
 * in signed shorts. If any level needs float vertices, use float throughout
 * so that R_BackupModels always sees C1_FLOAT_IDENT on the base header.
 * Vertices and indices are owned by the map hunk. */
static md3Header_t *R_Cod1FloatWorld(const model_t *mod, const xm14Model *model,
                                    const cod1WorldLevel_t *level) {
    const xm14Mesh *mesh = &level->mesh;
    md3Header_t *h;
    md3Frame_t *frame;
    cod1FloatSurface_t *out;
    size_t bytes = sizeof(cod1WorldHeader_t) + sizeof(*frame), stride[XM14_SURFS];
    int i, j;
    for (i = 0; i < mesh->ns; ++i) {
        const xm14Surface *s = mesh->s + i;
        stride[i] = sizeof(*out) + s->nv * sizeof(c1aa14Vertex_t) + s->nt * 3 * sizeof(unsigned short);
        stride[i] = (stride[i] + 7u) & ~(size_t)7u;
        bytes += stride[i];
    }
    h = R_Cod1WorldHeader(mod, model, mesh, C1_FLOAT_IDENT, (int)bytes, &frame);
    out = (cod1FloatSurface_t *)((byte *)h + h->ofsSurfaces);
    for (i = 0; i < mesh->ns; ++i) {
        const xm14Surface *s = mesh->s + i;
        md3Surface_t *layout = &out->layout;
        c1aa14Vertex_t *vertices = (c1aa14Vertex_t *)(out + 1);
        unsigned short *indices = (unsigned short *)(vertices + s->nv);
        layout->numFrames = 1;
        layout->numShaders = 1;
        layout->numVerts = s->nv;
        layout->numTriangles = s->nt;
        Com_sprintf(layout->name, sizeof(layout->name), "cod1_world_%d", i);
        layout->ofsShaders = (int)((byte *)&out->material - (byte *)layout);
        layout->ofsEnd = (int)stride[i];
        out->material = level->material[i];
        out->geometry.surfaceType = SF_COD1_ACTOR_GEOMETRY;
        out->geometry.numVerts = s->nv;
        out->geometry.numIndexes = s->nt * 3;
        out->geometry.verts = vertices;
        out->geometry.indexes = indices;
        memcpy(indices, s->idx, s->nt * 3 * sizeof(*indices));
        for (j = 0; j < s->nv; ++j) {
            VectorCopy(s->v[j].xyz, vertices[j].xyz);
            VectorCopy(s->v[j].normal, vertices[j].normal);
            memcpy(vertices[j].uv, s->v[j].uv, sizeof(vertices[j].uv));
            AddPointToBounds(vertices[j].xyz, frame->bounds[0], frame->bounds[1]);
        }
        out = (cod1FloatSurface_t *)((byte *)out + stride[i]);
    }
    frame->radius = RadiusFromBounds(frame->bounds[0], frame->bounds[1]);
    return h;
}
