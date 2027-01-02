"""Run nested Look owner checks on the assembled campaign source tree."""
import argparse
from pathlib import Path
import runpy
import subprocess
import tempfile

CHECK = r"""
static int issued,shared;
static int walk(int variant,int edit,int entry,int optimize) {
 const C1ALCall *owner=NULL;
 int i;
 assert(runCase(variant,0,1));
 providerCalls=full=scopes=pendingChecks=sourceChecks=0;
 issued=shared=0;
 action=entry?edit:0;
 if(!ActorFaceTagFence(&tag)||cod1NativeDObjEnabled)return 0;
 if(optimize)owner=ActorMapEyeLeafOwner(&tag);
 shared=owner!=NULL;
 /* The numeric fixture covers the actual projection. Exercise its ownership
  * interval here between two genuine callbacks including the nested return
  * path and current-state checks. All selected calls are Look readers. */
 for(i=0;i<8;i++){
  if(owner){
   if(!ActorMapEyeLeafMatches(&tag,owner))return 0;
  }else if(!ActorMapEyeTagOwned(&tag,NULL))return 0;
  ++issued;
 }
 action=entry?0:edit;
 return ActorFaceTagFence(&tag);
}
int main(void){
 static const int variants[]={0,2,15,16,17,18,19,20,21,22,23,24,25,26,28,29,30};
 static const int edits[]={0,1,2,3,4,5,6,7,8,9,10,11,12,13,16,18,20,21,22,23,24,25,
   26,27,28,29,30,31,32,33,36,37,38,39,40,41,42,43,44,45,46,47,48,50,51,53,54,55,56,58};
 unsigned i,j;
 int entry,n=0;
 if(previous())return 71;
 for(i=0;i<sizeof(variants)/sizeof(*variants);i++)
  for(j=0;j<sizeof(edits)/sizeof(*edits);j++)
   for(entry=0;entry<=1;entry++){
    int v=variants[i],e=edits[j];
    int old=walk(v,e,entry,0),calls=providerCalls,count=issued;
    int before=scopes,reads=sourceChecks,pending=pendingChecks,checked=full;
    int fresh=walk(v,e,entry,1);
    assert(old==fresh&&calls==providerCalls&&count==issued);
    assert(checked==full&&pending==pendingChecks);
    assert(before-scopes==shared*issued&&reads-sourceChecks==shared*issued);
    if(!e)assert(fresh&&issued==8&&calls==2&&shared==(v<=23));
    if(e==42||e==43||e==44||e==45||e==46||e==47||e==48||e==56)
     assert(!fresh&&issued==(entry?0:8));
    if(entry&&(e==20||e==21||e==22||e==25||e==33||e==50))assert(!shared);
    if(e==53||e==54)assert(fresh&&issued==8&&calls==(e==54?3:2));
    ++n;
   }
 printf("PASS %d Look callback boundary comparisons\n",n);
 return 0;
}
"""


def fixture(root):
    harness = runpy.run_path(str(root / "tools/tests/run_campaign_actor_eye_fence_test.py"))
    read = lambda p: p.read_text(encoding="utf-8")
    look = read(harness["HOST"] / "g_cod1_actor_look_host.inc")
    base = harness["fixture"](read)
    assert base.count("int main(void){") == 1
    assert "case 54:" in base and "case 30:liveTag" in base
    assert base.index("static int ActorMapEyeTagInputsHeld(") < base.index("static int runCase(")
    start = look.index("#define C1_ACTOR_LOOK_LEAF_OWNER 1")
    stop = look.index("\n}", look.index("static int ActorMapEyeLeafMatches(", start)) + 2
    return base.replace("int main(void){", "static int previous(void){") + "\n" + look[start:stop] + CHECK


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    unit = fixture(args.root.resolve())
    flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "callbacks.c").write_text(unit, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/W3", "/I", args.root.resolve() / "src/game",
                        *flags, "callbacks.c"], cwd=path, check=True)
        subprocess.run([str(path / "callbacks.exe")], cwd=path, check=True)


if __name__ == "__main__":
    main()
