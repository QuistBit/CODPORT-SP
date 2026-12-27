"""Verify the mapping of a placed CoD spawn foot to playerState and telefrag bounds."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import extract, routine, GAME, ROOT


PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "g_local.h"
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_actor.h"
#include "bg_cod1_script_entity.h"

level_locals_t level;
vmCvar_t g_gametype;
gclient_t g_clients[MAX_CLIENTS];
gentity_t g_entities[MAX_GENTITIES];
static int map,capture;
static GscEntityRef owner;
qboolean G_Cod1MapEntities(void){return map?qtrue:qfalse;}
int G_Cod1EntityCapture(const gentity_t *spot,GscEntityRef *out){
    if(!capture||spot!=g_entities+128)return 0;
    *out=owner;return 1;
}
int G_Cod1EntitySameAllocation(const GscEntityRef *ref){
    return ref->slot==128&&ref->generation==5&&ref->epoch==17;
}
void G_Cod1SpawnPointThink(gentity_t *ent){(void)ent;}
"""


POST = r"""
static void setup(float foot) {
    gentity_t *s=g_entities+128;
    C1SpawnPoint *r=cod1SpawnPoints+128;
    level.maxclients=1;level.clients=g_clients;
    memset(g_clients,0,sizeof(*g_clients));
    memset(g_entities,0,sizeof(*g_entities));
    memset(s,0,sizeof(*s));memset(r,0,sizeof(*r));
    g_entities->client=g_clients;g_clients->pers.connected=CON_CONNECTED;
    map=capture=1;g_gametype.integer=GT_SINGLE_PLAYER;
    owner.slot=128;owner.generation=5;owner.epoch=17;
    r->ref=owner;r->phase=3;r->due=850;
    s->think=G_Cod1SpawnPointThink;
    s->classname=r->classname="info_player_deathmatch";
    VectorSet(s->s.origin,-1920,1.25f,foot);
    VectorCopy(s->s.origin,s->r.currentOrigin);
    s->s.groundEntityNum=ENTITYNUM_WORLD;
    r->shared=s->r;r->state=s->s;
}
int main(void){
    gentity_t *s=g_entities+128;
    vec3_t origin,lo,hi;
    C1SpawnPoint *r=cod1SpawnPoints+128;
    int i,k;
    for(i=-100;i<=100;i++){
        float foot=i*4.f+.125f;
        setup(foot);
        VectorCopy(s->s.origin,origin);origin[2]+=9;
        G_PlayerSpawnBounds(s,lo,hi);
        G_PlayerSpawnDimensions(g_entities,g_clients,s,origin);
        assert(origin[0]==-1920&&origin[1]==1.25f&&origin[2]==foot+24);
        assert(lo[0]==-1935&&hi[0]==-1905&&lo[1]==-13.75f&&hi[1]==16.25f);
        assert(lo[2]==foot&&hi[2]==foot+72);
        assert(origin[2]+g_clients->ps.viewheight==foot+60);
        for(k=0;k<3;k++){
            assert(origin[k]+g_clients->ps.mins[k]==lo[k]);
            assert(origin[k]+g_clients->ps.maxs[k]==hi[k]);
        }
        assert(!memcmp(&s->s,&r->state,sizeof(s->s))&&!memcmp(&s->r,&r->shared,sizeof(s->r)));
    }
    for(i=0;i<19;i++){
        setup(.125f);
        switch(i){
          case 0:r->phase=-1;break;
          case 1:r->phase=0;break;
          case 2:r->phase=1;s->nextthink=r->due;break;
          case 3:r->phase=2;break;
          case 4:capture=0;break;
          case 5:owner.generation++;break;
          case 6:owner.epoch++;break;
          case 7:r->ref.generation--;break;
          case 8:s->s.groundEntityNum=ENTITYNUM_NONE;break;
          case 9:s->r.currentOrigin[2]++;break;
          case 10:s->think=NULL;break;
          case 11:s->nextthink=123;break;
          case 12:map=0;break;
          case 13:g_gametype.integer=GT_FFA;break;
          case 14:g_entities->r.svFlags=SVF_CASTAI;break;
          case 15:g_entities->r.svFlags=SVF_BOT;break;
          case 16:g_clients->sess.sessionTeam=TEAM_SPECTATOR;break;
          case 17:g_clients->pers.connected=CON_CONNECTING;break;
          case 18:level.maxclients=0;break;
        }
        VectorCopy(s->s.origin,origin);origin[2]+=9;
        G_PlayerSpawnDimensions(g_entities,g_clients,s,origin);
        assert(origin[2]==9.125f);
        if(i<14){
            G_PlayerSpawnBounds(s,lo,hi);
            assert(lo[0]==-1938&&hi[0]==-1902&&lo[2]==-23.875f&&hi[2]==48.125f);
        }
    }
    setup(0);VectorSet(origin,7,9,119);
    G_PlayerSpawnDimensions(g_entities,g_clients,NULL,origin);
    assert(origin[2]==119);
    puts("PASS 201 support elevations, exact bounds and 20 non-native or stale cases");
    return 0;
}
"""


def source():
    player = GAME / "g_client.c"
    place = ROOT / "src/game/g_cod1_spawn_point.inc"
    life = GAME / "g_cod1_player_lifetime.inc"
    src = player.read_text(encoding="utf-8")
    assert src.count("G_PlayerSpawnDimensions( ent, client, spawnPoint, spawn_origin );") == 1
    assert src.count("G_PlayerSpawnBounds( spot, mins, maxs );") == 1
    assert src.index("G_PlayerSpawnDimensions( ent,") < src.index("Cod1R200FixtureSpawn( ent,")
    return "\n".join([
        PRE,
        routine(life, "static int Cod1PlayerLifeSlot("),
        routine(life, "static int Cod1PlayerLifeSelection("),
        extract(place, "typedef struct {", "static int Cod1SpawnPointTrace("),
        extract(player, "vec3_t playerMins = {-18,", "// done."),
        routine(player, "static int Cod1PlacedPlayerStart(gentity_t *spot) {"),
        routine(player, "static void G_PlayerSpawnBounds("),
        POST,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
