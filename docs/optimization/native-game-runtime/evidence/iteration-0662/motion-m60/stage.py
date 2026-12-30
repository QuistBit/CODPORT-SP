"""M60 text overlay on the original E0659 tree. No writes or compilation."""
from pathlib import Path
import runpy
import hashlib

HERE = Path(__file__).resolve().parent
prior = runpy.run_path(str(HERE.parent/'motion-m59/stage.py'))
pin, once = prior['pin'], prior['once']


def read(name):
    return (HERE/name).read_text(encoding='utf8')


def registry(game):
    r = pin(game/'gsc_host/g_cod1_actor_registry.inc',
            'cfa9f28eb3ca6a52fb21e3c064c20c20909b7301cdffffe92df9c35455bcc633')
    reset = 'static void ActorPoolReset( void ) {\n    int i;'
    r = once(r,reset,read('birth.inc')+reset+'\n    memset(&m60Birth,0,sizeof(m60Birth));')
    for kind in ('Actor','Sentient'):
        key = 'static void ActorRetire'+kind+'( uint32_t index ) {'
        r = once(r,key,key+'\n    m60Birth.failed=1;')
    r = once(r,'    int ai = -1, si;', '    int ai = -1, si, m60Cleared=0;')
    clear = '        memset( &cod1Actors[ai], 0, sizeof( cod1Actors[ai] ) );'
    r = once(r,clear,clear+'\n        m60Cleared=1;')
    clear = '    memset( &cod1Sentients[si], 0, sizeof( cod1Sentients[si] ) );'
    r = once(r,clear,clear+'\n    if(player)m60Cleared=1;')
    last = '    ActorNativeStaticInvalidateSource(&ref);\n    *out = lease;'
    return once(r,last,'    M60Born(&lease,m60Cleared);\n'+last)


def pool():
    s = pin(HERE.parent/'motion-m38/contact.inc',
            'c5edecb63812923d36ae10a59eb1709c7a531720528699818d52ada36bc139cd')
    s = s[s.index('typedef struct'):s.index('static void M38Observe')].replace('M38','M60')
    s = once(s,'const M37Stamp*q,const gentity_t*e,int ai,','const C1FirstSightOwner*h,')
    s = once(s,'const cod1ActorLease_t*l=&q->lease;',
             '''const cod1ActorLease_t*l=&h->prepared.lease;
 const C141Seal*q=h->entry;
 const gentity_t*e;
 if(l->entity.slot>=MAX_GENTITIES)return 19;
 e=g_entities+l->entity.slot;''')
    s = once(s,'!q->ownerOpen||q->seen!=14||','')
    prior_visit = '    (q->prior.frame==q->frame&&q->prior.generation==l->entity.generation&&!q->prior.vacant)||\n'
    s = once(s,prior_visit,'')
    s = s.replace('q->frame','q->gameFrame').replace('q->tick','q->now')
    s = once(s,'||ai!=1||','||')
    s = once(s,'q->actorCounter!=-1||q->sentientCounter!=-1||','m60Birth.failed||')
    s = once(s,'!M60Pose(&k->entity,r->origin))return 6;',
             '''!M60Pose(&k->entity,r->origin))return 6;
  if(memcmp(k,m60Birth.bySentient+i,sizeof(*k)))return 20;''')
    metric = pin(HERE.parent/'motion-m25/owner.inc',
                 '4c380e3383cd86a7fa3586450251bf7ae98adf80e59cdfb04566044340015d81')
    metric = metric[metric.index('static int M25Distance('):metric.index('static int M25Dispatch(')]
    s = once(s,'double xy;', 'double xy;float checked;')
    s = once(s,'d2=(float)xy;', 'd2=(float)xy;\n  if(!M60Distance(dx,dy,&checked)||checked!=d2)return 21;')
    s = once(s,' int team;', ' int team;\n uint32_t hit;')
    s = once(s,'   peer=cod1Actors+index;', '''   peer=cod1Actors+index;
   r->hit=peer->defaults.lifeWords[60];
   if((r->hit!=2046&&r->hit!=2047)||!ActorContactCurrent(r->hit,&peer->contacts.hit))return 22;''')
    return metric.replace('M25Distance','M60Distance')+s+read('probe.inc')


