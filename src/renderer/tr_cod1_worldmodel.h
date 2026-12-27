/* World XModels share one bind skeleton across their authored mesh levels.
 * The viewmodel baker has separate path, animation and material rules. */
#include "tr_cod1_world_float.h"

typedef struct {
    xm14Mesh mesh;
    md3Shader_t material[XM14_SURFS];
    int wide;
} cod1WorldLevel_t;

/* Original paths include spaces in LOD names, parentheses in equipment,
 * and '#' in skin files. Keep them intact and reject non-relative names. */
static int R_Cod1WorldPath(char *out, size_t capacity, const char *prefix, const char *value) {
    size_t n = strlen(prefix);
    const unsigned char *p;
    if (!strncmp(value, prefix, n)) value += n;
    if (!*value || *value == '/' || strstr(value, "..") || strstr(value, "//") ||
        n + strlen(value) >= capacity) return 0;
    for (p = (const unsigned char *)value; *p; ++p) {
        if ((*p >= 'a' && *p <= 'z') || (*p >= 'A' && *p <= 'Z') ||
            (*p >= '0' && *p <= '9') || strchr("_-.@#/() ", *p)) continue;
        return 0;
    }
    strcpy(out, prefix);
    strcat(out, value);
    return 1;
}

static int R_Cod1WorldRead(const char *prefix, const char *name, void **raw) {
    char path[128];
    *raw = NULL;
    if (!R_Cod1WorldPath(path, sizeof(path), prefix, name)) return 0;
    return ri.FS_ReadFile(path, raw);
}

static int R_Cod1WorldLevel(const xm14Model *model, const cv14Skeleton *sk,
                            int lod, cod1WorldLevel_t *level) {
    void *raw;
    int i, j, k, bytes = R_Cod1WorldRead("xmodelsurfs/", model->lod[lod], &raw);
    xm14Mesh *mesh = &level->mesh;
    int ok = bytes > 0 && raw && CV14_Mesh(raw, bytes, sk, mesh);
    if (raw) ri.FS_FreeFile(raw);
    if (!ok || mesh->ns != model->ns[lod]) return 0;
    for (i = 0; i < mesh->ns; ++i) {
        const xm14Surface *s = mesh->s + i;
        md3Shader_t *material = level->material + i;
        shader_t *shader;
        /* The v14 skinned reader accepts larger surfaces than XM14_Mesh.
         * The renderer's actual tessellation capacity bounds both paths. */
        if (s->nv >= SHADER_MAX_VERTEXES || 3 * s->nt >= SHADER_MAX_INDEXES ||
            !R_Cod1WorldPath(material->name, sizeof(material->name), "skins/", model->skin[lod][i])) return 0;
        for (j = 0; j < s->nv; ++j) {
            for (k = 0; k < 3; ++k) {
                float v = s->v[j].xyz[k];
                if (!(v >= -FLT_MAX && v <= FLT_MAX)) return 0;
                if (v < -512.0f || v >= 512.0f) level->wide = 1;
            }
        }
        shader = R_FindShader(material->name, LIGHTMAP_NONE, qtrue);
        if (!shader) return 0;
        if (shader->defaultShader) {
            ri.Printf(PRINT_DEVELOPER, "[XMODEL_LOD] missing shader=%s mesh=%s level=%d\n",
                      material->name, model->lod[lod], lod);
            if (lod) return 0;
        }
        material->shaderIndex = shader->defaultShader ? 0 : shader->index;
    }
    return 1;
}

/* CV14_Mesh limits each level to 64 surfaces of at most 3999 vertices
 * and 7999 triangles. Both packed sizes and their sum fit a signed int. */
static md3Header_t *R_Cod1WorldHeader(const model_t *mod, const xm14Model *model, const xm14Mesh *mesh,
                                     int ident, int bytes, md3Frame_t **frame) {
    cod1WorldHeader_t *header = ri.Hunk_Alloc(bytes, h_low);
    md3Header_t *h = &header->layout;
    memset(header, 0, bytes);
    memcpy(header->distance, model->distance, sizeof(header->distance));
    h->ident = ident;
    h->version = MD3_VERSION;
    Q_strncpyz(h->name, mod->name, sizeof(h->name));
    h->numFrames = 1;
    h->numSurfaces = mesh->ns;
    h->ofsFrames = sizeof(*header);
    h->ofsTags = h->ofsSurfaces = sizeof(*header) + sizeof(**frame);
    h->ofsEnd = bytes;
    *frame = (md3Frame_t *)((byte *)h + h->ofsFrames);
    ClearBounds((*frame)->bounds[0], (*frame)->bounds[1]);
    return h;
}

#include "tr_cod1_world_float.inc"

