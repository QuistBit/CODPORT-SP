static void resourceCases(const char *path) {
    typedef struct { uint32_t groups, primitives, bones, bytes, rays; } FileModel;
    FILE *file=0;
    FileModel spec;
    float bones[C1DT_MAX_BONES][16]={0};
    unsigned char *data;
    c1mrResource_t source={0};
    svC1ModelCollision_t *geometry;
    unsigned i,j;
    assert(!fopen_s(&file,path,"rb") && file);
    assert(fread(&spec,sizeof(spec),1,file)==1 && spec.bones<C1DT_MAX_BONES);
    data=malloc(spec.bytes);
    assert(data && fread(data,spec.bytes,1,file)==1);
    source.skeleton.boneCount=spec.bones;
    source.model.collisionGroupCount=spec.groups;
    source.model.collisionPrimitiveCount=spec.primitives;
    geometry=SV_C1CollisionCreate(data,spec.bytes,0,&source);
    assert(geometry && geometry->surfacesValid);
    free(data);
    for (i=0;i<spec.bones;++i)
        for (j=0;j<4;++j)
            bones[i][j*5]=1;
    for (i=0;i<spec.rays;++i) {
        C1LocationVisit work={0};
        unsigned int bits;
        assert(fread(work.start,sizeof(work.start),1,file)==1);
        assert(fread(work.end,sizeof(work.end),1,file)==1);
        work.mask=0x0280e091;
        work.fraction=1;
        work.bone=-1;
        assert(CD_LocationSurfaces(geometry,0,bones,&work));
        memcpy(&bits,&work.fraction,sizeof(bits));
        printf("%d %08x %u\n",work.bone,bits,work.surfaceFlags);
    }
    assert(fclose(file)==0);
    SV_C1CollisionRelease(geometry);
}
