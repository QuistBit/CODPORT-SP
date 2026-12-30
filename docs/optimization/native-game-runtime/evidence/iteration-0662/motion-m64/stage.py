"""Read-only diagnostic overlay on the exact M63 candidate."""
import json
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent
base=HERE.parent/'motion-m63'
prior=runpy.run_path(str(base/'stage.py'))
once,digest=prior['once'],prior['digest']
definition="""typedef struct {
    uint64_t serial,epoch;
    unsigned count,actorMask,player,si1,ai1,slot,generation,bits;
} M64Index;
"""
inspect=(HERE/'inspect.inc').read_text(encoding='utf8')


def delta(files):
    pins=json.loads((base/'receipt.json').read_text())['overlay']
    if {k:digest(s.encode()) for k,s in files.items()}!=pins:
        raise ValueError('expected complete M63')
    main,host='g_main.c','gsc_host/g_cod1_entity_host.c'
    def extend(s):
        s=once(s,'} M59Exchange;', ' M64Index candidate;\n} M59Exchange;')
        return once(s,'typedef struct {\n    GscEntityRef outer,subject;',definition+'typedef struct {\n    GscEntityRef outer,subject;')
    m,h=map(extend,(files[main],files[host]))
    h=once(h,'static void M59Finish(',inspect+'\nstatic void M59Finish(')
    h=once(h,'        x->sources=b->all.sources;', '''        if(!M64Inspect(&b->all,&h->prepared.lease,&x->candidate)){
            x->sourceRc=51;x->blocks|=256;return;
        }
        x->sources=b->all.sources;''')
    m=once(m,'            char detail[256]', '''            char geometry[224]="index=unavailable";
            if(sampled&&end&&x.stable&&x.sourceRc==43&&x.candidate.si1==x.sourceAt&&x.sourceAt){
                const M64Index*c=&x.candidate;
                Com_sprintf(geometry,sizeof(geometry),
                    "index=geometry count=%u closeActors=%08x closePlayer=%u si1=%u ai1=%u entity=%u gen=%u epoch=%llu serial=%llu xy2=%08x",
                    c->count,c->actorMask,c->player,c->si1,c->ai1,c->slot,c->generation,
                    (unsigned long long)c->epoch,(unsigned long long)c->serial,c->bits);
            }else if(x.sourceRc==49&&x.stable&&!x.candidate.count)
                Com_sprintf(geometry,sizeof(geometry),"index=allDistant");
            char detail[256]''')
    m=once(m,' at=%u history=unknown',' at=%u %s link=unknown timer770=unknown history=unknown')
    m=once(m,'x.sourceRc,x.sourceAt,0x7fu);','x.sourceRc,x.sourceAt,geometry,0x7fu);')
    return {**files,main:m,host:h}


def candidate(game,xwork):
    return delta(prior['candidate'](Path(game),Path(xwork)))
