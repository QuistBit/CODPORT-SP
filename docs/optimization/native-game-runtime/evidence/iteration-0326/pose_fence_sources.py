"""Share the pose fence between an exact Look owner and its FaceTag call."""
import difflib
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
sys.path.insert(0,str(DOCS/"iteration-0325"))
import typed_owner_sources as prior

HOST=prior.prior.prior.HOST
LOOK=prior.prior.LOOK
TAG=HOST+"g_cod1_actor_face_tags.inc"
POSE=HOST+"g_cod1_actor_pose_read.h"
VM=prior.DISPATCH
DIAG=prior.DIAG


def all_sources(observe=False):
    files=prior.all_sources(observe)

    def update(name,old,new):
        text=files[name]
        assert text.count(old)==1,(name,old[:120],text.count(old))
        files[name]=text.replace(old,new)

    update(POSE,"static int ActorFaceTagMatrixRead(",
        """static int ActorLookFence(void*);
static int ActorLookOwnsTagPose(const void*,const GscEntityRef*,const cod1ActorLease_t*,int,
 const C1ActorPoseRead*);
static int ActorFaceTagMatrixRead(""")
    update(LOOK,"static int ActorLookFence(void*context){C1ALCall*c=context;return ActorLookScope(c)&&c->current(c->ctx)==1&&ActorLookScope(c);}",
        """static int ActorLookFence(void*context){C1ALCall*c=context;return ActorLookScope(c)&&c->current(c->ctx)==1&&ActorLookScope(c);}
static int ActorLookOwnsTagPose(const void*context,const GscEntityRef*entity,const cod1ActorLease_t*lease,
 int now,const C1ActorPoseRead*read){
 const C1ALCall*c=context;
 return c&&read&&cod1ActorLookOperation.readStage==read&&cod1ActorLookOperation.readBytes==sizeof(*read)&&
  c->poseRead==read&&read->spatial&&c->source==read->spatial&&
  c->current==read->spatialCurrent&&c->ctx==read->spatialContext&&
  entity==&c->entity&&now==c->now&&!memcmp(lease,&c->lease,sizeof(*lease));
}""")
    update(TAG,
        """ ActorGenericReadOwnerCurrent(g,&c->genericBefore,c->treeOwnerIdentity)&&ActorPoseReadAllowed(g,c->now,c->poseRead);
}
static int ActorFaceTagFence(C1FActorTagCall *c){
 return ActorFaceTagCurrent(c)&&c->current(c->context)==1&&ActorFaceTagCurrent(c);
}""",
        """ ActorGenericReadOwnerCurrent(g,&c->genericBefore,c->treeOwnerIdentity);
}
static int ActorFaceTagPoseCurrent(const C1FActorTagCall*c){
 return ActorPoseReadAllowed(cod1GenericActors+c->lease.actorIndex,c->now,c->poseRead);
}
static int ActorFaceTagLookOwnsPose(const C1FActorTagCall*c){
 return c->current==ActorLookFence&&
  ActorLookOwnsTagPose(c->context,c->borrowed,&c->lease,c->now,c->poseRead);
}
static int ActorFaceTagFence(C1FActorTagCall *c){
 int shared;
 if(!ActorFaceTagCurrent(c))return 0;
 /* The exact Look callback checks this same receipt on both sides of
  * GAME current. Tag still fences its own actor, resources and tree. */
 shared=ActorFaceTagLookOwnsPose(c);
"""+(" if(shared)E0324_ADD(sharedPose,1);\n" if observe else "")+
        """ if(!shared&&!ActorFaceTagPoseCurrent(c))return 0;
 if(c->current(c->context)!=1||!ActorFaceTagCurrent(c))return 0;
 return shared?ActorFaceTagLookOwnsPose(c):ActorFaceTagPoseCurrent(c);
}""")
    if observe:
        update(DIAG,"indexChecks,typedOwner,","indexChecks,typedOwner,sharedPose,")
        update(VM,"index_checked=%u typed_owner=%u ","index_checked=%u typed_owner=%u pose_shared=%u ")
        update(VM,"w->indexChecks,w->typedOwner,w->headerCopies","w->indexChecks,w->typedOwner,w->sharedPose,w->headerCopies")
    return files


def write_increment(path):
    before=prior.all_sources()
    changes=[]
    for name,value in all_sources().items():
        old=before.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        changes+=difflib.unified_diff(old.splitlines(True),value.splitlines(True),fromfile="a/"+name,tofile="b/"+name)
    path.write_text("".join(changes),encoding="utf-8",newline="\n")


def main():
    observe="--observer" in sys.argv
    if observe:
        sys.argv.remove("--observer")
    if sys.argv[1]=="--increment":
        write_increment(Path(sys.argv[2]))
        return
    selected=all_sources(observe)
    if sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        prior.prior.prior.indexed.parent.early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)


if __name__=="__main__":
    main()
