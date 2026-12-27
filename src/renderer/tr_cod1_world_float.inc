/* Large wings, canopies and other bind poses cannot be encoded at 1/64
 * in signed shorts. Do not clamp, shrink the model or pick a lower LOD.
 * Keep frame-local pointers out of this persistent model: both arrays are
 * owned by the map hunk. The model cache skips this pointer-bearing block. */
static qboolean R_Cod1FloatWorld(model_t *mod,const xm14Model *model,const xm14Mesh *mesh) {
    md3Header_t *h;
    md3Frame_t *frame;
    cod1FloatSurface_t *out;
    char path[MAX_QPATH];
    size_t bytes=sizeof(*h)+sizeof(*frame),stride[XM14_SURFS];
    int i,j;
    if (mesh->ns<1 || mesh->ns>XM14_SURFS) return qfalse;
    for (i=0;i<mesh->ns;i++) {
        const xm14Surface *s=mesh->s+i;
        if (!s->v || !s->idx || s->nv<1 || s->nv>XM14_VERTS || s->nt<1 ||
            s->nt>XM14_TRIS || s->nv>=SHADER_MAX_VERTEXES || 3*s->nt>=SHADER_MAX_INDEXES ||
            !CW_ViewPath(path,model->skin[0][i],"skins/",0)) return qfalse;
        for (j=0;j<3*s->nt;j++) if (s->idx[j]>=s->nv) return qfalse;
        stride[i]=sizeof(*out)+s->nv*sizeof(c1aa14Vertex_t)+s->nt*3*sizeof(unsigned short);
        stride[i]=(stride[i]+7u)&~(size_t)7u;
        bytes+=stride[i];
    }
    if (bytes>0x7fffffffu) return qfalse;
    h=(md3Header_t *)ri.Hunk_Alloc((int)bytes,h_low);
    memset(h,0,bytes);
    h->ident=C1_FLOAT_IDENT; h->version=MD3_VERSION;
    Q_strncpyz(h->name,mod->name,sizeof(h->name));
    h->numFrames=1; h->numSurfaces=mesh->ns;
    h->ofsFrames=sizeof(*h);
    h->ofsTags=h->ofsSurfaces=sizeof(*h)+sizeof(*frame);
    h->ofsEnd=(int)bytes;
    frame=(md3Frame_t *)((byte *)h+h->ofsFrames);
    ClearBounds(frame->bounds[0],frame->bounds[1]);
    out=(cod1FloatSurface_t *)((byte *)h+h->ofsSurfaces);
    for (i=0;i<mesh->ns;i++) {
        const xm14Surface *s=mesh->s+i;
        md3Surface_t *layout=&out->layout;
        c1aa14Vertex_t *vertices=(c1aa14Vertex_t *)(out+1);
        unsigned short *indices=(unsigned short *)(vertices+s->nv);
        shader_t *shader;
        layout->numFrames=1; layout->numShaders=1;
        layout->numVerts=s->nv; layout->numTriangles=s->nt;
        Com_sprintf(layout->name,sizeof(layout->name),"cod1_world_%d",i);
        layout->ofsShaders=(int)((byte *)&out->material-(byte *)layout);
        layout->ofsEnd=(int)stride[i];
        CW_ViewPath(path,model->skin[0][i],"skins/",0);
        Q_strncpyz(out->material.name,path,sizeof(out->material.name));
        shader=R_FindShader(path,LIGHTMAP_NONE,qtrue);
        out->material.shaderIndex=shader->defaultShader?0:shader->index;
        out->geometry.surfaceType=SF_COD1_ACTOR_GEOMETRY;
        out->geometry.numVerts=s->nv; out->geometry.numIndexes=s->nt*3;
        out->geometry.verts=vertices; out->geometry.indexes=indices;
        memcpy(indices,s->idx,s->nt*3*sizeof(*indices));
        for (j=0;j<s->nv;j++) {
            VectorCopy(s->v[j].xyz,vertices[j].xyz);
            VectorCopy(s->v[j].normal,vertices[j].normal);
            memcpy(vertices[j].uv,s->v[j].uv,sizeof(vertices[j].uv));
            AddPointToBounds(vertices[j].xyz,frame->bounds[0],frame->bounds[1]);
        }
        out=(cod1FloatSurface_t *)((byte *)out+stride[i]);
    }
    frame->radius=RadiusFromBounds(frame->bounds[0],frame->bounds[1]);
    mod->type=MOD_MESH; mod->numLods=1; mod->dataSize=(int)bytes;
    for (i=0;i<MD3_MAX_LODS;i++) mod->md3[i]=i?NULL:h;
    return qtrue;
}
