"""Add two diagnostic boundaries to verified M65."""
from pathlib import Path
import runpy
import json
here=Path(__file__).resolve().parent
base=here.parent/'motion-m65'
prior=runpy.run_path(str(base/'stage.py'))
once,digest=prior['once'],prior['digest']
obs=(here/'observe.inc').read_text(encoding='utf8')


def delta(files):
    pins=json.loads((base/'receipt.json').read_text())['overlay']
    if {k:digest(v.encode()) for k,v in files.items()}!=pins:
        raise ValueError('expected complete M65')
    k='gsc_host/g_cod1_actor_registry.inc'
    s=files[k]
    state,code=obs.split('void M66Input(')
    s=once(s,'static void ActorPoolReset( void ) {',state+'static void ActorPoolReset( void ) {')
    s=once(s,'memset(&m65,0,sizeof(m65));','memset(&m65,0,sizeof(m65));\n    memset(&m66,0,sizeof(m66));')
    s=once(s,'void M65Report(','void M66Input('+code+'\nvoid M65Report(')
    s=once(s,'    G_Printf("[M65]','    M66Report(slot,frame,now);\n    G_Printf("[M65]')
    a=once(files['g_active.c'],'#include "g_local.h"','#include "g_local.h"\nextern void M66Input(const gentity_t*,int,int,int,int,int,const pmove_t*);')
    n='trap_GetUsercmd( clientNum, &ent->client->pers.cmd );'
    a=once(a,n,n+'\n\tM66Input(ent,1,level.time,g_syncronousClients.integer,ent->client->pers.cmd.serverTime,ent->client->ps.commandTime,NULL);')
    n='// sanity check the command time to prevent speedup cheating'
    a=once(a,n,'M66Input(ent,2,level.time,0,0,0,NULL);\n\t'+n)
    for i in [1,2]:
        n='M65Player(%d,ent,-1,0);'%i
        a=once(a,n,n+'\n\tM66Input(ent,%d,level.time,0,0,0,&pm);'%(i+2))
    return {**files,k:s,'g_active.c':a}


def candidate(game,xwork):
    return delta(prior['candidate'](game,xwork))
