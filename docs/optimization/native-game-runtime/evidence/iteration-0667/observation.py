"""E0669 samples. Derived from M83 with an additional clock observation.
Keep the M83 failure and the original release interval. The server bracket
covers the selection message only. Entry into the timer is not logged.
"""
import math, re


def check(ok, message):
    if not ok:
        raise ValueError(message)


def observe(lines):
    def one(pattern, lo=0, hi=None):
        hits=[i for i in range(lo,len(lines) if hi is None else hi) if re.fullmatch(pattern,lines[i])]
        check(len(hits)==1,'missing or ambiguous '+pattern)
        return hits[0]

    maps=[(i,s[8:]) for i,s in enumerate(lines) if s.startswith('Server: ')]
    check([n for _,n in maps] in (['training','us_intro'],['training','us_intro','pathfinder']),'map order')
    start,end=maps[0][0],maps[1][0]
    ui=one(r'\[E0337 UI\] stock pregame click start=1 pause=0 catcher=0',start,end)
    fade,victory,queued=[one(r'\[R229\] ORIGINAL_'+k,ui,end) for k in
                         ('MISSION_FADE_STARTED','VICTORY_SCREEN_REQUESTED','NEXT_MAP_QUEUED us_intro')]
    check(not any(s.startswith(('[E0330 ROUTE]','[E0334 STANCE] request')) for s in lines[end:]),'continued input')
    def key(s,name):
        values=re.findall(r'(?:^| )'+name+r'=(\S+)',s)
        check(len(values)==1,'field '+name)
        return values[0]

    ps=[i for i in range(ui,end) if lines[i].startswith('[E0335 PLAYER] ')]
    begins=[j for j,i in enumerate(ps) if any(re.match(r'\[E0330 OBJ\] seq=\d+ index=6 state=4 ',s) for s in lines[i:i+15])]
    check(begins and begins[0]>0,'need M1 predecessor')
    check(sum(s.startswith('[E0330 OBJ] ') and ' index=6 state=4 ' in s for s in lines[ui:end])==len(begins),'isolated objective')
    frames=[]
    requests={}
    done={}
    changes=[]
    stage=4
    for i in ps[begins[0]-1:]:
        player,inventory,stance,route=lines[i:i+4]
        seq=int(key(player,'seq'))
        snap=int(key(player,'snap'))
        event=player.split()[2]
        check(event in ('sample','release'),'snapshot event')
        for s,tag in zip((player,inventory,stance,route),('E0335 PLAYER','E0337 INVENTORY','E0334 STANCE','E0330 ROUTE')):
            check(s.startswith(f'[{tag}] {event} seq={seq} ') and int(key(s,'snap'))==snap,'mixed snapshot')
        obj=[]
        for n in range(1,12):
            m=re.fullmatch(r'\[E0330 OBJ\] seq=(\d+) index=(\d+) state=([134]) org=(-?\d+ -?\d+ -?\d+)',lines[i+3+n])
            check(m and int(m[1])==seq and int(m[2])==n,'objective row')
            obj.append(int(m[3]))
        origin=lines[i+13].split('org=')[1]
        k=obj.count(3)
        check(k in (stage,stage+1) and obj==[3]*k+([4]+[1]*(10-k) if k<11 else []),'phase or regression')
        button=''
        if frames:
            prev=frames[-1]
            check(seq>prev['q'] and snap>=prev['t'],'non-monotone sample')
            span=lines[prev['line']+15:i]
            check(not any(s.startswith(('[E0337 INVENTORY]','[E0334 STANCE] sample','[E0334 STANCE] release')) or
                          (s.startswith('[E0330 OBJ]') and ' index=12 ' not in s) for s in span),'orphan snapshot')
            actions=[s for s in span if s.startswith(('[E0330 ROUTE]','[E0334 STANCE] request'))]
            need=prev['q']+1
            for s in actions:
                check(int(key(s,'seq'))==need,'request numbering')
                if s.startswith('[E0334 STANCE] request'):
                    check(key(s,'button') in ('C','N','T','W','Y','H'),'unknown request')
                    requests[need]=key(s,'button')
                    need+=1
                else:
                    check(s.startswith('[E0330 ROUTE] press ') and not button and need==seq,'unpaired input')
                    button=key(s,'button')
            check(need==seq and bool(button)==(event=='release'),'missing request or release')
            if button:
                span=span[span.index(actions[-1])+1:] if button=='V' else span
        else:
            check(k==4,'M1 predecessor')
            span=[]
        weapon,state,clip,hint,value=[int(key(player,n)) for n in ('weapon','state','clip','hint','value')]
        slots=key(inventory,'slots')
        selected,predicted,command=[int(key(inventory,n)) for n in ('selected','predicted','command')]
        xyz=tuple(map(float,route.split(' xyz=')[1].split(' eye=')[0].split()))
        check(len(xyz)==3 and all(math.isfinite(v) for v in xyz),'invalid position')
        frame=dict(q=seq,t=snap,line=i,w=weapon,state=state,clip=clip,hint=(hint,value),slots=slots,
                   select=selected,predict=predicted,cmd=command,xyz=xyz,button=button,span=span,org=origin)
        if not frames or weapon!=prev['w']:
            changes.append([seq,weapon,state])
        if k>stage:
            done[k]=len(frames)
            stage=k
        frames.append(frame)
    check(stage==11,'incomplete')
    check(frames[done[10]]['line']<fade<victory<queued<end and frames[-1]['line']+14<victory,'terminal order')
    check(not any(s.startswith(('[E0330 ROUTE]','[E0334 STANCE] request')) for s in lines[frames[-1]['line']+15:end]),'trailing input')

    def at(k):
        return frames[done[k]]
    def window(k):
        return range(done[k-1]+1,done[k]+1)
    def single(indices,label):
        check(len(indices)==1,label)
        return indices[0]
    items=[]
    for k,target,slots,prompt in [(6,42,'36,42',79),(7,12,'12,42',19)]:
        j=single([j for j in window(k) if frames[j]['button']=='V' and frames[j]['slots']==slots
                  and frames[j-1]['slots']!=slots],'slot change')
        a,b=frames[j-1:j+1]
        check(a['hint'] in [(26,prompt),(27,prompt)] and b['select']==b['cmd']==target,'pickup hint or selection')
        s=single([s for s in b['span'] if s.startswith('[CoD1 R90 USE] selected: native pickup ')],'native pickup')
        slot=int(key(s,'selected'))
        check(0<slot<1022,'pickup slot')
        items.append([b['q'],slot,b['w'],b['predict'],b['cmd']])
    check(items[0][0]<items[1][0] and items[0][1]!=items[1][1],'pickup order')
    shots={}
    for k,w in [(6,42),(7,12),(8,42),(9,14)]:
        shots[k]=[]
        for j in window(k):
            a,b=frames[j-1:j+1]
            if b['button']!='X':
                continue
            check(b['q']==a['q']+1 and a['w']==a['cmd']==a['select']==b['w']==b['cmd']==w and a['state']==0 and a['clip']>0,'attack weapon')
            after=j
            while after<done[k] and frames[after]['clip']==a['clip']:
                after+=1
                check(not frames[after]['button'] and frames[after]['q']==frames[after-1]['q']+1,'unresolved attack')
            c=frames[after]
            check(c['w']==w and c['clip']<a['clip'] and c['t']>a['t'],'no observed ammunition change')
            shots[k].append([b['q'],c['q']])
        check(shots[k] and (k==9 or at(k)['w']==w),'shooting stage')
        if k in (6,7):
            check(items[k-6][0]<shots[k][0][0],'attack before pickup')
    check(at(5)['w']==36 and at(5)['button']=='X' and at(5)['slots']=='36,0','M1')
    for k,button,w in [(7,'Y',36),(8,'H',42)]:
        check(any(at(k-1)['q']<q<shots[k][0][0] and b==button and
                  any(q<frames[j]['q']<shots[k][0][0] and frames[j]['w']==w and frames[j]['state']==0 for j in window(k))
                  for q,b in requests.items()),'primary switch')
    pickups=[]
    for j in window(9):
        b=frames[j]
        for s in b['span']:
            if s.startswith('[R216] GRENADE_PICKUP '):
                item,gen,player=[int(key(s,n)) for n in ('item','generation','player')]
                check(b['button']=='V' and gen>0 and player==0 and
                      any(t.startswith('[CoD1 R90 USE] selected: native pickup ') and int(key(t,'selected'))==item for t in b['span']),'grenade item')
                pickups.append([b['q'],item,gen])
    check(len(pickups)>=3 and pickups[2][0]<shots[9][0][0],'grenade supply')
    hits=[]
    for j in window(9):
        for s in frames[j]['span']:
            if s.startswith('[R226] GRENADE_TARGET '):
                ent,gen,damage,wake=[int(key(s,n)) for n in ('entity','generation','damage','awakened')]
                check(key(s,'source')=='blast' and gen>0 and damage>0 and wake in (0,1),'blast')
                hits.append([frames[j]['q'],ent,gen,wake])
    check(sorted(h[1] for h in hits)==[184,185,186] and hits[0][0]>shots[9][0][0],'target coverage')
    check(len(set((a,b) for _,a,b in pickups))==len(pickups),'duplicate item')
    check(all(sum(q<h[0] for _,q in shots[9])>=i+1 for i,h in enumerate(hits)),'blast timing')
    table,wall='4762 -6936 -90','4190 -6943 -96'
    uses=[]
    for value,slot in ((2,147),(3,191)):
        j=single([j for j in window(10) if frames[j-1]['hint']==(3,value) and frames[j]['button']=='V'
                  and any('class=trigger_use ' in s and s.endswith(' selected='+str(slot)) for s in frames[j]['span'])],'charge use')
        uses.append(j)
    take,plant=uses
    check(take<plant and frames[take-1]['org']==table and all(f['org']==wall for f in frames[take:]),'charge marker')
    p=frames[plant]
    def distance(b):
        return math.hypot(b['xyz'][0]-4190,b['xyz'][1]+6943)
    check(distance(p)<450,'wall radius')
    previous,final_before,final=frames[plant-1],frames[done[10]-1],at(10)
    check([(f['q'],f['t']) for f in (previous,p,final_before,final)]==
          [(1190,518350),(1191,518850),(1214,528550),(1215,528800)],'sample bounds')
    check(final['t']-p['t']==9950 and p['button']=='V','release interval')
    check(all(f['w']==14 and f['clip']==1 and f['button']!='X'
              for f in frames[done[9]:]),'last grenade')
    lo=previous['line']+15
    hi=p['line']
    press=one(r'\[E0330 ROUTE\] press seq=1191 time=518569 button=V duration=160',lo,hi)
    chosen=one(r'\[CoD1 R90 USE\] selected first=191 class=trigger_use .* candidates=1 selected=191',lo,hi)
    voice=one(r'\[voice start\] owner=174 tick=518650 seq=635 alias=training_moody_explosives05',lo,hi)
    markers=[]
    for i in range(lo,final['line']):
        m=re.match(r'^\[378 source pose\] tick=(\d+) owner=174 ',lines[i])
        if m and int(m[1])>=518600:
            markers.append((i,int(m[1])))
    check([t for i,t in markers]==list(range(518600,528851,50)),'continuous server clock')
    check(markers[0][0]<press<chosen<voice<markers[1][0]<hi and press+1==chosen,'selection order')
    check(markers[-6][0]<final_before['line']<markers[-5][0]<markers[-1][0]<final['line'],'observations')
    low,upper=markers[0][1],markers[1][1]
    check(final_before['t']<upper+10000<=final['t'] and final['t']-upper==10150,'selection witness')
    bounds=dict(m83_passed=False,reported_failure='charge interval',
        press_line=press+1,selection_line=chosen+1,voice_line=voice+1,
        server_bounds_ms=[low,upper],release_ms=p['t'],last_active_ms=final_before['t'],
        first_done_ms=final['t'],release_to_first_done_ms=final['t']-p['t'],
        selection_to_first_done_ms=[final['t']-upper,final['t']-low],
        observed_frame_markers=len(markers),timer_entry_observed=False,
        transition_tick_observed=False,exact_delay_proved=False)
    check(p['t']-frames[plant-1]['t']<10000 and at(10)['t']>frames[done[10]-1]['t'],'charge samples')
    exit_at=next((j for j in range(plant+1,done[10]) if distance(frames[j])>450.01),None)
    check(exit_at and p['t']<frames[exit_at]['t']<frames[plant-1]['t']+10000 and
          any(b['button']=='B' for b in frames[plant+1:exit_at+1]) and
          all(distance(b)>450.01 for b in frames[exit_at:done[10]+1]),'retreat')
    out=frames[exit_at]
    return dict(selection_bounds=bounds,done={k:[at(k)['q'],at(k)['t'],at(k)['w']] for k in done},
                changes=changes,requests=requests,items=items,attack_to_drop=shots,pickups=pickups,
                blast_until=hits,charge=[frames[take]['q'],p['q'],out['q'],round(distance(out),2),
                out['t']-p['t'],at(10)['t']-p['t']],terminal_lines=[n+1 for n in [fade,victory,queued,end]])