def candidate(game):
    game = Path(game)
    files = prior['candidate'](game)
    m,h = files['g_main.c'],files['gsc_host/g_cod1_entity_host.c']
    for src, sha in [(m,'1d8c765f7550bb1ac4a8da750567f6dd3ac69f1343a42f891bede3d9b27ed006'),
                     (h,'f634d3c8ce281de6efb1caae703e8530102eeda72c8e6c75b297941695f74ac6')]:
        if hashlib.sha256(src.encode()).hexdigest()!=sha:
            raise ValueError('M59 candidate mismatch')
    pin(game/'gsc_host/g_cod1_actor_observation.inc',
        'f6c1415c38a6b293c0934c549c357fce56c3c9bb38b09197c34deb01e4b564fc')
    pin(game/'gsc_host/g_cod1_actor_reserve.inc',
        '37d8254fd5b72fb8cdf15bd6a718d5aad8e179c416c54c800dc05ec338e989bf')
    active = '    cod1EntityActive = cod1EntityEpoch != UINT64_MAX;'
    h = once(h,active,active+'\n    if(cod1EntityActive)m60Birth.epoch=cod1EntityEpoch;')
    key = '} C1FirstSightResult;'
    h = once(h,key,' unsigned m60Order;\n Cod1ObservationTarget m60Binding;\n'+key)
    key = '  next.row=a->observations.row[j];'
    h = once(h,key,key+'\n  if(first->entry)next.m60Order=1;')
    key = '  ActorSightStore(&next.row,&sample,d->visibilitythreshold,required?&hit:NULL,NULL,NULL);'
    h = once(h,key,key+'''
  if(first->entry){
   next.m60Order=10*next.m60Order+2;
   next.m60Binding.owner=t->entity;next.m60Binding.serial=t->serial;
   next.m60Order=10*next.m60Order+3;
  }''')
    key = '  *out=next;ok=1;goto done;'
    h = once(h,key,'  if(first->entry)next.m60Order=10*next.m60Order+4;\n'+key)
    key = '} M59Exchange;'
    m,h = [once(v,key,'    int roster,far,noNear,miss;\n    unsigned mask,reverse,order;\n'+key)
           for v in (m,h)]
    key = '/* Supplemental checks.'
    h = once(h,key,pool()+key)
    key = '    M48Read orientation;'
    h = once(h,key,'    M60Result all;\n    int roster;\n'+key)
    key = '    b->ground=a->defaults.lifeWords[6];'
    h = once(h,key,'    b->roster=M60Roster(h,&b->all);\n'+key)
    h = once(h,'    x->stable=1;', '''    x->roster=b->roster;x->order=y->m60Order;
    if(!b->roster){
        x->mask=b->all.mask;x->reverse=b->all.possibleReverse;
        x->far=b->all.far;x->noNear=b->all.empty53330;
        x->miss=M60Miss(h,y,&b->all);
    }
    if(!x->miss||!x->far||!x->noNear)x->blocks|=256;
    x->stable=1;''')
    key = ' x52=%d missing=%x grant=0'
    m = once(m,key,' x52=%d roster=%d mask=%x far=%d noNear=%d reverse=%x order=%u miss=%d missing=%x grant=0')
    m = once(m,'x.chosen,read,0x7fu);',
             'x.chosen,read,x.roster,x.mask,x.far,x.noNear,x.reverse,x.order,x.miss,0x7fu);')
    return {'g_main.c':m,'gsc_host/g_cod1_entity_host.c':h,
            'gsc_host/g_cod1_actor_registry.inc':registry(game)}
