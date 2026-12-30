/* ENGINE 478FC0 binds the last channel of a name to its first physical
 * occurrence. A missing channel does not contribute to any physical bone.
 * This differs from a tag lookup. Here the script DObj owns one model. */
static int CDS_Map(const c1dtTopology_t *top,const c1ab14Clip_t *body,unsigned char *map) {
    unsigned i,j;
    unsigned char staged[128],used[128]={0};
    const c1dtModel_t *model;
    const c1mrSkeleton_t *s;
    if (!map || !top || top->modelCount!=1 || !top->boneCount || top->boneCount>=128 ||
        !body || body->magic!=C1AB14_MAGIC || !body->bones || body->bones>=128) return 0;
    model=top->models;
    if (!model->resource || model->firstBone || model->boneCount!=top->boneCount ||
        !C1DT_ResourceValid(model->resource)) return 0;
    s=&model->resource->skeleton;
    if (s->boneCount!=top->boneCount) return 0;
    memset(staged,127,body->bones);
    for (i=body->bones;i>0;--i) {
        char lower[C1MR_NAME_MAX];
        const char *name=body->bone[i-1].name;
        for (j=0;j<sizeof(body->bone[0].name) && j<sizeof(lower);++j) {
            unsigned c=(unsigned char)name[j];
            if (c>=128) return 0;
            lower[j]=(char)(c>='A' && c<='Z'?c+32:c);
            if (!c) break;
        }
        if (!j || j==sizeof(body->bone[0].name) || j==sizeof(lower)) return 0;
        for (j=0;j<s->boneCount;++j) {
            if (strcmp(s->boneName[j],lower)) continue;
            if (!used[j]) {
                used[j]=1;
                staged[i-1]=(unsigned char)j;
            }
            break;
        }
    }
    memcpy(map,staged,body->bones);
    return 1;
}
