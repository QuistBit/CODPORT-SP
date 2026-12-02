static void QA_CountGeometry(const cod1TurretActorSubmission_t *snapshot,const cod1TurretActorModel_t *m){
    static struct {const cnSourceSurface_t *surfs; unsigned count,weights;} cache[2048];
    unsigned p,j,k;
    for(p=0;p<m->resource->partCount;p++){
        int lod=snapshot->levels[p];c1aa14MeshView_t mesh;unsigned h,weights,step;
        if(lod<0||!C1AA14_MeshView(&m->resource->part[p],lod,&mesh))continue;
        LODQA_Add(12+lod,1);
        h=((uintptr_t)mesh.surfaces>>4)&2047;
        for(step=0;step<2048;step++,h=(h+1)&2047){
            if(cache[h].surfs==mesh.surfaces && cache[h].count==mesh.count)break;
            if(!cache[h].surfs){
                cache[h].surfs=mesh.surfaces;cache[h].count=mesh.count;weights=0;
                for(j=0;j<mesh.count;j++)for(k=0;k<mesh.surfaces[j].numVerts;k++)weights+=mesh.surfaces[j].verts[k].numWeights;
                cache[h].weights=weights;break;
            }
        }
        if(step<2048)LODQA_Add(11,cache[h].weights);
    }
}
