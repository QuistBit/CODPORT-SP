from pathlib import Path
w=Path('build/native-game-runtime/iteration-0456')
j=w/'joint'
base=w.parent/'iteration-0454/joint'
g=w/'candidate-src/src/game'
def read(p):return p.read_text(encoding="utf-8-sig")
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data,name
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['frame.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr','extracted.inc','dispatch.inc','probe.inc','bank.inc','life.inc','basic.inc','engine.c',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
def body(src,name):
    start=src.index(name)
    return src[start:src.index('\n}',start)+2]+'\n'
raw=read(g/'g_active.c')
save('endframe.inc',raw[raw.index('void ClientEndFrame( gentity_t *ent ) {'):].rstrip()+'\n')
save('think.inc','\n'.join(body(raw,s) for s in ['qboolean ClientInactivityTimer(','void    G_TouchTriggers(','void ClientImpacts(','void ClientThink_real(','void ClientThink( int','void G_RunClient(']))
main=read(g/'g_main.c')
cv=main.index('} cvarTable_t;')
decl=main[main.rindex('typedef struct {',0,cv):cv+len('} cvarTable_t;')]
table='\n'.join(x for x in main.splitlines() if any(' &'+n+',' in x for n in ('pmove_fixed','pmove_msec','bg_prone_yawcap','bg_prone_softyawedge','g_playerTrailTime')))
assert len(table.splitlines())==5
register=main[main.index('void G_RegisterCvars( void ) {'):].split('if ( remapped )')[0]+'(void)remapped;\n}\n'
save('register.inc',decl+'\nstatic cvarTable_t gameCvarTable[]={\n'+table+'\n};\nstatic int gameCvarTableSize=5;\n'+register)
host=read(base/'host.c').replace('extern void compare454(void);int n;compare454();','int n;G_RegisterCvars();series456();')
host=host.replace('checks454==42','checks454==18 && links456==15 && areas456==11')
host=host.replace('printf("post calls=%d changed=%d\\n",calls454,changed454);','printf("commands=%d links=%d areas=%d timer=%d\\n",commands456,links456,areas456,calls456);')
host=host.replace('    G_Cod1EntityMapEnd();endOwner();','    rebirth456();G_Cod1EntityMapEnd();endOwner();')
save('host.c',host)
player=read(base/'player.inc')
player=player.replace('scenario<5&&g_clients[0].ps.stats[STAT_HEALTH]==100','scenario<5&&g_clients[0].ps.stats[STAT_HEALTH]==(scenario==2?0:100)')
player=player.replace('comparePlayer(e->r.currentAngles,(float[3]){12,-15,21});','comparePlayer(e->r.currentAngles,(float[3]){0,0,0});')
player=player.replace("CHECK(!g_clients[0].ps.cod1LinkMode);","CHECK(g_clients[0].ps.cod1LinkMode==(scenario==2?4:0));")
save('player.inc',player)
save('exercise.inc',read(w/'exercise.inc'))
old=read(base/'movement.c')
pm=read(g/'bg_pmove.c')
idx=pm.index('int Pmove( pmove_t *pmove ) {')
pm=pm[:pm.index('\tint finalTime;',idx)]+'    abort();\n}\n'
at='    PM_Weapon();\n    return 1;'
assert pm.count(at)==1
pm=pm.replace(at,'''    PM_Weapon();
    {extern void after456(pmove_t *,int);after456(m,slice->msec);}
    return 1;''')
more=old[old.index('\nvmCvar_t g_reloading;'):old.index('void compare454(')]
save('movement.c', '#define GAMEDLL 1\n#define COD1_GSC_TEST_WIP 1\n'+pm+more)