static md3Header_t *R_Cod1ShortWorld(const model_t *mod, const xm14Model *model,
                                    const cod1WorldLevel_t *level) {
    const xm14Mesh *mesh = &level->mesh;
    md3Header_t *h;
    md3Frame_t *frame;
    md3Surface_t *surf;
    int i, j, k, bytes = sizeof(cod1WorldHeader_t) + sizeof(*frame);
    for (i = 0; i < mesh->ns; ++i) bytes += R_CV14SurfaceSize(mesh->s + i);
    h = R_Cod1WorldHeader(mod, model, mesh, C1_WORLD_IDENT, bytes, &frame);
    surf = (md3Surface_t *)((byte *)h + h->ofsSurfaces);
    for (i = 0; i < mesh->ns; ++i) {
        const xm14Surface *s = mesh->s + i;
        md3Triangle_t *tri;
        md3St_t *st;
        md3XyzNormal_t *xyz;
        surf->ident = SF_MD3;
        surf->numFrames = 1;
        surf->numShaders = 1;
        surf->numVerts = s->nv;
        surf->numTriangles = s->nt;
        Com_sprintf(surf->name, sizeof(surf->name), "cod1_world_%d", i);
        surf->ofsShaders = sizeof(*surf);
        surf->ofsTriangles = surf->ofsShaders + sizeof(md3Shader_t);
        surf->ofsSt = surf->ofsTriangles + s->nt * sizeof(*tri);
        surf->ofsXyzNormals = surf->ofsSt + s->nv * sizeof(*st);
        surf->ofsEnd = R_CV14SurfaceSize(s);
        *(md3Shader_t *)((byte *)surf + surf->ofsShaders) = level->material[i];
        tri = (md3Triangle_t *)((byte *)surf + surf->ofsTriangles);
        st = (md3St_t *)((byte *)surf + surf->ofsSt);
        xyz = (md3XyzNormal_t *)((byte *)surf + surf->ofsXyzNormals);
        for (j = 0; j < s->nt; ++j)
            for (k = 0; k < 3; ++k) tri[j].indexes[k] = s->idx[j * 3 + k];
        for (j = 0; j < s->nv; ++j) {
            memcpy(st[j].st, s->v[j].uv, sizeof(st[j].st));
            for (k = 0; k < 3; ++k) xyz[j].xyz[k] = (short)(s->v[j].xyz[k] / MD3_XYZ_SCALE);
            xyz[j].normal = R_CV14Normal(s->v[j].normal);
            AddPointToBounds(s->v[j].xyz, frame->bounds[0], frame->bounds[1]);
        }
        surf = (md3Surface_t *)((byte *)surf + surf->ofsEnd);
    }
    frame->radius = RadiusFromBounds(frame->bounds[0], frame->bounds[1]);
    return h;
}

static qboolean R_LoadCod1WorldModel(model_t *mod, const char *name) {
    xm14Model *model = calloc(1, sizeof(*model));
    cv14Skeleton *sk = calloc(1, sizeof(*sk));
    cod1WorldLevel_t *level = calloc(3, sizeof(*level));
    cv14Pose bind = {0};
    cv14Transform root;
    int wide = 0, count, lod, bytes;
    qboolean ok = qfalse;
    void *raw = NULL;
    if (!model || !sk || !level) goto done;
    bytes = R_Cod1WorldRead("xmodel/", name, &raw);
    if (bytes <= 0 || !raw || !XM14_Model(raw, bytes, model)) goto done;
    ri.FS_FreeFile(raw);
    bytes = R_Cod1WorldRead("xmodelparts/", model->lod[0], &raw);
    if (bytes <= 0 || !raw || !CV14_Parts(raw, bytes, sk)) goto done;
    ri.FS_FreeFile(raw);
    raw = NULL;
    CV14_Identity(&root);
    CV14_ApplyPose(sk, &bind, &root);
    count = model->lod[2][0] ? 3 : model->lod[1][0] ? 2 : 1;
    for (lod = 0; lod < count; ++lod) {
        if (!R_Cod1WorldLevel(model, sk, lod, level + lod)) {
            ri.Printf(PRINT_DEVELOPER, "[XMODEL_LOD] unavailable model=%s mesh=%s level=%d\n",
                      name, model->lod[lod], lod);
            if (!lod) goto done;
            XM14_Free(&level[lod].mesh);
            continue;
        }
        wide |= level[lod].wide;
    }
    mod->type = MOD_MESH;
    mod->numLods = count;
    mod->dataSize = 0;
    for (lod = 0; lod < MD3_MAX_LODS; ++lod) {
        mod->md3[lod] = NULL;
        if (lod >= count || !level[lod].mesh.ns) continue;
        mod->md3[lod] = wide ? R_Cod1FloatWorld(mod, model, level + lod)
                             : R_Cod1ShortWorld(mod, model, level + lod);
        mod->dataSize += mod->md3[lod]->ofsEnd;
    }
    ok = qtrue;
done:
    if (raw) ri.FS_FreeFile(raw);
    if (level) for (lod = 0; lod < 3; ++lod) XM14_Free(&level[lod].mesh);
    free(level);
    free(model);
    free(sk);
    return ok;
}
