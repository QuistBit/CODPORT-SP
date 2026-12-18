"""M67. Compose the exact E0659/X52/M66 chain, emit LF UTF-8 once."""
from pathlib import Path
import sys,runpy,hashlib,json

here=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def patch(files,game,once):
    r=dict(files)
    for k in ('g_client.c','bg_pmove.c','bg_slidemove.c','bg_cod1_step.h','cod_step.c'):
        r[k]=(game/k).read_text(encoding='utf8')
    reg='gsc_host/g_cod1_actor_registry.inc'
    state,logic=(here/'observe.inc').read_text(encoding='utf8').split('static M67Row *M67New')
    s=once(r[reg],'static void ActorPoolReset( void ) {',state+'static void ActorPoolReset( void ) {')
    s=once(s,'memset(&m66,0,sizeof(m66));','memset(&m66,0,sizeof(m66));\n    memset(&m67,0,sizeof(m67));')
    r[reg]=once(s,'void M65Report(','static M67Row *M67New'+logic+'\nvoid M65Report(')
    s=once(r['g_main.c'],'M65Report(p->ref.slot,p->gameFrame,p->now);',
        'M65Report(p->ref.slot,p->gameFrame,p->now);\n                {extern void M67End(int);M67End(0);}')
    marker='        if(X42Started(level.framenum))G_Printf("[X42] finish'
    r['g_main.c']=once(s,marker,'        {extern void M67End(int);M67End(1);}\n'+marker)
    decl='#include "g_local.h"'
    for k in ('g_active.c','g_client.c'):
        r[k]=once(r[k],decl,decl+'\nextern void M67Client(const gentity_t*,int,const pmove_t*,int,int);')
    n='ClientThink( ent - g_entities );'
    r['g_client.c']=once(r['g_client.c'],n,'M67Client(ent,1,NULL,-1,g_syncronousClients.integer);\n\t'+n+'\n\tM67Client(ent,2,NULL,-1,0);')
    a=r['g_active.c']
    for anchor,kind,ptr,slot,arg in [
        ('M66Input(ent,1,level.time,g_syncronousClients.integer,ent->client->pers.cmd.serverTime,ent->client->ps.commandTime,NULL);',3,'NULL','-1','g_syncronousClients.integer'),
        ('ent->client->pers.cmd.serverTime = level.time;',4,'NULL','-1','g_syncronousClients.integer'),
        ('M66Input(ent,3,level.time,0,0,0,&pm);',5,'&pm','-1','pm.ps->pm_type'),
        ('M66Input(ent,4,level.time,0,0,0,&pm);',6,'&pm','-1','monsterslick'),
        ('M65Player(3,ent,-1,0);',7,'&pm','-1','0'),
        ('other = &g_entities[ pm->touchents[i] ];',8,'pm','pm->touchents[i]','i'),
        ('M65Player(7,ent,-1,0);',9,'pm','pm->touchents[i]','i'),
        ('M65Player(8,ent,-1,0);',10,'pm','pm->touchents[i]','i'),
        ('M65Player(4,ent,-1,0);',11,'&pm','-1','0')]:
        a=once(a,anchor,anchor+f'\n\tM67Client(ent,{kind},{ptr},{slot},{arg});')
    r['g_active.c']=a
    guard='#if defined(GAMEDLL) && defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
    decl='#include "bg_local.h"'
    for k in ('bg_pmove.c','bg_slidemove.c'):
        r[k]=once(r[k],decl,decl+'\n'+guard+'''extern void M67PM(const pmove_t*,int,int,int,const trace_t*);
#define M67_NOTE(p,k,n,a,t) M67PM(p,k,n,a,t)
#define M67_ADD(k,n,t) do {int m67old=pm->numtouch,m67id=(n); PM_AddTouchEnt(m67id); M67PM(pm,k,m67id,m67old,t);}while(0)
#else
#define M67_NOTE(p,k,n,a,t) ((void)0)
#define M67_ADD(k,n,t) PM_AddTouchEnt(n)
#endif''')
    p=r['bg_pmove.c']
    anchor='PmoveSingle( pmove );'
    if p.count(anchor)!=2:raise ValueError('substeps')
    p=p.replace(anchor,'M67_NOTE(pmove,12,-1,0,NULL);\n\t\t'+anchor+'\n\t\tM67_NOTE(pmove,14,-1,0,NULL);')
    p=once(p,'pm->numtouch = 0;','pm->numtouch = 0;\n\tM67_NOTE(pm,13,-1,0,NULL);')
    p=once(p,'pml.groundTrace = trace;\n\n\t// do something corrective','pml.groundTrace = trace;\n\tM67_NOTE(pm,18,trace.entityNum,0,&trace);\n\n\t// do something corrective')
    r['bg_pmove.c']=once(p,'PM_AddTouchEnt( trace.entityNum );','M67_ADD(15,trace.entityNum,&trace);')
    s=once(r['bg_slidemove.c'],'PM_AddTouchEnt( trace.entityNum );','M67_ADD(16,trace.entityNum,&trace);')
    anchor='pm->trace( &trace, pm->ps->origin, pm->mins, pm->maxs, end, pm->ps->clientNum, pm->tracemask );'
    r['bg_slidemove.c']=once(s,anchor,anchor+'\n\t\tM67_NOTE(pm,19,trace.entityNum,0,&trace);')
    s=once(r['bg_cod1_step.h'],'PM_AddTouchEnt(PM_FromCodEntity(m.touches[i]));',
           'M67_ADD(17,PM_FromCodEntity(m.touches[i]),NULL);')
    s=once(s,'out->fraction = tr.fraction;', 'M67_NOTE(move,20,tr.entityNum,(int)mask,&tr);\n    out->fraction = tr.fraction;')
    n='cod_step(&m, gravity, PM_Cod1Trace, pm);'
    r['bg_cod1_step.h']=once(s,n,'M67_NOTE(pm,22,-1,0,NULL);\n    '+n+'\n    M67_NOTE(pm,23,-1,m.touch_count,NULL);')
    n='        touch(m,tr.entity);'
    r['cod_step.c']=once(r['cod_step.c'],n,guard+'''        {
            extern void M67Core(const void*,int,int,int,unsigned,const float*,int,int);
            int old=m->touch_count;
            touch(m,tr.entity);
            M67Core(ctx,tr.entity,old,m->touch_count,m->trace_mask,&tr.fraction,tr.startsolid,tr.allsolid);
        }
#else
'''+n+'\n#endif')
    return r

def compose(game,xwork):
    m=runpy.run_path(str(here.parent/'motion-m66/stage.py'))
    files=m['candidate'](game,xwork)
    pins=json.loads((here.parent/'motion-m66/receipt.json').read_text())['overlay']
    if {k:sha(s.encode()) for k,s in files.items()}!=pins:raise ValueError('M66')
    return patch(files,game,m['once'])

def candidate(game,xwork):
    game,xwork=Path(game),Path(xwork)
    pins=json.loads((here/'receipt.json').read_text())
    for key,root in [('game',game),('xwork',xwork),('motion',here.parent)]:
        for name,digest in pins[key].items():
            data=(root/name).read_bytes()
            if key!='game':data=data.replace(b'\r\n',b'\n')
            if sha(data)!=digest:raise ValueError(f'{key}/{name}')
    out=compose(game,xwork)
    if {k:sha(s.encode()) for k,s in out.items()}!=pins['overlay']:raise ValueError('M67 overlay')
    return out

if __name__=='__main__':
    game,xwork,dest=map(Path,sys.argv[1:])
    files=candidate(game,xwork)
    dest.mkdir(parents=True,exist_ok=False)
    for k,s in files.items():
        p=dest/k;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(s.encode())
        print(sha(p.read_bytes()),k)
