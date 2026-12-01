/* Offline component: historical bounds and exact CPU skinning on the same 98 transforms. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "cod1_actor_bounds575.h"
#include "cod1_actor_sealed14.h"

#define REQUIRE(x) do { if (!(x)) { fprintf(stderr, "bounds fixture line %d: %s\n", __LINE__, #x); exit(2); } } while (0)
static const char *const bodies[6] = {
    "character_airborne_101","character_airborne","character_airborne_101slvup",
    "character_airborne_101slvup","character_airborne_101slvup","character_airborne"
};

static void *Read(const char *dir,const char *name,size_t *length) {
    char path[260]; FILE *fp; long n; void *data;
    REQUIRE(snprintf(path,sizeof(path),"%s/%s",dir,name)>0);
    fp=fopen(path,"rb"); REQUIRE(fp);
    REQUIRE(!fseek(fp,0,SEEK_END)); n=ftell(fp); REQUIRE(n>0); rewind(fp);
    *length=(size_t)n; data=malloc(*length); REQUIRE(data && fread(data,*length,1,fp)==1);
    fclose(fp); return data;
}

static void BoundsPrint(const float b[2][3]) {
    int side,k;
    for(side=0;side<2;side++)for(k=0;k<3;k++)printf(" %.9g",b[side][k]);
}

static void VerifyLODMeshes(int row,const c1aa14Resource_t *r,const c1aa14Frame_t *pose) {
    unsigned part,lod,s,v,k;
    for(part=0;part<r->partCount;part++) {
        const c1aa14Part_t *source=r->part+part;
        cv14Skeleton posed=source->mesh.bind;
        cnSkinPose_t prepared;
        memcpy(posed.world,pose->world+pose->firstBone[part],posed.n*sizeof(*posed.world));
        REQUIRE(CN_SourcePrepareSkinPose(&posed,&prepared));
        for(lod=1;lod<3;lod++) {
            cnSourcePart_t mesh={0};
            size_t bytes; void *data; unsigned vertices=0,maxBone=0,weights=0;
            if(!source->model.lod[lod][0])continue;
            data=Read("xmodelsurfs",source->model.lod[lod],&bytes);
            REQUIRE(CN_SourceParseMesh(data,bytes,&source->mesh.bind,&mesh));
            REQUIRE(mesh.numSurfaces==source->model.ns[lod]);
            for(s=0;s<(unsigned)mesh.numSurfaces;s++) {
                const cnSourceSurface_t *surf=mesh.surfaces+s;
                REQUIRE(source->model.skin[lod][s][0]);
                for(v=0;v<(unsigned)surf->numVerts;v++) {
                    const cnSourceVertex_t *vertex=surf->verts+v; float xyz[3],normal[3]; unsigned w;
                    REQUIRE(CN_SourceSkinPrepared(vertex,&prepared,xyz,normal));
                    for(k=0;k<3;k++)REQUIRE(isfinite(xyz[k])&&isfinite(normal[k]));
                    for(w=0;w<vertex->numWeights;w++)
                        if(vertex->weight[w].bone>maxBone)maxBone=vertex->weight[w].bone;
                    weights+=vertex->numWeights;vertices++;
                }
            }
            printf("mesh %d %u %u %u %u %u %u %u\n",row,part,lod,mesh.numSurfaces,vertices,weights,maxBone,posed.n);
            CN_SourceFree(&mesh);free(data);
        }
    }
}

static void VerifyPrivate(const c1aa14Seal_t *seal,cv14Transform *bones,unsigned count,cnsArena_t *arena) {
    unsigned i,duplicate=count;
    cv14Transform saved=bones[0];
    /* External preflight and internal capture both refuse corrupt transforms on identical inputs. */
    bones[0].p[0]=NAN;
    REQUIRE(!C1AA14_TransformValid(bones));
    REQUIRE(!C1AA14_CaptureRegistered(seal,seal->resource,bones,count,arena,1));
    bones[0]=saved; bones[0].q[0]=4;
    REQUIRE(!C1AA14_TransformValid(bones));
    REQUIRE(!C1AA14_CaptureRegistered(seal,seal->resource,bones,count,arena,1));
    bones[0]=saved; bones[0].p[0]=1000001;
    REQUIRE(!C1AA14_TransformValid(bones));
    REQUIRE(!C1AA14_CaptureRegistered(seal,seal->resource,bones,count,arena,1));
    bones[0]=saved;
    for(i=0;i<count;i++) {
        REQUIRE(C1AA14_TransformValid(bones+i));
        if(seal->resource->topology.bones[i].duplicateBone>=0)duplicate=i;
    }
    REQUIRE(duplicate<count);
    /* The transforms remain individually valid; the separate duplicate rule must still reject. */
    bones[duplicate].p[0]+=1;
    REQUIRE(C1AA14_TransformValid(bones+duplicate));
    REQUIRE(!C1AA14_CaptureRegistered(seal,seal->resource,bones,count,arena,1));
    bones[duplicate]=bones[seal->resource->topology.bones[duplicate].duplicateBone];
    REQUIRE(!C1AA14_CaptureRegistered(seal,seal->resource,bones,count-1,arena,1));
    REQUIRE(!C1AA14_CaptureRegistered(seal,NULL,bones,count,arena,1));
    REQUIRE(!arena->used);
}

