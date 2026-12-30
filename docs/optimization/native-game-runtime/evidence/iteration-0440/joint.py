from pathlib import Path
import sys,zipfile,hashlib,json
w=Path('build/native-game-runtime/iteration-0440')
base=w.parent/'iteration-0439/joint'
j=w/'joint'
src=w/'candidate-src/src'
g=src/'game'
h=g/'gsc_host'
def text(p):return p.read_text(encoding="utf-8-sig")
def piece(p,b,e):
    raw=text(p)
    start=raw.index(b)
    return raw[start:raw.index(e,start)].rstrip()
def save(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (j/name).read_bytes()==data
    else:
        (j/name).parent.mkdir(exist_ok=True,parents=True)
        (j/name).write_bytes(data)
for name in ['basic.inc','frame.inc','session_fixture.inc','model_fixture.inc','spatial.inc','driver.inc','first.atr','second.atr','extracted.inc','dispatch.inc','probe.inc','bank.inc',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    save(name,(base/name).read_bytes())
save('player.inc',text(Path(__file__).parent/'player.inc').rstrip()+'\n')
save('life.inc','\n'.join(x for x in text(base/'life.inc').splitlines() if not x.startswith('#define G_Cod1PlayerLifetime'))+'\n')
raw=text(g/'g_active.c')
save('endframe.inc',raw[raw.index('void ClientEndFrame( gentity_t *ent ) {'):].rstrip()+'\n')
a=text(base/'host.c')
a=a.replace('#include "extracted.inc"', '''#include "extracted.inc"
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_player_lifetime.h"
int G_Cod1EntityStorageProtected(const void *p,size_t n){abort();return 1;}
int G_Cod1StartupPlayerPath(const GscEntityRef *q,cod1PlayerLifetime_t *r){abort();return 0;}
void G_Cod1EntityLinkPlayerBorn(const GscEntityRef *);
int G_Cod1EntityLinkPlayerBound(const GscEntityRef *);
int G_Cod1EntityLinkPlayerVisit(const GscEntityRef *,uint64_t,int (*)(void *,const float *),void *);
#include "g_cod1_player_lifetime.inc"''')
a=a.replace('void tagReturn(int status,','#include "player.inc"\nvoid tagReturn(int status,')
a=a.replace('    if(!which)return;', '''    if(playerPhase==2&&scenario==5){CHECK(row->hasMatrix);g_entities[144].r.currentOrigin[0]+=50;}
    if(!which)return;''')
a=a.replace('    G_Cod1EntityBorn(g_entities);','    spawnHuman();')
a=a.replace('    CHECK(cod1EntityLinks[143].named&&savedTag.index==0);','    CHECK(cod1EntityLinks[143].named&&savedTag.index==0);\n    bindHuman();')
a=a.replace('static void visitTail(gentity_t *e){\n    if(level.time!=17000)return;', 'static void visitTail(gentity_t *e){\n    if(level.time!=17000){afterDetach(e);return;}')
a=a.replace('    ++matched;','    ++matched;\n    which=0;checkHuman(e,frame);which=3;')
a=a.replace('    replaceParent();','    releaseHuman();\n    replaceParent();')
a=a.replace('    level.maxclients=0;','    CHECK(level.maxclients==1);')
a=a.replace('    reportReplacements();','    reportReplacements();\n    reportPlayer();')
save('host.c',a)
a=text(base/'engine.c')
mark='static void linkProbe(sharedEntity_t *ent) {'
a=a.replace(mark,mark+'''
    if(!ent->s.number){
        extern void playerPublished(void *);
        assert(ent==SV_GentityNum(0));ent->r.linked=qtrue;playerPublished(ent);return;
    }''')
save('engine.c',a)
