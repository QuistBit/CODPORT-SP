from pathlib import Path
w=Path('build/native-game-runtime/iteration-0443')
base=w.parent/'iteration-0440/joint'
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
save('engine.c',text(base/'engine.c').replace('COD1_STATE_ABI==83','COD1_STATE_ABI==84'))
save('host.c',text(base/'host.c').replace('int n;setvbuf','int n;frames=fopen("ps.bin","wb");CHECK(frames);setvbuf')
    .replace('    reportPlayer();','    reportPlayer();CHECK(ftell(frames)==42*sizeof(playerState_t));fclose(frames);'))
code=text(base/'player.inc').replace('cod1PlayerLife->link.mode','g_clients[0].ps.cod1LinkMode').replace(
    'cod1PlayerLife->link.accumulated','g_clients[0].ps.cod1LinkAngles')
code=code.replace('static int playerPhase','static FILE *frames;\nstatic int playerPhase')
code=code.replace('    ++packed;', '''    CHECK(fwrite(&g_clients[0].ps,sizeof(playerState_t),1,frames)==1);
    ++packed;''')
code=code.replace('    Cod1LinkPlayerSpawn(e,token);','''    c->ps.cod1LinkMode=5;c->ps.cod1LinkAngles[2]=63;
    Cod1LinkPlayerSpawn(e,token);
    CHECK(!c->ps.cod1LinkMode && !c->ps.cod1LinkAngles[2]);''')
code=code.replace('    c->noclip=scenario==3;', '''    c->noclip=scenario==3;
    G_Cod1PlayerLinkInput(g_entities);
    CHECK(c->ps.cod1LinkMode==(scenario==3?2:scenario==2?5:1));
    CHECK(c->ps.pm_type==priorMode);''')
code=code.replace('CHECK(!g_clients[0].ps.cod1LinkMode);++skipTails;', 'CHECK(g_clients[0].ps.cod1LinkMode==2);++skipTails;')
code=code.replace('if(scenario==7)g_entities[144].r.currentOrigin[1]+=17;',
    'if(scenario==7){if(backend)g_clients[0].ps.cod1LinkAngles[1]+=41;else g_entities[144].r.currentOrigin[1]+=17;}')
code=code.replace('(boundMode?boundMode-1:0)','(boundMode==2?2:boundMode-1)')
code=code.replace('    ++detachTails;', '''    g_clients[0].noclip=0;
    G_Cod1PlayerLinkInput(g_entities);
    CHECK(!g_clients[0].ps.cod1LinkMode);
    comparePlayer(held,g_clients[0].ps.cod1LinkAngles);
    ++detachTails;''')
save('player.inc',code)
