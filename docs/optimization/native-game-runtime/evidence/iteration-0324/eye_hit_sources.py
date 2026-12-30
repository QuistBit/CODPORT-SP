"""Compose the cache-hit workspace proposal with E0325."""
import difflib
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
sys.path.insert(0,str(DOCS/"iteration-0323"))
import frame_read_sources as prior

LOOK=prior.LOOK


def all_sources(observe=False):
    files=prior.all_sources(observe)
    look=files[LOOK]

    def change(old,new,count=1):
        nonlocal look
        assert look.count(old)==count,(old,look.count(old))
        look=look.replace(old,new)

    change("static C1ActorEyeCache cod1ActorEyes[COD1_ACTOR_CAPACITY];",
        """static C1ActorEyeCache cod1ActorEyes[COD1_ACTOR_CAPACITY];
typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeState;
/* The synchronous Look gate serializes these exact actor/entity bytes.
 * Only a separate, owned allocation can leave it as a completion. */
static C1ALEyeState cod1ActorEyeSync;""")
    change("||ActorOverlap(p,n,cod1ActorEyes,sizeof(cod1ActorEyes))",
        "||ActorOverlap(p,n,&cod1ActorEyeSync,sizeof(cod1ActorEyeSync))||ActorOverlap(p,n,cod1ActorEyes,sizeof(cod1ActorEyes))")
    change(" cod1ActorRecord_t actor;gentity_t body;\n C1ActorPoseRead read;",
        " C1ALEyeState state;\n C1ActorPoseRead read;")
    change("} C1ALEyeSnapshot;",
        """} C1ALEyeSnapshot;

static int ActorEyeCacheCurrent(const C1ActorEyeCache*cache,const cod1ActorLease_t*lease,int now){
 return cache->valid&&cache->tick==now&&!memcmp(&cache->lease,lease,sizeof(*lease));
}

static C1ALEyeSnapshot*ActorEyeAllocate(void){
 C1ALEyeSnapshot*s=malloc(sizeof(*s));
 if(!s)return NULL;
"""+(" E0324_ALLOC(eye,sizeof(*s));s->observeOnly=0;\n" if observe else "")+
        """ cod1ActorLookOperation.stage=s;cod1ActorLookOperation.bytes=sizeof(*s);
 return s;
}""")
    change("&s->actor,sizeof(s->actor)", "&s->state.actor,sizeof(s->state.actor)")
    change("&s->body,sizeof(s->body)", "&s->state.body,sizeof(s->state.body)")
    change("s->lookSerial==cod1ActorLookOperation.serial;\n}\nstatic int ActorEyeSnapshots(const C1ALCall*c,const C1ALEyeSnapshot*s){return ActorLookScope((C1ALCall*)c)&&R242ExactATRBytesEqual(&s->actor,cod1Actors+c->lease.actorIndex,sizeof(s->actor))&&R242ExactATRBytesEqual(&s->body,g_entities+c->entity.slot,sizeof(s->body));}",
        """s->lookSerial==cod1ActorLookOperation.serial;
}
static int ActorEyeSnapshots(C1ALCall*c,const C1ALEyeState*s){
 return ActorLookScope(c)&&R242ExactATRBytesEqual(&s->actor,cod1Actors+c->lease.actorIndex,sizeof(s->actor))&&
  R242ExactATRBytesEqual(&s->body,g_entities+c->entity.slot,sizeof(s->body));
}""")
    change("C1ALEyeSnapshot*s=NULL;C1ActorEyeCache", "C1ALEyeSnapshot*s=NULL;C1ALEyeState*saved=&cod1ActorEyeSync;C1ActorEyeCache")
    if observe:
        a=""" s=malloc(sizeof(*s));if(!s)return 0;E0324_ALLOC(eye,sizeof(*s));
 E0324_ADD(bodyCopies,2);E0324_ADD(bodyBytes,sizeof(s->actor)+sizeof(s->body));s->observeOnly=0;memcpy(&s->actor,cod1Actors+lease.actorIndex,sizeof(s->actor));memcpy(&s->body,g_entities+q.receiver.slot,sizeof(s->body));"""
        add=" E0324_ADD(bodyCopies,2);E0324_ADD(bodyBytes,sizeof(saved->actor)+sizeof(saved->body));\n"
    else:
        a=" s=malloc(sizeof(*s));if(!s)return 0;memcpy(&s->actor,cod1Actors+lease.actorIndex,sizeof(s->actor));memcpy(&s->body,g_entities+q.receiver.slot,sizeof(s->body));"
        add=""
    change(a+"\n cod1ActorLookOperation.stage=s;cod1ActorLookOperation.bytes=sizeof(*s);",
        """ /* This first check only selects storage. Recheck the cache after
  * ActorLookBegin has run the current callback and verified the owner. */
 if(!ActorEyeCacheCurrent(cod1ActorEyes+lease.actorIndex,&lease,q.now_ms)){
  s=ActorEyeAllocate();if(!s)return 0;
  saved=&s->state;
 }
"""+add+""" memcpy(&saved->actor,cod1Actors+lease.actorIndex,sizeof(saved->actor));
 memcpy(&saved->body,g_entities+q.receiver.slot,sizeof(saved->body));""")
    change("ActorEyeSnapshots(&c,s)", "ActorEyeSnapshots(&c,saved)",3)
    change("hit=cache->valid&&cache->tick==c.now&&!memcmp(&cache->lease,&c.lease,sizeof(c.lease));",
        "hit=ActorEyeCacheCurrent(cache,&c.lease,c.now);")
    extra="    E0324_ADD(bodyCopies,2);E0324_ADD(bodyBytes,sizeof(saved->actor)+sizeof(saved->body));\n" if observe else ""
    change("  if(c.poseRead&&c.poseRead->spatial){\n   s->read=*c.poseRead;",
        """  if(c.poseRead&&c.poseRead->spatial){
   if(!s){
    s=ActorEyeAllocate();if(!s)goto done;
    memcpy(&s->state.actor,&saved->actor,sizeof(saved->actor));
    memcpy(&s->state.body,&saved->body,sizeof(saved->body));
"""+extra+"""   }
   s->read=*c.poseRead;""")
    change("cod1ActorLookOperation.busy=0;free(s);return ok;",
        "cod1ActorLookOperation.busy=0;if(s)free(s);return ok;")
    files[LOOK]=look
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
        prior.indexed.parent.early.parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)


if __name__=="__main__":
    main()
