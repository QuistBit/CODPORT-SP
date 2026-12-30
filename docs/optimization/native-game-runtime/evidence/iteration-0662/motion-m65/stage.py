"""Private M64 extension. Pass all six M64 strings and the real GAME root."""
from pathlib import Path
import runpy
import json

here=Path(__file__).resolve().parent
base=here.parent/'motion-m64'
m64=runpy.run_path(str(base/'stage.py'))
once,digest=m64['once'],m64['digest']
pre=(here/'begin.inc').read_text(encoding='utf8')
post=(here/'publish.inc').read_text(encoding='utf8')


def delta(files,game):
    if {k:digest(v.encode()) for k,v in files.items()}!=json.loads((base/'receipt.json').read_text())['overlay']:
        raise ValueError('expected complete M64')
    active='g_active.c'
    registry='gsc_host/g_cod1_actor_registry.inc'
    a=(Path(game)/active).read_text(encoding='utf8')
    if digest(a.encode())!='ffdc39a2da3f63b01ee530edf3346c88945be27774bd804b17dc464ee8d91548':
        raise ValueError('g_active.c')
    k=files[registry]
    k=once(k,'static void ActorPoolReset( void ) {',pre+'\nstatic void ActorPoolReset( void ) {')
    k=once(k,'memset(&m60Birth,0,sizeof(m60Birth));','memset(&m60Birth,0,sizeof(m60Birth));\n    memset(&m65,0,sizeof(m65));')
    for kind in ('Actor','Sentient'):
        s='static void ActorRetire'+kind+'( uint32_t index ) {'
        k=once(k,s,s+'\n    M65Retire();')
    k=once(k,'        m60Cleared=1;', '        M65Start(&ref,(uint32_t)ai);\n        m60Cleared=1;')
    k=once(k,'if(player)m60Cleared=1;', 'if(player){M65Start(&ref,COD1_ACTOR_NO_INDEX);m60Cleared=1;}')
    k=once(k,'M60Born(&lease,m60Cleared);','M60Born(&lease,m60Cleared);\n    M65Publish(&lease);')
    k=once(k,'#include "g_cod1_actor_observation.inc"',post+'\n#include "g_cod1_actor_observation.inc"')
    a=once(a,'#include "g_local.h"','#include "g_local.h"\nextern void M65Player(unsigned,gentity_t*,int,unsigned);')
    def at(s,site,after=False,slot='-1',bits='0'):
        nonlocal a
        tap=f'M65Player({site},ent,{slot},{bits});'
        a=once(a,s,s+'\n\t'+tap if after else tap+'\n\t'+s)
    at('monsterslick = Pmove( &pm );',1)
    at('monsterslick = Pmove( &pm );',2,True)
    at('ClientImpacts( ent, &pm );',3)
    at('ClientImpacts( ent, &pm );',4,True)
    for anchor,site,slot,peer in [('other = &g_entities[ pm->touchents[i] ];',5,'pm->touchents[i]','other'),
                                  ('if ( hit->touch ) {',6,'touch[i]','hit')]:
        flags='(ent->touch?1u:0u)|('+peer+'->touch?2u:0u)|((ent->r.svFlags&SVF_BOT)?4u:0u)'
        at(anchor,site,site==5,slot,flags)
    for site,call in enumerate(('ent->touch( ent, other, &trace );','other->touch( other, ent, &trace );',
                                'hit->touch( hit, ent, &trace );','ent->touch( ent, hit, &trace );',
                                'Pmove( &pm ); // JPW NERVE'),7):at(call,site)
    key='x.sourceAt,geometry,0x7fu);'
    main=once(files['g_main.c'],key,key+'''
            if(sampled&&end){
                extern void M65Report(unsigned,int,int);
                M65Report(p->ref.slot,p->gameFrame,p->now);
            }''')
    return {**files,registry:k,active:a,'g_main.c':main}


def candidate(game,xwork):
    return delta(m64['candidate'](game,xwork),game)
