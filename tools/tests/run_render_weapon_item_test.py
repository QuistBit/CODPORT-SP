"""Exercise CG_Item's real dispatch, including contradictory legacy hints."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"

PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "tr_types.h"

typedef struct {
    entityState_t currentState;
    vec3_t lerpOrigin,lerpAngles,lastLerpAngles,highlightOrigin;
    int usehighlightOrigin,highlighted,highlightTime;
} centity_t;
static struct { int gametype,cod1MapEntities; int gameModels[MAX_MODELS]; } cgs;
static struct { int time; vec3_t autoAnglesSlow,autoAxisSlow[3]; } cg;
static struct { int integer; } cg_gameType,cg_simpleItems,cg_drawCrosshairPickups,cg_paused;
static struct {int registered,models[4],icons[4];} cg_items[MAX_ITEMS];
typedef struct {int standModel;} weaponInfo_t;
static weaponInfo_t cg_weapons[WP_NUM_WEAPONS];
gitem_t bg_itemlist[MAX_ITEMS];
int bg_numItems=8;
static refEntity_t output;
static const char *path,*observed;
static int submitted,hasDefinition,registered,standCalls,errors,cg_renderTestActive;
#define cg_actorDropTrace 0
static const char *CG_Cod1HealthItemModel(int i){assert(!"weapon dispatched as health");return NULL;}
#define Q_stricmpn _strnicmp
#define Q_stricmp _stricmp
#define CG_PlayerSeesItem(...) 0
#define CG_PositionEntityOnTag(...) (++standCalls)
#define trap_R_AddCoronaToScene(...) ((void)0)
#define CG_ParticleImpactSmokePuffExtended(...) ((void)0)
#define CG_Error(...) (++errors)
#define CW_WeaponDef(w) (hasDefinition && (w)==WP_MP40)
static void trap_R_ModelBounds(int m,vec3_t a,vec3_t b){VectorClear(a);VectorClear(b);}
static void CG_RegisterItemVisuals(int i){
    ++registered; assert(i==3);cg_items[i].models[0]=42;cg_items[i].registered=1;
}
static const char *CG_ConfigString(int slot){assert(slot==CS_MODELS+7);return path;}
static void CG_RenderTestObserved(const centity_t *c,const char *s,int model,int sent){
    observed=s;assert(c->currentState.number==77 && (!sent || model==output.hModel));
}
static void trap_R_AddRefEntityToScene(const refEntity_t *r){output=*r;++submitted;}
"""

POST = r"""
int main(void){
    int dropped,simple,spin,onStand,especial,explicitModel,trace,repeat,count=0;
    centity_t c={0};
    entityState_t *s=&c.currentState;
    vec3_t axis[3];
    cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;
    cgs.cod1MapEntities=1;cgs.gameModels[7]=19;hasDefinition=1;
    s->number=77;s->eType=ET_ITEM;s->modelindex=3;
    bg_itemlist[3].giType=IT_WEAPON;bg_itemlist[3].giTag=WP_MP40;
    path="xmodel/weapon_mp40";
    VectorSet(c.lerpAngles,-12.5f,137.25f,88.75f);
    VectorSet(c.lerpOrigin,100.5f,200.5f,9.5f);
    AnglesToAxis(c.lerpAngles,axis);
    cg_drawCrosshairPickups.integer=2;
    for(dropped=0;dropped<2;dropped++) for(simple=0;simple<2;simple++)
    for(spin=0;spin<2;spin++) for(onStand=0;onStand<2;onStand++)
    for(especial=0;especial<2;especial++) for(explicitModel=0;explicitModel<2;explicitModel++)
    for(trace=0;trace<2;trace++) for(repeat=0;repeat<3;repeat++){
        centity_t before;
        cg_renderTestActive=trace;
        cg_simpleItems.integer=simple;
        cg_weapons[WP_MP40].standModel=onStand?95:0;
        cg_items[3].models[2]=especial?96:0;
        s->modelindex2=explicitModel?7:0;
        s->otherEntityNum2=dropped;s->eFlags=spin?EF_SPINNING:0;
        c.highlighted=1;before=c;
        submitted=0;observed=NULL;CG_Item(&c);
        assert(!memcmp(&c,&before,sizeof(c)) && !standCalls && !errors);
        assert(submitted==1 && output.hModel==(explicitModel?19:42));
        assert(!output.nonNormalizedAxes && output.reType==RT_MODEL && !output.renderfx);
        assert(output.entityNum==77 && !output.hilightIntensity);
        assert(!memcmp(c.lerpOrigin,output.origin,12) && !memcmp(c.lerpOrigin,output.oldorigin,12));
        assert(!memcmp(axis,output.axis,sizeof(axis)));
        if(trace)assert(observed&&!strcmp(observed,dropped?"weapon-drop":"weapon-world"));
        else assert(!observed);
        ++count;
    }
    assert(registered==1);
    submitted=0;s->eFlags=EF_NODRAW;CG_Item(&c);assert(!submitted);
    s->eFlags=0;s->modelindex2=7;path="models/weapons2/mp40/world.md3";
    CG_Item(&c);assert(!submitted&&!strcmp(observed,"weapon-slot-missing"));
    s->modelindex2=MAX_MODELS;CG_Item(&c);assert(!submitted);
    s->modelindex2=-1;CG_Item(&c);assert(!submitted);
    s->modelindex2=7;path="xmodel/weapon_mp40";cgs.gameModels[7]=0;
    CG_Item(&c);assert(!submitted);
    s->modelindex2=0;hasDefinition=0;CG_Item(&c);assert(!submitted);
    hasDefinition=1;cg_items[3].models[0]=0;CG_Item(&c);assert(!submitted);
    s->modelindex=0;CG_Item(&c);assert(!submitted);
    s->modelindex=-1;CG_Item(&c);assert(!submitted && errors==1);
    /* Non-CoD map: legacy sprite selection still works. */
    s->modelindex=3;cgs.cod1MapEntities=0;cg_simpleItems.integer=1;
    CG_Item(&c);assert(submitted==1 && output.reType==RT_SPRITE);
    printf("PASS %d CoD placed/drop presentations, zero legacy transforms, missing resources and map isolation\n",count);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/cgame/cg_ents.c").read_text(encoding="latin1")
    start = source.index("static float CG_Cod1HealthFlashIntensity(")
    end = source.index("\n//========", source.index("static void CG_Item(", start))
    paths = [PROFILE / "game", PROFILE / "cgame", ROOT / "src/game",
             ROOT / "src/cgame", PROFILE / "renderer", ROOT / "src/renderer", ROOT / "src"]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"items.c").write_text(PRE + source[start:end] + POST, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I"+str(p) for p in paths],
                        "/Gy", "items.c", str(ROOT / "src/game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], cwd=path, check=True)
        subprocess.run([path / "items.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
