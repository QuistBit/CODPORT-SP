"""Compose E0659 -> M61 + the pinned X52 adapter and Session. No target writes."""
from pathlib import Path
import runpy
import hashlib
import json

HERE=Path(__file__).resolve().parent
prior=runpy.run_path(str(HERE.parent/'motion-m61/stage.py'))
once=prior['once']
X52='3d3e50379bc8cab066cf54acc7957f6f2bf79098'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def candidate(game, xwork):
    game,xwork=Path(game),Path(xwork)
    for k,v in json.loads((HERE/'x52.json').read_text()).items():
        if digest((xwork/k).read_bytes().replace(b'\r\n',b'\n'))!=v:
            raise ValueError(k)
    x=runpy.run_path(str(xwork/'x52/overlay.py'))
    files=x['candidate'](game)
    key='int X42Started(int frame){'
    files[x['host']]=once(x['checked'](game)[x['host']],key,x['host_adapter']()+'\n'+key)
    if {k:digest(s.encode()) for k,s in files.items()}!=json.loads((xwork/'x52/receipt.json').read_bytes())['generated']:
        raise ValueError('X52 output')
    others=prior['candidate'](game)
    if files.keys()&others.keys():raise ValueError('overlap')
    m,h=others['g_main.c'],others['gsc_host/g_cod1_entity_host.c']
    if digest(m.encode())!='4c9f21177ac1887c770092c902ef83169536441ff5c6ff3a9d87b0d4a770c49f' or \
       digest(h.encode())!='f003f28539caae51a6d43ef002af21df8988cdbda02cad38dcc88d9170987ee8':
        raise ValueError('M61')
    m='''#ifndef COD1_M59_X52
#define COD1_M59_X52 1
#elif COD1_M59_X52 != 1
#error M62 requires the X52 origin read
#endif
'''+m
    key='} M59Exchange;'
    m,h=[once(t,key,'''    unsigned pxy,minxy,actors,groundWord,hitWord,velocity[3],delta[3];
} M59Exchange;''') for t in (m,h)]
    h=once(h,'} M61Fresh;','''    M59Image physical;
    float nativeOrigin[3],raw[3];
} M61Fresh;''')
    h=once(h,'    status=M61Gate(ctx,p,x);','''    if(q->before.roster||!q->before.all.shortMotionInputs||
       q->before.all.completion!=q->owner.completion||
       memcmp(q->before.all.velocity,o->actor.defaults.lifeWords+3,12)||
       memcmp(q->before.all.request,o->actor.defaults.lifeWords+11,12)||
       memcmp(q->before.all.row[o->observer.sentientIndex].origin,o->body.r.currentOrigin,12)||
       memcmp(q->before.all.row[o->target.sentientIndex].origin,o->player.r.currentOrigin,12))return -6;
    status=M61Gate(ctx,p,x);''')
    h=once(h,'if(status!=1&&status!=2)return -3;', '''if(status!=2)return -3;
    memcpy(&v->physical,&q->before,sizeof(v->physical));
    memcpy(v->nativeOrigin,o->actor.nativeData.entity.origin,12);
    memcpy(v->raw,o->from.rawGoal.position,12);''')
    h=once(h,'            x->joined=fresh.sessionRead;', '''            const M60Result*r=&fresh.physical.all;
            x->joined=fresh.sessionRead;
            x->actors=r->actors;x->groundWord=fresh.physical.ground;x->hitWord=fresh.physical.hit;
            memcpy(&x->pxy,&r->playerXY2,4);memcpy(&x->minxy,&r->minActorXY2,4);
            memcpy(x->velocity,r->velocity,12);memcpy(x->delta,r->request,12);''')
    key='            G_Printf("[M59] h='
    m=once(m,key,'''            char detail[256]="physical=unavailable";
            if(sampled&&end&&x.provider==2&&x.joined==1&&read==1)
                Com_sprintf(detail,sizeof(detail),
                  "physical=held actors=%u pxy=%08x minxy=%08x pair=%08x,%08x velocity=%08x,%08x,%08x delta=%08x,%08x,%08x",
                  x.actors,x.pxy,x.minxy,x.groundWord,x.hitWord,x.velocity[0],x.velocity[1],x.velocity[2],
                  x.delta[0],x.delta[1],x.delta[2]);
'''+key)
    m=once(m,' joined=%d missing=%x',' joined=%d %s missing=%x')
    m=once(m,'x.rowTime,x.joined,0x7fu);','x.rowTime,x.joined,detail,0x7fu);')
    # The Windows SDK defines far. Keep the printed field name unchanged.
    m=once(once(m,'int roster,far,noNear,miss;', 'int roster,allDistant,noNear,miss;'),
           'x.far,x.noNear','x.allDistant,x.noNear')
    h=once(h,'int roster,far,noNear,miss;', 'int roster,allDistant,noNear,miss;')
    h=once(h,'int far,empty53330,shortMotionInputs;', 'int allDistant,empty53330,shortMotionInputs;')
    if h.count('->far')!=5:raise ValueError('far field')
    h=h.replace('->far','->allDistant').replace('.far;','.allDistant;')
    others['g_main.c']=m
    others['gsc_host/g_cod1_entity_host.c']=h
    return {**others,**files}
