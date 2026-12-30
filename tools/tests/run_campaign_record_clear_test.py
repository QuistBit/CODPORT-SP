"""Exercise scripted body handoff on the actual sparse XAnim transaction."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
CHECK = r"""
#include <assert.h>
enum { C1GA_COUNT=N };
#define cod1GenericDefinitions defs
typedef struct {
 uint64_t serial,generation[N],pending[N];
 unsigned nameCount,pendingTick[N];
 c1afl14State_t flags[N];
} Notes;
typedef struct {unsigned ordinal; char text[64];} Name;
typedef struct {
 Notes *notify;Name*names;c1atl14Node_t*nodes;
 struct {struct {uint64_t epoch;}entity;}lease;
} C1GARecord;
typedef struct {unsigned ordinal;} C1MapClipRead;
static int ActorMapFacialGroup(unsigned n,int b){return n==6&&b==1;}
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*out){out->ordinal=n;return epoch==13;}
static int ActorMapFacialLeaf(unsigned n,const C1MapClipRead*item){return n==6&&item->ordinal==n;}
@HOST@
static void start(c1XAnimTree_t*t,C1GARecord*r,unsigned n,const char*name){
 c1XAnimTxn_t tx;
 c1XAnimCommand_t cmd={C1XANIM_SET,n,0,n+1,1,.2f,1,1};
 assert(C1XAnimStart(&tx,t)&&C1XAnimCommandStage(&tx,&cmd,meta));
 C1XAnimEdit(&tx,n)->registrationGeneration=++r->notify->serial;
 assert(C1XAnimApply(&tx));
 ActorXAnimFrameMirror(r,&tx,0);
 r->notify->generation[n]=r->notify->serial;
 assert(ActorGenericNameSet(r,n,name,strlen(name)));
 C1XAnimDiscard(&tx);
}
static void handoff(unsigned reverse,unsigned next,int group,int bad){
 c1XAnimTree_t tree={0};
 c1XAnimTxn_t tx;
 c1XAnimCommand_t clear={C1XANIM_CLEAR_CHILDREN,1,0,0,0,.2f,0,0};
 c1XAnimCommand_t set={C1XANIM_SET,next,0,next+1,1,.2f,1,1};
 Notes notes={0};
 Name names[N]={0},savedNames[N];
 C1GARecord actor={&notes,names,server,{{13}}};
 memset(server,0,sizeof(server));
 resources(reverse);
 assert(C1XAnimInit(&tree,defs,&topology));
 start(&tree,&actor,8,"steps");
 start(&tree,&actor,4,"walk");
 if(group)start(&tree,&actor,3,"group");
 start(&tree,&actor,6,"animscript faceanim");
 const uint64_t high=notes.serial;
 const c1XAnimRow_t face=*C1XAnimGet(&tree,6);
 c1XAnimRow_t old=*C1XAnimGet(&tree,8);
 if(bad==1)notes.pending[8]=1;
 if(bad==2)notes.pendingTick[8]=5;
 if(bad==3)notes.generation[8]++;
 if(bad==4)notes.flags[4].token++;
 if(bad==5)notes.serial=UINT64_MAX;
 if(bad==6)notes.serial--;
 if(bad==7)actor.lease.entity.epoch++;
 if(bad==8)strcpy(names[ActorGenericNameAt(&actor,6)].text,"other");
 if(bad==9)names[0].ordinal=names[1].ordinal;
 if(bad==10)clear.target=3;
 if(bad==11)notes.pending[6]=1;
 if(bad==12)server[8].rate=7;
 if(bad==13)memset(names[ActorGenericNameAt(&actor,8)].text,'a',64);
 if(bad==14)notes.generation[4]=0;
 Notes before=notes;
 memcpy(savedNames,names,sizeof(names));
 assert(C1XAnimStart(&tx,&tree)&&C1XAnimCommandStage(&tx,&clear,meta));
 assert(ActorMapClearRegistrations(&tx,&actor,clear.target)==!bad);
 assert(!memcmp(&before,&notes,sizeof(notes))&&!memcmp(savedNames,names,sizeof(names)));
 assert(!memcmp(C1XAnimGet(&tree,8),&old,sizeof(old)));
 if(!bad){
  assert(C1XAnimCommandStage(&tx,&set,meta));
  c1XAnimRow_t*row=C1XAnimEdit(&tx,next);
  assert(row&&!row->registrationGeneration&&row->flag.token==next+1);
  row->registrationGeneration=high+1;
  assert(C1XAnimApply(&tx));
  ActorXAnimFrameMirror(&actor,&tx,0);
  ActorMapCommitRegistrations(&actor,&tx,next,"script");
  assert(notes.serial==high+1&&notes.nameCount==2&&notes.generation[6]==high&&notes.generation[next]==high+1);
  assert(!strcmp(ActorGenericName(&actor,6),"animscript faceanim")&&!strcmp(ActorGenericName(&actor,next),"script"));
  assert(!memcmp(C1XAnimGet(&tree,6),&face,sizeof(face)));
  for(unsigned k=1;k<N;k++)if(k!=next&&k!=6){
   const c1XAnimRow_t*v=C1XAnimGet(&tree,k);
   assert(!notes.generation[k]&&!notes.flags[k].token&&!ActorGenericName(&actor,k)[0]);
   assert(!v||(!v->registrationGeneration&&!v->flag.token));
  }
 }
 C1XAnimDiscard(&tx);
 C1XAnimDestroy(&tree);
}
int main(void){
 for(int i=0;i<2;i++)for(int n=8;n<=9;n++)for(int g=0;g<2;g++)
  for(int bad=0;bad<=14;bad++)handoff(i,n,g,bad);
 puts("PASS 8 body handoffs and 112 refused transactions, sparse branches, replay and independent face");
 return 0;
}
"""

def function(source, name):
    start = source.index("static " + name + "(")
    return source[start:source.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    base = (ROOT / "tools/tests/xanim_commands_test.c").read_text(encoding="utf-8")
    base = base[:base.index("\n}", base.index("static void resources(")) + 2]
    names = (HOST / "g_cod1_actor_notify_names.inc").read_text(encoding="utf-8")
    face = (OVERLAY / "g_cod1_actor_face_frame.inc").read_text(encoding="utf-8")
    update = (HOST / "g_cod1_actor_map_update.inc").read_text(encoding="utf-8")
    record = (HOST / "g_cod1_actor_map_record.inc").read_text(encoding="utf-8")
    host = "\n".join([names[:names.index("static int ActorGenericNamesEqual(")],
                      function(face, "void ActorXAnimFrameMirror"),
                      function(update, "int ActorMapFaceRegistration"),
                      function(record, "int ActorMapClearRegistrations"),
                      function(record, "void ActorMapCommitRegistrations")])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "clear.c").write_text(base + "\n" + CHECK.replace("@HOST@", host), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/fp:precise", "/MT", "/D_CRT_SECURE_NO_WARNINGS",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "clear.c", "/link",
                        "/incremental:no", "/STACK:8388608"], cwd=path, check=True)
        subprocess.run([path / "clear.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
