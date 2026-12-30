"""Composable text change on the exact M62 overlay."""
from pathlib import Path
import runpy
import json

HERE=Path(__file__).resolve().parent
prior=runpy.run_path(str(HERE.parent/'motion-m62/stage.py'))
once,digest=prior['once'],prior['digest']


def part(name):
    return (HERE/(name+'.inc')).read_text(encoding='utf8')


def view():
    s=(HERE.parent/'motion-m25/owner.inc').read_text(encoding='utf8')
    if digest(s.encode())!='4c380e3383cd86a7fa3586450251bf7ae98adf80e59cdfb04566044340015d81':
        raise ValueError('M25')
    return s[s.index('typedef struct'):s.index('} M25View;')]+ '} M63View;\n'


def closure(h):
    h=once(h,'} M60Member;', ' float xy2;\n} M60Member;')
    h=once(h,'} M60Result;', ' unsigned index,closeIndex,sources;\n} M60Result;\n'+part('close'))
    h=once(h,'  if(s->activation!=p.sentientActivation[i])return 5;',
           '  z->index=i+1;\n  if(s->activation!=p.sentientActivation[i])return 5;')
    h=once(h,'if(!M60Distance(dx,dy,&checked)||checked!=d2)return 21;',
           'if(!M60Distance(dx,dy,&checked)||checked!=d2)return 21;\n  r->xy2=d2;')
    h=once(h,' if(z->actors!=p.actorReserved', ' z->index=0;\n if(z->actors!=p.actorReserved')
    h=once(h,' for(i=0;i<32;i++)if(cod1Actors[i].activation!=p.actorActivation[i]||',
           ' for(i=0;i<32;i++){z->index=i+1;if(cod1Actors[i].activation!=p.actorActivation[i]||')
    h=once(h,'(z->mask&(1u<<i))))return 14;', '''(z->mask&(1u<<i))))return 14;}
 z->index=0;
 {int issue=M63Close(l,&h->target,&p,z);if(issue)return issue;}''')
    h=once(h,'    if(!h->entry||m60Birth.failed||m60Birth.epoch!=cod1EntityEpoch||',
           '''    if(m60Birth.failed)return 35;
    if(m60Birth.epoch!=cod1EntityEpoch)return 36;
    if(!h->entry||''')
    h=once(h,' if(m60Birth.failed||\n    !G_Cod1ActorReadPool(&p,NULL,0)||p.actorRetirementCounter!=-1||\n    p.sentientRetirementCounter!=-1||p.playerReserved!=1||p.actorReserved>32||',
           ''' if(m60Birth.failed)return 35;
 if(!G_Cod1ActorReadPool(&p,NULL,0))return 37;
 if(p.actorRetirementCounter!=-1||p.sentientRetirementCounter!=-1)return 38;
 if(p.playerReserved!=1)return 39;
 if(p.actorReserved>32||''')
    return h


def delta(files):
    pins=json.loads((HERE.parent/'motion-m62/receipt.json').read_text())['overlay']
    if {k:digest(s.encode()) for k,s in files.items()}!=pins:
        raise ValueError('expected complete M62')
    main,host='g_main.c','gsc_host/g_cod1_entity_host.c'
    m,h=files[main],closure(files[host])
    m,h=[once(s,'} M59Exchange;', '''    unsigned sourceAt,sources;
    int sourceRc;
} M59Exchange;''') for s in (m,h)]
    h=once(h,'} M61Frame;', '    int fault;\n    unsigned at;\n} M61Frame;')
    h=once(h,' if(x)captured=M59Sample(h,x,&before);',''' if(x){
  captured=M59Sample(h,x,&before);
  x->sourceRc=captured?before.roster:40;
  if(captured)x->sourceAt=before.all.index;
 }''')
    h=once(h,'    if(!M59Sample(h,x,&n)||memcmp(b,&n,sizeof(n))||y->queries!=',
           '''    if(!M59Sample(h,x,&n)){if(!x->sourceRc)x->sourceRc=41;return;}
    if(!x->sourceRc&&n.roster){x->sourceRc=n.roster;x->sourceAt=n.all.index;}
    if(memcmp(b,&n,sizeof(n))){if(!x->sourceRc)x->sourceRc=42;return;}
    if(y->queries!=''')
    h=once(h,'    x->stable=1;', '''    if(!x->sourceRc){
        x->sources=b->all.sources;
        if(!b->all.allDistant){x->sourceRc=43;x->sourceAt=b->all.closeIndex;}
    }
    x->stable=1;''')
    h=once(h,'static int M61Current(const M61Frame*q,','static int M61Current(M61Frame*q,')
    h=once(h,'!M59Sample(h,x,&check)||memcmp(&q->before,&check,sizeof(check))||',
           '''!M59Sample(h,x,&check))return 0;
    if(check.roster){q->fault=check.roster;q->at=check.all.index;return 0;}
    if(memcmp(&q->before,&check,sizeof(check))||''')
    h=once(h,'/* Owned, synchronous projection only.',view()+'/* Owned, synchronous projection only.')
    h=once(h,'} M61Fresh;','} M61Fresh;\n'+part('handoff'))
    h=once(h,'    M61Fresh fresh={0};','    M61Fresh fresh={0};\n    M63Contact physical;')
    h=once(h,'        x->provider=result;', '''        if(q.fault){x->sourceRc=q.fault;x->sourceAt=q.at;}
        if(result>0&&!M63Pack(&fresh,&physical)){x->sourceRc=44;result=-7;}
        x->provider=result;''')
    h=once(h,'            x->joined=fresh.sessionRead;', '''            /* Only here may a future M57 consumer borrow &physical. */
            x->sources=physical.sources;
            x->joined=fresh.sessionRead;''')
    h=once(h,'    free(q.source);','''    if(x&&!x->sourceRc){
        if(rc!=1)x->sourceRc=45;
        else if(!x->stable)x->sourceRc=46;
        else if(x->blocks||x->chosen)x->sourceRc=47;
        else if(x->provider!=2)x->sourceRc=48;
        else x->sourceRc=49;
    }
    free(q.source);''')
    m=once(m,'            char detail[256]', '''            if((!sampled||!end||x.provider!=2||!x.joined||read!=1)&&x.sourceRc==49)x.sourceRc=50;
            char detail[256]''')
    m=once(m,' %s missing=%x grant=0',' %s sources=%u contactRc=%d at=%u history=unknown dispatch=unconfirmed missing=%x grant=0')
    m=once(m,'x.rowTime,x.joined,detail,0x7fu);','x.rowTime,x.joined,detail,x.sources,x.sourceRc,x.sourceAt,0x7fu);')
    return {**files,main:m,host:h}


def candidate(game,xwork):
    return delta(prior['candidate'](Path(game),Path(xwork)))
