from pathlib import Path
w=Path('build/native-game-runtime/iteration-0445')
base=w.parent/'iteration-0443/joint'
j=w/'joint'
g=w/'candidate-src/src/game'
def text(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['basic.inc','frame.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr','extracted.inc','dispatch.inc','probe.inc','bank.inc','life.inc',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
raw=text(g/'g_active.c')
assert raw.index('G_Cod1PlayerLinkInput(ent);')<raw.index('monsterslick = Pmove( &pm );')
save('endframe.inc',raw[raw.index('void ClientEndFrame( gentity_t *ent ) {'):].rstrip()+'\n')
save('engine.c',text(base/'engine.c'))
host=text(base/'host.c').replace('frames=fopen("ps.bin","wb");','inputs=fopen("input.bin","wb");CHECK(inputs);frames=fopen("ps.bin","wb");').replace('fclose(frames);','fclose(frames);CHECK(ftell(inputs)==16*sizeof(playerState_t));fclose(inputs);')
assert 'inputs=fopen' in host
save('host.c',host)
src=(g/'g_client.c').read_text(encoding='latin1')
prior=(base.parent/'candidate-src/src/game/g_client.c').read_text(encoding='latin1')
def bound(data,left,right):
    a=data.index(left)
    return data[a:data.index(right,a)]
assert src.index('Cod1LinkPlayerSpawn( ent, cod1LifeSpawn );')<src.index('G_PlayerSpawnDimensions( ent, client );')<src.index('ClientThink( ent - g_entities );',src.index('G_PlayerSpawnDimensions( ent, client );'))
a=src.index('vec3_t playerMins = {-18')
b=src.index('\n}',src.index('static void G_PlayerSpawnDimensions(',a))+2
legacy=bound(prior,'VectorCopy( playerMins, ent->r.mins );','client->ps.runSpeedScale')
save('dimensions.inc',src[a:b]+'\nstatic void baseline(gentity_t *ent,gclient_t *client){\n'+legacy+'}\n')
code=text(base/'player.inc').replace('static FILE *frames;', '''static FILE *frames,*inputs;
#define COD1_GSC_TEST_WIP 1
#include "dimensions.inc"
#undef COD1_GSC_TEST_WIP
static void dimensions(gentity_t *e,gclient_t *c) {
    playerState_t *ps=&c->ps;
    int flags=e->r.svFlags,team=c->sess.sessionTeam,connected=c->pers.connected,gt=g_gametype.integer;
    baseline(e,c);
    CHECK(ps->mins[0]==-18 && ps->mins[2]==-24 && ps->maxs[0]==18 && ps->maxs[2]==48);
    CHECK(ps->crouchMaxZ==24 && ps->standViewHeight==40 && ps->crouchViewHeight==16);
    for(int k=0;k<5;k++){
        if(k==0)e->r.svFlags|=SVF_CASTAI;
        if(k==1)e->r.svFlags|=SVF_BOT;
        if(k==2)c->sess.sessionTeam=TEAM_SPECTATOR;
        if(k==3)c->pers.connected=CON_DISCONNECTED;
        if(k==4)g_gametype.integer=GT_SINGLE_PLAYER+1;
        ps->standViewHeight=0;ps->crouchMaxZ=-1;
        G_PlayerSpawnDimensions(e,c);
        CHECK(ps->mins[0]==-18 && ps->maxs[0]==18 && ps->crouchMaxZ==24 && ps->standViewHeight==40);
        CHECK(!ps->cod1EyeTarget && !ps->cod1EyeHeight);
        e->r.svFlags=flags;c->sess.sessionTeam=team;c->pers.connected=connected;g_gametype.integer=gt;
    }
    ps->cod1EyeStart=999;ps->cod1EyeDown=1;
    G_PlayerSpawnDimensions(e,c);
    CHECK(ps->mins[0]==-15 && ps->mins[1]==-15 && ps->mins[2]==-24);
    CHECK(ps->maxs[0]==15 && ps->maxs[1]==15 && ps->maxs[2]==48);
    CHECK(!memcmp(ps->mins,e->r.mins,12)&&!memcmp(ps->maxs,e->r.maxs,12));
    CHECK(ps->standViewHeight==36 && ps->crouchViewHeight==16 && ps->deadViewHeight==-16);
    CHECK(ps->crouchMaxZ==26 && ps->viewheight==36 && ps->cod1EyeTarget==60 && ps->cod1EyeHeight==60);
    CHECK(!ps->cod1EyeStart && !ps->cod1EyeDown && !ps->cod1LinkMode);
}''')
a=code.index('c->ps.mins[2]=-24;')
b=code.index('e->r.linked=qtrue;',a)
code=code[:a]+'\n    '+code[b:]
code=code.replace('    Cod1LinkPlayerSpawn(e,token);','''    Cod1LinkPlayerSpawn(e,token);
    dimensions(e,c);
    if(scenario==4)c->ps.cod1EyeHeight=39.5f;''')
code=code.replace('    playerPhase=2;published=packed=errors=0;', '''    CHECK(c->ps.mins[0]==-15 && c->ps.maxs[2]==48 && c->ps.standViewHeight==36);
    CHECK(fwrite(&c->ps,sizeof(c->ps),1,inputs)==1);
    playerPhase=2;published=packed=errors=0;''')
save('player.inc',code)
