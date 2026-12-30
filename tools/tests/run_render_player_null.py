"""x86 MSVC test of the empty player model, scene submissions and MOD_BAD axis path.

Exercises the real CoD media branch, player-part submission with powerups,
model-handle lookup, MOD_BAD decision and axis draws. GL, sound and the scene
queue are instrumented. No installed data or renderer context is needed.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_render_material_common import ROOT
from run_render_material_efx_sampling import stage
from run_render_inventory_quiet import function


def source(override=None):
    def read(rel):
        p = ROOT / "tools/source-revisions/campaign/src" / rel
        return (p if p.exists() else ROOT / "src" / rel).read_text("utf-8")

    def part(text, left, right):
        at = text.index(left)
        return text[at:text.index(right, at)]

    player = override or read("cgame/cg_players.c")
    media = function(player, "static void CG_LoadClientMedia(")
    body = function(player, "void CG_Player(")
    model = read("renderer/tr_model.c")
    surfaces = read("renderer/tr_surface.c")
    entities = function(read("renderer/tr_main.c"), "void R_AddEntitySurfaces(")
    assert "mod->type = MOD_BAD;" in model
    assert "RT_MODEL" in entities and "R_GetModelByHandle( ent->e.hModel )" in entities
    assert "RB_SurfaceAxis();" in function(surfaces, "void RB_SurfaceEntity(")
    return (TEST
            .replace("@POWERUPS@", function(player, "void CG_AddRefEntityWithPowerups("))
            .replace("@MEDIA@", part(media, "if ( cgs.cod1MapEntities )", "//----(SA) modified this"))
            .replace("@RENDERFX@", part(body, "renderfx = 0;", "// set renderfx for accessories"))
            .replace("@LEGS@", part(body, "legs.hModel = ci->legsModel;", "// (SA) only need to set this once"))
            .replace("@LOOKUP@", function(model, "model_t *R_GetModelByHandle("))
            .replace("@MODEL@", part(entities, "case MOD_BAD:", "default:"))
            .replace("@AXIS@", function(surfaces, "void RB_SurfaceAxis(")))


TEST = r'''
#include "cg_local.h"
#include <stdio.h>
#include <assert.h>

cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
vmCvar_t cg_shadows;
static snapshot_t snap;
static int modelInfo,sounds,draws,lines,colors,vertices,burning,continued;
static int checks,badCalls,badAxes,badSound,badState,removed,portalCases;
static qboolean CG_CheckForExistingModelInfo(clientInfo_t *ci,char *name,animModelInfo_t **model){
    modelInfo++;return qtrue;
}
static void media(clientInfo_t *ci){
    @MEDIA@
    assert(0);
}
qboolean CG_EntOnFire(centity_t *e){return burning;}
void trap_S_AddLoopingSound(int n,const vec3_t p,const vec3_t v,sfxHandle_t s,int vol){sounds++;}

/* Minimal queue for the real model lookup, portal decision and line drawing. */
enum {MOD_BAD,MOD_OK,GL_LINES,ATI_TESS_NONE};
typedef struct { int type; } model_t;
static model_t models[2]={{MOD_BAD},{MOD_OK}};
static struct {
    int numModels,whiteImage,defaultShader;
    struct {int isPortal;} viewParms;
    model_t *models[2];
} tr;
static int entitySurface;
static int R_GetShaderByHandle(int h){return h;}
static void GL_Bind(int h){}
static void qglLineWidth(int w){}
static void qglBegin(int type){assert(type==GL_LINES);lines++;}
static void qglColor3f(float x,float y,float z){assert(x+y+z==1);colors++;}
static void qglVertex3f(float x,float y,float z){assert(x+y+z==((vertices&1)?16:0));vertices++;}
static void qglEnd(void){}
@AXIS@
@LOOKUP@
static void R_AddDrawSurf(int *s,int sh,int fog,int d,int tess){RB_SurfaceAxis();}
void trap_R_AddRefEntityToScene(const refEntity_t *re){
    int shader;
    struct captured {refEntity_t e;} item,*ent=&item;
    ++draws;
    item.e=*re;
    if(re->reType==RT_MODEL){
        switch(R_GetModelByHandle(re->hModel)->type){
            @MODEL@
        default: break;
        }
    }
}
@POWERUPS@

static void legsPart(centity_t *cent,clientInfo_t *ci){
    refEntity_t legs={0};vec3_t lightorigin={0};
    int renderfx;float shadowPlane=0;qboolean shadow=qfalse;
    @RENDERFX@
    @LEGS@
    continued++;
}
static void run(int cod,int solid,int local,int third,int portal,int effect){
    clientInfo_t ci={0};
    centity_t *c=&cg_entities[!local];
    int expected=1,axis;
    checks++;
    memset(c,0,sizeof(*c));
    draws=lines=vertices=colors=sounds=continued=modelInfo=0;
    cgs.cod1MapEntities=cod;cg.renderingThirdPerson=third;cg.time=2100;
    tr.viewParms.isPortal=portal;
    c->currentState.number=!local;c->currentState.eType=ET_PLAYER;
    ci.legsModel=ci.headModel=ci.torsoModel=1;
    if(cod){
        media(&ci);
        assert(modelInfo==1 && !ci.legsModel && !ci.torsoModel && !ci.headModel);
    }
    ci.legsModel=solid;
    c->pe.legsRefEnt.hModel=solid;
    VectorSet(c->lerpOrigin,11,13,17);
    burning=effect==4;
    if(effect==1)c->currentState.powerups=1<<PW_INVIS;
    if(effect==2){c->currentState.powerups=1<<PW_QUAD;expected=2;}
    if(effect==3){c->currentState.powerups=(1<<PW_REGEN)|(1<<PW_BATTLESUIT);expected=3;}
    if(effect==4){c->currentState.onFireEnd=cg.time+3000;expected=3;}
    if(effect==5){c->pe.teslaDamagedTime=cg.time;expected=2;}
    legsPart(c,&ci);
    if(cod && !solid){removed+=expected;expected=0;}
    axis=!solid && (third || !local || portal);
    if(axis && cod)portalCases++;
    if(draws!=expected)badCalls++;
    if(lines!=(axis?expected:0) || vertices!=6*lines || colors!=3*lines)badAxes++;
    if(sounds!=burning)badSound++;
    if(continued!=solid || c->pe.legsRefEnt.hModel!=solid ||
       !VectorCompare(c->pe.legsRefEnt.origin,c->lerpOrigin) ||
       c->pe.legsRefEnt.entityNum!=!local)badState++;
}
int main(void){
    tr.numModels=2;tr.models[0]=models;tr.models[1]=models+1;cg.snap=&snap;
    for(int bits=0;bits<32;bits++)for(int fx=0;fx<6;fx++)
        run(bits&1,(bits>>1)&1,(bits>>2)&1,(bits>>3)&1,bits>>4,fx);
    refEntity_t re={0};
    entityState_t es={0};
    cgs.cod1MapEntities=qtrue;burning=draws=0;
    cg_entities[0].pe.teslaDamagedTime=0;
    es.eType=ET_MISSILE;
    CG_AddRefEntityWithPowerups(&re,0,TEAM_FREE,&es,vec3_origin);
    es.eType=ET_PLAYER;re.reType=RT_SPRITE;
    CG_AddRefEntityWithPowerups(&re,0,TEAM_FREE,&es,vec3_origin);
    if(draws!=2)badCalls++;
    printf("cases=%d nonbody=%d expected_skips=%d visible_null_cases=%d errors submit=%d axis=%d sound=%d state=%d\n",
           checks,draws,removed,portalCases,badCalls,badAxes,badSound,badState);
    return !!(badCalls+badAxes+badSound+badState);
}
'''


def main(args, override=None, directory=None):
    with tempfile.TemporaryDirectory(prefix="render_player_null_", dir=directory) as tmp:
        work = stage(Path(tmp))
        (work / "test.c").write_text(source(override), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/DWIN32", "/D_WINDOWS",
                        "/DCGAMEDLL", "/D_CRT_SECURE_NO_WARNINGS", "/Gy", "/Gw",
                        "/I.", "/I../game", "/I../renderer", *flags,
                        "test.c", "../game/q_math.c", "/link", "/OPT:REF", "/incremental:no"],
                       cwd=work, check=True)
        subprocess.run([work / "test.exe"], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    main(parser.parse_args())
