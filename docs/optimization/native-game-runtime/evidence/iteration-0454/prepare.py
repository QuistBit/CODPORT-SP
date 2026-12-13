from pathlib import Path
import shutil,hashlib,json
w=Path('build/native-game-runtime/iteration-0454')
e=Path('docs/optimization/native-game-runtime/evidence')
base=w.parent/'iteration-0449'
src=base/'candidate-src/src'
p=w/'candidate-src/src'
g=p/'game'
trace=w.parent/'iteration-0450'
slices=w.parent/'iteration-0451'
def read(path):return path.read_text(encoding="utf-8-sig").rstrip()
def sub(text,a,b):
    assert text.count(a)==1,a
    return text.replace(a,b)
def save(file,code):
    raw=(code.rstrip()+'\n').encode()
    if __name__=='verify':assert file.read_bytes()==raw,file
    else:file.write_bytes(raw)
def source(name):return read(src/'game'/name)
if not p.exists() and __name__!='verify':shutil.copytree(src,p)
def part(file):return read(w/file)
h='g_cod1_player_lifetime.h'
decl="""typedef struct {
    GscEntityRef parent;
    uint64_t binding,revision;
} cod1CommandEdge_t;
int G_Cod1PlayerLinkOccupied(int);
int G_Cod1PlayerLinkEdge(const GscEntityRef *,cod1CommandEdge_t *);
int G_Cod1LinkCommand(pmove_t *);
"""
save(g/h,sub(source(h),'void G_Cod1PlayerLinkInput(',decl+'int G_Cod1PlayerLinkInput('))
life='g_cod1_player_lifetime.inc'
code=source(life)
start=code.index('void G_Cod1PlayerLinkInput(')
end=code.index('int G_Cod1PlayerLinkReady(',start)
code=code[:start]+part('input.inc')+'\n\n'+code[end:]
at=code.index('int G_Cod1PlayerLinkReady(')
save(g/life,code[:at]+part('gate.inc')+'\n\n'+code[at:])
links='gsc_host/g_cod1_entity_links.inc'
code=source(links)
code=sub(code,'static C1EntityLink cod1EntityLinks[','static uint64_t cod1PlayerBinding[MAX_CLIENTS];\nstatic C1EntityLink cod1EntityLinks[')
code=sub(code,' ActorOverlap(p,n,cod1LinkTags,',' ActorOverlap(p,n,cod1PlayerBinding,sizeof(cod1PlayerBinding))||\n ActorOverlap(p,n,cod1LinkTags,')
code=sub(code,' l=cod1EntityLinks+q.child.slot;',""" if(q.child.slot<MAX_CLIENTS){
    if(cod1PlayerBinding[q.child.slot]==UINT64_MAX)goto done;
    ++cod1PlayerBinding[q.child.slot];
 }
 l=cod1EntityLinks+q.child.slot;""")
save(g/links,code+'\n'+part('edge.inc'))
cmd=read(trace/'linkcmd.inc')
stance=read(base/'linked.inc').replace('#include "bg_cod1_link_cmd.h"','')
mode=read(base/'mode.inc').split('static int Cod1LinkInputMode')[0]
# Integrate the verified slice bodies directly, no build-time includes in GAME.
d=read(slices/'bg_cod1_link_dispatch.h')
for k in ('timer','held','motion','direction','clock','split'):
    d=d.replace('#include "'+k+'.inc"',read(slices/(k+'.inc')))
d=sub(d,'} cod1LinkProfile_t;','    int (*current)(void *);\n    void *owner;\n} cod1LinkProfile_t;')
d=sub(d,'    if(!profile->adjacent(pmove,','    if(!profile->current(profile->owner) || cod1BoundNested ||\n       !profile->adjacent(pmove,')
d=sub(d,'*request) || pm!=pmove','*request) || cod1BoundNested || !profile->current(profile->owner) || pm!=pmove')
d=sub(d,'!profile->adjacent ||','!profile->adjacent || !profile->current ||')
save(g/'bg_cod1_link_move.h','\n'.join([mode,read(trace/'geometry.inc'),read(trace/'bg_cod1_stance_trace.h'),cmd,stance,read(trace/'angle.inc'),d]))
# Only this compilation unit uses the verified wide-precision option.
posture=read(slices/'posture.inc')
posture=sub(posture,'int n,int percent){','int n,int percent,int wide){')
posture=sub(posture,'   f=CP_Div(','''   if(wide){
    double t=(double)(percent-p[j-1].percent)/(double)(p[j].percent-p[j-1].percent);
    return (float)((double)p[j-1].height+((double)p[j].height-(double)p[j-1].height)*t);
   }
   f=CP_Div(''')
posture=sub(posture,'sizeof(*x),p)','sizeof(*x),p,wide)')
posture=sub(posture,'const cod1PostureInput_t*i,int p){','const cod1PostureInput_t*i,int p,int wide){')
posture=sub(posture,'CP_Curve(s,i,p);','CP_Curve(s,i,p,wide);')
save(g/'bg_cod1_link_posture.h',posture)
code=source('bg_pmove.c')
code=sub(code,'#include "bg_cod1_posture_state.h"','''#if defined(GAMEDLL) && defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "bg_cod1_link_posture.h"
#else
#include "bg_cod1_posture_state.h"
#endif''')
start='int Pmove( pmove_t *pmove ) {'
code=sub(code,start,part('movement.inc')+'\n\n'+start+'\n'+part('entry.inc'))
save(g/'bg_pmove.c',code)
active=sub(source('g_active.c'),'    G_Cod1PlayerLinkInput(ent);','''    if(!G_Cod1PlayerLinkInput(ent)){
        G_Error("Stale player link at movement entry");
        return;
    }''')
call='monsterslick = Pmove( &pm );'
active=sub(active,call,call+'''
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(monsterslick<0 && monsterslick>=-3){
        G_Error("Bound player movement refused (%d)",monsterslick);
        return;
    }
#endif''')
save(g/'g_active.c',active)