int main(int argc,char **argv) {
    FILE *poses; int row; unsigned i,k,s,v;
    REQUIRE(argc==2||(argc==3&&!strcmp(argv[2],"--lod-meshes"))); poses=fopen(argv[1],"rb"); REQUIRE(poses);
    for(row=0;row<6;row++) {
        const char *names[3]={bodies[row],"basehead_a_02","gear_US_helmet_net"};
        c1aa14PartInput_t inputs[3]={0}; char lod[3][XM14_NAME]; xm14Model meta;
        void *owned[3][3]; c1aa14Resource_t *r=NULL; c1aa14Seal_t seal={0}; c1aaBounds575_t old={0};
        cv14Transform bones[C1DT_MAX_BONES]; float place[6],metadata[2][3],legacy[2][3];
        c1aa14Frame_t *frame; cnsArena_t arena={0}; unsigned header[4],outside=0,nverts=0;
        REQUIRE(fread(header,sizeof(header),1,poses)==1 && header[0]==0x31444e42 && header[1]==(unsigned)row && header[3]==98);
        REQUIRE(fread(place,sizeof(place),1,poses)==1);
        for(i=0;i<header[3];i++) {
            REQUIRE(fread(bones[i].q,16,1,poses)==1 && fread(bones[i].p,12,1,poses)==1);
        }
        for(i=0;i<3;i++) {
            inputs[i].modelName=names[i];inputs[i].tag="";
            owned[i][0]=Read("xmodel",names[i],&inputs[i].modelBytes);inputs[i].model=owned[i][0];
            REQUIRE(XM14_Model(inputs[i].model,inputs[i].modelBytes,&meta));
            strcpy(lod[i],meta.lod[0]);inputs[i].partsName=lod[i];
            if(!i){memcpy(metadata[0],meta.bounds.mins,12);memcpy(metadata[1],meta.bounds.maxs,12);}
            owned[i][1]=Read("xmodelparts",lod[i],&inputs[i].partsBytes);inputs[i].parts=owned[i][1];
            owned[i][2]=Read("xmodelsurfs",lod[i],&inputs[i].meshBytes);inputs[i].mesh=owned[i][2];
        }
        REQUIRE(C1AA14_Create(inputs,3,&r)); REQUIRE(C1AA14_Seal(r,&seal));
        REQUIRE(C1AA575_Build(seal.resource,&old));
        REQUIRE(C1AA575_PoseBounds(&old,seal.resource,bones,header[3],1,legacy));
        arena.capacity=8*1024*1024;arena.data=malloc(arena.capacity);REQUIRE(arena.data);
        VerifyPrivate(&seal,bones,header[3],&arena);
        frame=C1AA14_CaptureRegistered(&seal,seal.resource,bones,header[3],&arena,1);REQUIRE(frame);
        if(argc==3)VerifyLODMeshes(row,seal.resource,frame);
        for(s=0;s<frame->surfaceCount;s++)for(v=0;v<(unsigned)frame->surface[s].vertices;v++) {
            const float *p=frame->surface[s].vertex[v].xyz; int beyond=0; nverts++;
            for(k=0;k<3;k++){
                REQUIRE(legacy[0][k]<=p[k] && p[k]<=legacy[1][k]);
                if(metadata[0][k]>p[k]||metadata[1][k]<p[k])beyond=1;
            }
            outside+=beyond;
        }
        printf("pose %d %u %u %u",row,header[2],nverts,outside);
        BoundsPrint(metadata);BoundsPrint(legacy);BoundsPrint(frame->bounds);
        for(k=0;k<6;k++)printf(" %.9g",place[k]);
        printf("\n");
        free(arena.data);C1AA14_Unseal(&seal);C1AA14_Free(r);
        for(i=0;i<3;i++)for(k=0;k<3;k++)free(owned[i][k]);
    }
    REQUIRE(fgetc(poses)==EOF);fclose(poses);return 0;
}
