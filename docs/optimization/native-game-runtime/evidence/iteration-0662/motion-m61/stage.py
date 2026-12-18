"""M61 private overlay. Supply untouched E0659 src/game, not a prior overlay."""
from pathlib import Path
import runpy
import hashlib

HERE=Path(__file__).resolve().parent
prior=runpy.run_path(str(HERE.parent/'motion-m60/stage.py'))
once=prior['once']


def text(name):
    return (HERE/(name+'.inc')).read_text(encoding='utf8')


def observe(h):
    # The original live and first-row callers retain their immediate free.
    key='const C1MapPerception*update,const C1FirstSightOwner*first,C1FirstSightResult*out){'
    h=once(h,key,key[:-2]+',C1ActorSight**keep){')
    h=once(h,'ActorSightSample(p,t,error,cap,update,NULL,NULL);',
           'ActorSightSample(p,t,error,cap,update,NULL,NULL,NULL);')
    h=once(h,'ActorSightSample(&h.plan,t,why,cap,NULL,&h,out);',
           'ActorSightSample(&h.plan,t,why,cap,NULL,&h,out,NULL);')
    h=once(h,' cod1Sight=NULL;free(o);',''' cod1Sight=NULL;
 if(ok&&keep&&first&&first->entry){
  /* The local ref dies on return. Only immutable source data survive.
   * first and its borrowed row belong to the still live M61Frame. */
  o->ref=NULL;*keep=o;
 }else free(o);''')
    start=h.index('int E0659Observe(const C141Seal*p,M59Exchange*x){')
    body=h[start:h.index('\n}\n',start)+2]
    s=once(body,'int E0659Observe(const C141Seal*p,M59Exchange*x){',
           'static int E0659Observe(const C141Seal*p,M59Exchange*x,M61Frame*q){')
    s=once(s,' C1FirstSightOwner h={0};',' C1FirstSightOwner*h=&q->owner;')
    s=once(s,' C1MCPrepared row={0};',' C1MCPrepared*row=&q->row;')
    s=once(s,'&row.lease','&row->lease')
    s=once(s,' row.identity=', ' row->identity=')
    s=once(s,'h.borrowed=&row;memcpy(&h.prepared,&row,sizeof(row));',
           'h.borrowed=row;memcpy(&h.prepared,row,sizeof(*row));')
    s=s.replace('h.','h->')
    if s.count('ActorFirstSightSame(&h)')!=2:raise ValueError('owner checks')
    s=s.replace('ActorFirstSightSame(&h)','ActorFirstSightSame(h)')
    s=once(s,'M59Sample(&h,x,&before)','M59Sample(h,x,&before)')
    s=once(s,'NULL,&h,&out);','NULL,h,&out,captured?&q->source:NULL);')
    s=once(s,' if(captured)M59Finish(x,&h,&out,&before);',''' if(captured){
  M59Finish(x,h,&out,&before);
  memcpy(&q->before,&before,sizeof(before));
  memcpy(&q->result,&out,sizeof(out));
 }''')
    return once(h,body,text('frame')+s+'\n'+text('consume'))


def queue(m):
    m=once(m,'extern int E0659Observe(const C141Seal*,M59Exchange*);',
           'extern int M61WithSight(const C141Seal*,M59Exchange*,void*);')
    m=once(m,'} M58Txn;', '''    const M59Exchange*m61Summary;
    int m61Phase,m61Read;
} M58Txn;''')
    key='static void E0659Visit(M58Txn*tx){'
    m=once(m,key,text('gate')+key)
    start=m.index('            x.id=tx->turn.id;')
    stop=m.index('        if(before){\n            int end=M59Outer',start)
    m=once(m,m[start:stop],'''            memcpy(&x.id,&tx->turn.id,sizeof(x.id));x.stamp=tx->turn.stamp;
            memcpy(&x.aim,&tx->aim,sizeof(x.aim));
            if(tx->m61Phase||tx->m61Summary){tx->phase=M58_CANCELLED;before=0;}
            else {tx->m61Summary=&x;tx->m61Phase=1;}
        }
        rc=M61WithSight(p,before?&x:NULL,tx);
        if(before){
            sampled=rc==1&&x.stable==1&&M59Outer(tx,p);
            read=tx->m61Read;
            if(x.provider>0&&(!sampled||tx->m61Phase!=3||tx->m61Summary!=&x))x.provider=-4;
            tx->m61Summary=NULL;tx->m61Phase=4;
        }
''')
    m=once(m,'            if(!end)tx->phase=M58_CANCELLED;', '''            if(!end||x.provider<0)tx->phase=M58_CANCELLED;
            if(!end||x.provider<=0){
                x.targetSerial=0;x.rowTime=0;x.joined=0;
                if(!end)x.provider=-5;
            }''')
    m=once(m,' miss=%d missing=%x',' miss=%d provider=%d targetSerial=%llu rowTime=%u joined=%d missing=%x')
    return once(m,'x.order,x.miss,0x7fu);',
                'x.order,x.miss,x.provider,(unsigned long long)x.targetSerial,x.rowTime,x.joined,0x7fu);')


def candidate(game):
    files=prior['candidate'](Path(game))
    main,host='g_main.c','gsc_host/g_cod1_entity_host.c'
    pins={main:'b5b348336b27237f3cd61a265fb5177fef184f20e9dab4aee2a869f5c194f8b6',
          host:'10299f9a21630b47ac7188d52f3d61aa5965aa01590b34d0da3ccf56d5c68f16',
          'gsc_host/g_cod1_actor_registry.inc':'1a0d77f54c85c40d01a971d43c34108f68bff58482c1b520730e0b8971d9698a'}
    for k,digest in pins.items():
        if hashlib.sha256(files[k].encode()).hexdigest()!=digest:
            raise ValueError(k)
    for k in (main,host):
        files[k]=once(files[k],'} M59Exchange;','''    int provider,joined;
    unsigned rowTime;
    uint64_t targetSerial;
} M59Exchange;''')
    files[main]=queue(files[main])
    files[host]=observe(files[host])
    return files
