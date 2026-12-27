"""Exercise the actual handModel, gunModel and XAnim references of SP weapon definitions."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import zipfile

from run_render_actor_pose_test import COMMON, packed, run_pose

CHECK = COMMON + r"""
static int total,passing,partialClips,missingChannels;
static void pair(void){
    files=word();CHECK(files<128);
    for(int i=1;i<=files;++i){
        int n=word();CHECK(n<128&&fread(names[i],1,n,stdin)==n);names[i][n]=0;
        sizes[i]=word();data[i]=malloc(sizes[i]);CHECK(data[i]&&fread(data[i],1,sizes[i],stdin)==sizes[i]);
    }
    char composition[160];
    int n=word();CHECK(n<sizeof(composition)&&fread(composition,1,n,stdin)==n);
    composition[n]=0;
    int clips=word(),used=0,partial=0,unmapped=0;
    memset(cfg,0,sizeof(cfg));memset(&ent,0,sizeof(ent));
    for(int i=0;i<clips;++i){
        char anim[128];n=word();CHECK(n<128&&fread(anim,1,n,stdin)==n);anim[n]=0;
        ++current.generation;place(composition);level.time+=100;first.serverTime=level.time;
        if(!G_RenderTestRig(&ent,composition,anim,0,1)){
            printf("rejected %s %s\n",composition,anim);continue;
        }
        const c1rig14Resource_t *resource=grtRigClips+C1RIG14_Index(ent.s.cod1TurretActorConfig);
        const char *route=resource->unmapped?"rig_partial":"rig";
        CHECK(resource->dobj&&resource->clip&&resource->unmapped<resource->clip->bones);
        if(resource->unmapped){++partial;unmapped+=resource->unmapped;}
        for(unsigned j=0;j<resource->clip->bones;++j){
            int index=C1AT14_Find(resource->dobj->assembly,resource->clip->bone[j].name);
            CHECK(index<0?resource->map[j]==127:resource->map[j]==index);
        }
        centity_t cent={0};cent.currentState=ent.s;
        CHECK(CG_RenderTestRig(&cent)&&accepted&&!strcmp(route,stageName));match("tag_weapon");
        CHECK(geometry->partCount==2&&asset->topology.models[1].anchorBone>=0);
        const c1dtModel_t *gun=asset->topology.models+1;
        CHECK(gun->anchorBone==C1DT_FindBone(&asset->topology,"tag_weapon"));
        CHECK(asset->topology.bones[gun->firstBone].parentBone==gun->anchorBone);
        CHECK(gun->resource->skeleton.rootCount==1);
        CHECK(!strcmp(geometry->boneName[gun->firstBone],"tag_origin")||
              !strcmp(geometry->boneName[gun->firstBone],"tag_weapon"));
        int before=reads;
        level.time+=227;first.serverTime=level.time;
        CHECK(G_RenderTestRig(&ent,composition,anim,227,0));
        cent.currentState=ent.s;
        CHECK(CG_RenderTestRig(&cent)&&accepted&&!strcmp(route,stageName));match("tag_weapon");
        CHECK(geometry->partCount==2&&reads==before);
        ++used;CG_RenderTestRigsReset();C1AA14_Free(asset);asset=NULL;
    }
    printf("pairs %s total=%d accepted=%d partial=%d unmapped=%d\n",composition,clips,used,partial,unmapped);
    CHECK(used==clips);
    total+=clips;passing+=used;partialClips+=partial;missingChannels+=unmapped;
    G_RenderTestRigsReset();
    for(int i=1;i<=files;++i)free(data[i]);
}
int main(void){
    _setmode(_fileno(stdin),_O_BINARY);
    arena.capacity=16u*1024*1024;arena.data=malloc(arena.capacity);CHECK(arena.data);
    int count=word();CHECK(count>0);
    for(int i=0;i<count;++i)pair();
    printf("pairs=%d combinations=%d accepted=%d partial=%d unmapped=%d\n",
           count,total,passing,partialClips,missingChannels);
    free(arena.data);puts("CPU frame capture and attachment checks only, no GL visibility claim");return 0;
}
"""


def inputs(main):
    with ExitStack() as stack:
        index = {}
        for path in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for key in archive.namelist():
                index[key.lower().replace("\\", "/")] = (archive, key)

        def data(name):
            owner, key = index[name.lower()]
            return owner.read(key)

        pairs = {}
        for key in index:
            if not key.startswith("weapons/sp/"):
                continue
            fields = data(key).decode("latin1").split("\\")
            d = dict(zip(fields[1::2], fields[2::2]))
            hand, gun = d.get("handModel", ""), d.get("gunModel", "")
            if not all(name and "xmodel/" + name.lower() in index for name in (hand, gun)):
                continue
            pairs.setdefault((hand, gun), set()).update(
                v for k, v in d.items() if k.endswith("Anim") and v and "xanim/" + v.lower() in index)

        output = [struct.pack("<I", len(pairs))]
        for (hand, gun), clips in sorted(pairs.items()):
            names = []
            for name in (hand, gun):
                model = data("xmodel/" + name)
                lod = model[30:model.index(0, 30)].decode("ascii")
                names.extend(["xmodel/" + name, "xmodelparts/" + lod, "xmodelsurfs/" + lod])
            names.extend("xanim/" + clip for clip in sorted(clips))
            output.append(struct.pack("<I", len(names)))
            output.extend(packed(k.encode("ascii")) + packed(data(k)) for k in names)
            output.append(packed(f"{hand}|{gun}@tag_weapon".encode("ascii")))
            output.append(struct.pack("<I", len(clips)))
            output.extend(packed(clip.encode("ascii")) for clip in sorted(clips))
        return b"".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run_pose(CHECK, inputs(args.main), args.asan)


if __name__ == "__main__":
    main()
