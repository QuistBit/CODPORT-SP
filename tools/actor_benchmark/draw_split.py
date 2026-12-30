"""Read the independent follow bracket and cross-check its exact draw against actor_draw.jsonl."""
from pathlib import Path
import argparse
import json

def need(ok,message):
    if not ok:raise ValueError(message)

def key(s):
    return s['frame'],s['ordinal']

def core(a):
    return (a['entity'],tuple(a['epoch']),a['generation'],a['handle'],a['sample'],a['part'],a['lod'])

def verify(splits,ordinary):
    begin,*rows,end=splits
    normal,*draws,last=ordinary
    need(isinstance(begin['hz'],int) and begin['hz']>0,'bad timer')
    need(begin['kind']=='begin' and begin['version']==1 and begin['mode'] in ('observe','drain'),'split header')
    need(normal['kind']=='begin' and normal['version']==1 and normal['hz']==begin['hz']>0,'draw header')
    need(normal['threshold']==(begin['hz']+499)//500,'threshold')
    need(end['kind']=='end' and end['dropped']==0,'dropped or unfinished probes')
    need(last==dict(kind='end',dropped=0,unmapped=0,omitted=0),'incomplete draw attribution')
    by_id={key(d):d for d in draws}
    need(len(by_id)==len(draws) and list(by_id)==sorted(by_id),'duplicate or unordered draw records')
    controls={}
    targets=[]
    previous=(-1,0)
    state_count=eye_count=0
    for s in rows:
        role=s['role']
        need(s['kind']=='probe' and role in (1,2,3,4,5,6),'unknown record')
        need(key(s)>previous and s['ordinal']>0,'probe order')
        previous=key(s)
        need(s['state_seen']>=state_count and s['eye_seen']>=eye_count,'counter regression')
        state_count,eye_count=s['state_seen'],s['eye_seen']
        need(all(type(s[k])==int and s[k]>=0 for k in ('pre','ticks','post','cycles')),'invalid timing')
        need(s['drained'] in (0,1) and (not s['drained'] or (role==1 and begin['mode']=='drain')),'unexpected drain')
        need(s['drained'] or (s['pre']==0 and s['post']==0),'unbracketed completion')
        d=by_id.get(key(s))
        need(d is not None or (role!=2 and s['ticks']<normal['threshold']),'missing draw event')
        if d is not None:
            need(all(s[k]==d[k] for k in ('ticks','shader','state','verts','indexes','time_ms','view_ms')),'draw mismatch')
            need(d['kind']=='draw' and d['scene']==1 and not d['hud'] and not d['portal'] and
                 d['pass']=='generic' and d['stage']==0 and not d['subset'] and
                 d['primitives']==2 and d['batch_indexes']==d['indexes'] and not d['omitted'] and
                 d['tex_cache'][0]==s['tex'] and d['peak']==int(s['ticks']>=normal['threshold']),'draw shape')
        if role in (1,2,5,6):
            need(0<=s['entity']<2048 and s['generation']>0 and any(s['epoch']) and
                 s['handle']>0 and s['part']==1 and s['lod']==0,'invalid owner or part')
            if d:
                need(all(core(a)==core(s) and a['shader']==s['shader'] for a in d['batch_actors']),'mixed batch')
        match=(s['frame'],s['time_ms'],s['view_ms'],core(s))
        if role in (2,6):
            need((s['state'],s['verts'],s['indexes'])==(0x100,412,2220),'head control mismatch')
            if role==2:
                need(d['material']=='skins/flesh@testhead05' and d['change']==1 and
                     len(d['batch_actors'])==1,'missing head transition')
                actor=d['batch_actors'][0]
                need(actor['surface']==2 and actor['indexes']==2220 and actor['prior_lod']==1 and
                     actor['prior_handle']==actor['handle'],'wrong previous LOD or model')
                controls[match]=s
        if role in (1,5):
            need((s['state'],s['verts'],s['indexes'])==(0x10000165,127,384),'eye geometry mismatch')
            need(s['state_seen']>0 and s['eye_seen']>0,'missing state counters')
            if d:
                need(d['material']=='skins/flesh_masked@eyesteeth' and
                     sorted((b['surface'],b['indexes']) for b in d['batch_actors'])==[(0,336),(1,48)],'wrong surfaces')
            if role==1:
                need(124250<=s['time_ms']<=125000 and match in controls,'unmatched owner or transition')
                need(s['drained']==int(begin['mode']=='drain' and not targets),'unexpected bracket position')
                targets.append((controls[match],s))
        if role==4:need(s['state']==0x10000165,'other state control')
    need(end['targets']==len(targets) and targets,'no verified target')
    need(end['drains']==sum(s['drained'] for s in rows)==int(begin['mode']=='drain'),'wrong drain count')
    return targets

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,help='main folder of one instrumented trial')
    parser.add_argument('--sealed',action='store_true',help='also read the complete Actor binary through draw_report')
    args=parser.parse_args()
    def read(name):
        return [json.loads(s) for s in (args.folder/name).read_text('ascii').splitlines()]
    try:
        split=read('actor_split.jsonl')
        ordinary=read('actor_draw.jsonl')
        pairs=verify(split,ordinary)
        if args.sealed:

            import draw_report
            p=draw_report.Profile(args.folder/'actor_profile.bin')
            draw_report.verified(p,ordinary)
            site=p.sites.index(['Renderer','R_DrawElements','scope'])
            frames={f.frame:f for f in p.frames}
            for s in split[1:-1]:
                f=frames[s['frame']]
                t=f.rows[site]
                need(f.time==s['time_ms'] and s['ordinal']<=t[1] and s['ticks']<=t[2],'out of profile range')
                need(not f.foreign,'foreign thread')
        hz=split[0]['hz']
        print('mode',split[0]['mode'],'sealed',args.sealed)
        for head,s in pairs:
            ms=lambda v:round(v*1000/hz,4)
            print('frame',s['frame'],'t',s['time_ms'],'owner',s['entity'],'head',head['ordinal'],ms(head['ticks']),
                  'eye',s['ordinal'],'drained',s['drained'],'pre/draw/post ms',
                  [ms(s[k]) for k in ('pre','ticks','post')],'thread cycles',s['cycles'],
                  'state/eye seen',s['state_seen'],s['eye_seen'])
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as exc:
        parser.error(str(exc))

if __name__=='__main__':main()
