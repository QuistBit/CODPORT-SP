"""Exercise a map-owned start descriptor for the original Pathfinder entry."""
from pathlib import Path
import difflib
import re
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
HOST="src/game/gsc_host/"


def entry_sources(with_tests=False):
    selected={}
    def change(path,old,new):
        text=selected.get(path)
        if text is None:
            text=(ROOT/path).read_text(encoding="utf-8")
        assert text.count(old)==1,(path,old[:150],text.count(old))
        selected[path]=text.replace(old,new)

    features=HOST+"g_cod1_campaign_features47.h"
    old=(ROOT/features).read_text(encoding="utf-8")
    # Existing legacy transition retains intro services and enables only these
    # already wired providers. The pathname itself is not a capability.
    existing={"AI_ARRAYS","ACTOR_PREFIX","DELETE","GRAPH_STARTUP","BSP_CONSTRUCT"}
    rows=re.compile(r" X\((\w+),(\w+),(\d+),(\d+)\)")
    def feature(match):
        name,cvar,training,intro=match.groups()
        pathfinder=1 if name in existing else intro
        return f" X({name},{cvar},{training},{intro},{pathfinder})"
    table,count=rows.subn(feature,old)
    assert count==23
    selected[features]=table
    change(features,"C1CP47_ENUM(id,name,training,intro)","C1CP47_ENUM(id,name,training,intro,pathfinder)")
    change(features,"typedef enum { C1CP47_PROFILE_TRAINING=1,C1CP47_PROFILE_US_INTRO=2 } c1cp47Profile;\ntypedef struct {const char *name;int training,intro;} c1cp47FeatureSpec;",
        """typedef enum { C1CP47_PROFILE_NONE, C1CP47_PROFILE_TRAINING, C1CP47_PROFILE_US_INTRO,
 C1CP47_PROFILE_PATHFINDER, C1CP47_PROFILE_COUNT } c1cp47Profile;
typedef struct {const char *name;int values[C1CP47_PROFILE_COUNT-1];} c1cp47FeatureSpec;""")
    change(features,"C1CP47_ROW(id,name,training,intro) {#name,training,intro},",
           "C1CP47_ROW(id,name,training,intro,pathfinder) {#name,{training,intro,pathfinder}},")
    change(features,"""/* Values mirror the accepted Training CFG and its explicit us_intro
 * transition, including retained captions. No Pathfinder profile: it is
 * not yet admitted as normal campaign gameplay. */""",
           """/* Values describe existing GAME providers for each admitted map-root
 * descriptor. Constructors and ClientBegin still prove the live grants. */""")
    change(features,""" if(!out||(unsigned)feature>=C1CP47_F_COUNT)return 0;
 if(profile==C1CP47_PROFILE_TRAINING)*out=c1cp47Features[feature].training;
 else if(profile==C1CP47_PROFILE_US_INTRO)*out=c1cp47Features[feature].intro;
 else return 0;""",
           """ if(!out||(unsigned)feature>=C1CP47_F_COUNT||profile<=C1CP47_PROFILE_NONE||
    profile>=C1CP47_PROFILE_COUNT)return 0;
 *out=c1cp47Features[feature].values[profile-1];""")

    entry=HOST+"g_cod1_campaign_entry47.h"
    change(entry,
        """#include <string.h>
/* Map identity and root identity are different inputs. This table describes
 * known entry paths, not a certificate of completed map support. In R47A
 * no native profile is activated and no cvar is synthesized from this table. */""",
        """#include <string.h>
#include "g_cod1_campaign_features47.h"
/* The descriptor associates the exact BSP identity, original VFS root and
 * the existing provider configuration selected at fresh map admission. */""")
    change(entry,"typedef struct {c1cp47Entry id;const char *map,*root;} c1cp47Route;",
        "typedef struct {c1cp47Entry id;const char *map,*root;c1cp47Profile profile;} c1cp47Route;")
    change(entry,""" {C1CP47_TRAINING,"training","maps/training.gsc"},
 {C1CP47_US_INTRO,"us_intro","maps/us_intro.gsc"},
 {C1CP47_PATHFINDER,"pathfinder","maps/pathfinder.gsc"}""",
        """ {C1CP47_TRAINING,"training","maps/training.gsc",C1CP47_PROFILE_TRAINING},
 {C1CP47_US_INTRO,"us_intro","maps/us_intro.gsc",C1CP47_PROFILE_US_INTRO},
 {C1CP47_PATHFINDER,"pathfinder","maps/pathfinder.gsc",C1CP47_PROFILE_PATHFINDER}""")
    change(entry,"static int C1CP47_IsRoot",
        """static inline const c1cp47Route *C1CP47_FindProfile(c1cp47Profile profile){
 unsigned i;
 if(profile==C1CP47_PROFILE_NONE)return NULL;
 for(i=0;i<sizeof(c1cp47Routes)/sizeof(c1cp47Routes[0]);i++)if(profile==c1cp47Routes[i].profile)return c1cp47Routes+i;
 return NULL;
}
static int C1CP47_IsRoot""")

    owner=HOST+"g_cod1_campaign_owner47.h"
    change(owner,""" switch(profile){case C1CP47_PROFILE_TRAINING:return "training";
 case C1CP47_PROFILE_US_INTRO:return "us_intro";default:return NULL;}""",
        """ const c1cp47Route *route=C1CP47_FindProfile(profile);
 return route?route->map:NULL;""")
    change(owner,"""    !probed||!live||strcmp(probed,live)||(route=C1CP47_FindMap(probed))==NULL)return 0;
 if(route->id==C1CP47_TRAINING)o->profile=C1CP47_PROFILE_TRAINING;
 else if(route->id==C1CP47_US_INTRO)o->profile=C1CP47_PROFILE_US_INTRO;
 else return 0;""",
        """    !probed||!live||strcmp(probed,live)||(route=C1CP47_FindMap(probed))==NULL||
    route->profile==C1CP47_PROFILE_NONE)return 0;
 o->profile=route->profile;""")
    change(HOST+"g_cod1_campaign_lane47.h",
        "const c1cp47Route *route=C1CP47_FindMap(C1CP47_ProfileMap(profile));",
        "const c1cp47Route *route=C1CP47_FindProfile(profile);")

    game=HOST+"g_cod1_gsc_test.c"
    change(game," const char *conflict=NULL;\n if(!GscCampaignPending47(epoch))return;",
        " const char *conflict=NULL;\n const c1cp47Route *route=C1CP47_FindMap(probed);\n if(!GscCampaignPending47(epoch))return;")
    change(game,"""    (strcmp(probed,"training")&&strcmp(probed,"us_intro"))){
  (void)C1CP47_OwnerAdmit(&gscCampaignOwner47,epoch,NULL,NULL,0,0,0,0,0,0,1);
  if(requested==1&&(value[0]||(probed&&(!strcmp(probed,"training")||!strcmp(probed,"us_intro")))))""",
        """    !route||route->profile==C1CP47_PROFILE_NONE){
  (void)C1CP47_OwnerAdmit(&gscCampaignOwner47,epoch,NULL,NULL,0,0,0,0,0,0,1);
  if(requested==1&&(value[0]||(route&&route->profile!=C1CP47_PROFILE_NONE)))""")

    if with_tests:
        base="tools/tests/opt_r47"
        change(base+"b_campaign_features_test.c","static const int live[]",
            """static const int pathfinder[]={1,43,1,0,0,1,1,0,1,1,1,0,0,0,0,0,1,0,0,1,1,1,0};
static const int live[]""")
        change(base+"b_campaign_features_test.c",
            "assert(sizeof(intro)/sizeof(intro[0])==C1CP47_F_COUNT);",
            """assert(sizeof(intro)/sizeof(intro[0])==C1CP47_F_COUNT);
 assert(sizeof(pathfinder)/sizeof(pathfinder[0])==C1CP47_F_COUNT);""")
        change(base+"b_campaign_features_test.c",
            "assert(C1CP47_ExpectedFeature(C1CP47_PROFILE_US_INTRO,feature,&out)&&out==intro[i]);",
            """assert(C1CP47_ExpectedFeature(C1CP47_PROFILE_US_INTRO,feature,&out)&&out==intro[i]);
  assert(C1CP47_ExpectedFeature(C1CP47_PROFILE_PATHFINDER,feature,&out)&&out==pathfinder[i]);""")
        change(base+"b_campaign_features_test.c","cases,2u*C1CP47_F_COUNT","cases,3u*C1CP47_F_COUNT")
        change(base+"d_campaign_owner_test.c", "(a==2||a==3)", "(a>=2&&a<=4)")
        change(base+"d_campaign_owner_test.c",
            "int v;assert(o.profile==(a==2?C1CP47_PROFILE_TRAINING:C1CP47_PROFILE_US_INTRO));",
            """const c1cp47Profile profiles[]={C1CP47_PROFILE_TRAINING,C1CP47_PROFILE_US_INTRO,C1CP47_PROFILE_PATHFINDER};
   int v;assert(o.profile==profiles[a-2]);""")
        change(base+"d_campaign_owner_test.c", 'assert(!C1CP47_OwnerCurrent(&o,7,"pathfinder",1,1,0,0));',
            'assert(!C1CP47_OwnerCurrent(&o,7,"dam",1,1,0,0));')
        change(base+"e_campaign_lane_test.c",'const char *maps[]={"training","us_intro"};unsigned m,i,j,cases=0;',
            """const char *maps[]={"training","us_intro","pathfinder"};
 const char *roots[]={"maps/training.gsc","maps/us_intro.gsc","maps/pathfinder.gsc"};
 unsigned m,i,j,cases=0;""")
        change(base+"e_campaign_lane_test.c","for(m=0;m<2;m++){","for(m=0;m<sizeof(maps)/sizeof(maps[0]);m++){")
        change(base+"e_campaign_lane_test.c",'expected=m?"maps/us_intro.gsc":"maps/training.gsc";','expected=roots[m];')
        change(base+"i_campaign_default_test.c",'const char *maps[]={"training","us_intro","pathfinder","dam"};',
            """const char *maps[]={"training","us_intro","pathfinder","dam"};
 const char *roots[]={"maps/training.gsc","maps/us_intro.gsc","maps/pathfinder.gsc"};""")
        change(base+"i_campaign_default_test.c","expected=m<2&&s<2&&!mask;","expected=m<3&&s<2&&!mask;")
        change(base+"i_campaign_default_test.c",
            'assert(!strcmp(root,m?"maps/us_intro.gsc":"maps/training.gsc")&&!reads);',
            "assert(!strcmp(root,roots[m])&&!reads);")
    return selected


def export(path):
    parts=[]
    for name,value in sorted(entry_sources(True).items()):
        before=(ROOT/name).read_text(encoding="utf-8")
        parts.extend(difflib.unified_diff(before.splitlines(keepends=True),value.splitlines(keepends=True),
                                         fromfile="a/"+name,tofile="b/"+name))
    path.write_text("".join(parts),encoding="utf-8",newline="\n")


def build(out):
    selected=entry_sources()
    sys.argv=[sys.argv[0],"--output",str(out)]
    sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
    runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")


if __name__=="__main__":
    action,path=sys.argv[1:]
    (export if action=="patch" else build)(Path(path))
