"""Record the two strict audio failures unchanged. Validate gameplay and the four observable stages separately."""
import hashlib
import re
def dialogue(voice,strict,all_rows,train,brief,land,control,path,reference):
    sha=lambda b:hashlib.sha256(b).hexdigest()
    a74=voice['a74']
    S,W,R,E,D,F=a74['G']
    one=a74['one']
    offset=next(i for i,s in enumerate(train)if s.startswith('Server: '))
    train=train[offset:]
    stages=(S,R,E,D,F,W)
    old=reference.read_bytes()
    new=path.read_bytes()
    for tag in (E,D):
        assert tag.encode()in old and tag.encode()not in new
    assert b'E0331 PCM' in new
    assert control['artifacts']['console.log']==dict(bytes=len(control_raw:=control_console(reference).read_bytes()),sha256=sha(control_raw))
    earlier=control_raw.decode('cp1252','replace').splitlines()
    assert a74['check'](earlier,True)['briefing']==20
    assert strict['analyze'](earlier,True)==control['guard']
    n=next(i for i,v in enumerate(earlier) if v.startswith('Server: us_intro'))
    m=next(i for i,v in enumerate(earlier) if v.startswith('Server: pathfinder'))
    prev=a74['rows'](earlier[n:m])
    def rejection(call,check):
        try: call()
        except AssertionError as exc:
            last=exc.__traceback__
            while last.tb_next:last=last.tb_next
            import linecache
            line=linecache.getline(last.tb_frame.f_code.co_filename,last.tb_lineno).strip()
            assert line==check,(line,check)
            return dict(passed=False,line=last.tb_lineno,condition=line)
        raise AssertionError('Expected rejection on missing engine telemetry')
    a74_result=rejection(lambda:a74['check'](all_rows,True),'assert tr[E].keys()==tr[R].keys()')
    a86_result=rejection(lambda:strict['analyze'](all_rows,True),'assert len(g[S])==20 and all(list(v)==list(g[S]) for v in g.values())')
    late=voice['analyze'](all_rows)
    one(all_rows,'[E0331 PCM] software output active ')
    one(train,'[Campaign R47E] native map profile=training epoch=1')
    tr=a74['rows'](train)
    assert not tr[E] and not tr[D] and len(tr[R])==46 and len(tr[F])==43
    assert tr[S].keys()<=tr[W].keys() and tr[F].keys()<=tr[R].keys()
    assert sorted(tr[R].keys()-tr[F].keys())==[(199,61),(199,70),(199,80)]
    assert all(tr[R][k][0]<tr[F][k][0] and tr[R][k][1][1]==tr[F][k][1][1] for k in tr[F])
    fade=one(train,'[R229] ORIGINAL_MISSION_FADE_STARTED')
    victory=one(train,'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED')
    queued=one(train,'[R229] ORIGINAL_NEXT_MAP_QUEUED us_intro')
    assert fade<victory<queued
    k=next(reversed(tr[S]))
    assert tr[S][k][1][3]=='training_moody_explosives07'
    assert tr[S][k][0]<tr[R][k][0]<tr[F][k][0]<tr[W][k][0]<fade
    assert not any(tag in s for s in train[victory-1:]+land for tag in strict['TAGS'])
    assert not any('Three keys down for a button!' in s for s in all_rows)
    actions,training=strict['controls'](train)
    later,replay=strict['controls'](brief)
    assert not later and training['paired'] and training['samples']
    assert not any(s.startswith(('ERROR:', '[GSC R77] frame failed:', '[GSC R77] start failed:',
                                     '[R227] sound completion failed:')) for s in all_rows)
    assert one(land,'[E0337 UI] stock pregame click start=1 pause=0 catcher=0')<one(land,'----- Server Shutdown -----')
    init=one(brief,'[Campaign R47E] native map profile=us_intro epoch=1')
    start=one(brief,'[GSC R77] started at game time ')
    last=one(brief,'[E0337 UI] stock pregame click start=1 pause=0 catcher=0')
    assert init<one(brief,'[GSC R77] prepared maps/us_intro.gsc')<start<last
    initial=int(re.fullmatch(r'\[GSC R77\] started at game time (\d+)ms',brief[start-1])[1])
    g=a74['rows'](brief)
    observed=(S,R,F,W)
    keys=list(g[S])
    assert len(keys)==20 and all(list(g[t])==keys==list(prev[t])for t in observed)
    assert not g[E] and not g[D]
    assert sum(any('['+t+']'in v for t in stages) for v in brief)==80
    records=[]
    wake=initial+500
    for alias,k in zip([*range(1,8),*range(10,23)],keys,strict=True):
        assert k[0]==0 and (not records or k[1]>records[-1]['seq'])
        s,r,f,end=[g[t][k][0] for t in observed]
        assert last<s<r<f<end
        assert all(g[t][k][1][1]=='1' for t in (R,F))
        assert g[S][k][1][3]==prev[S][k][1][3]==f'us_introbrief_foley{alias}'
        assert g[W][k][1][3:]==('sounddone','1')
        tick=int(g[S][k][1][1])
        assert tick==wake+500
        wake=int(g[W][k][1][1])
        ms=int(g[F][k][1][4])
        assert ms>0 and ms==int(prev[F][k][1][4])
        assert int(g[F][k][1][3])>=int(g[R][k][1][3]) and wake-tick>=ms
        records.append(dict(seq=k[1],alias=alias,tick=tick,wake=wake,duration=ms,lines=[s,r,f,end]))
        last=end
    fade=one(brief,'[Campaign] CHANGELEVEL_FADE ')
    queued=one(brief,'[Campaign] CHANGELEVEL_QUEUED ')
    assert last<fade<queued
    a,b=map(int,re.fullmatch(r'\[Campaign\] CHANGELEVEL_FADE target=pathfinder tick=(\d+) deadline=(\d+)',brief[fade-1]).groups())
    c=int(re.fullmatch(r'\[Campaign\] CHANGELEVEL_QUEUED target=pathfinder tick=(\d+)',brief[queued-1])[1])
    assert a==wake+500 and b==a+1000 and c>b
    pcm=[tuple(map(int,m.groups()))for s in brief if(m:=re.match(r'^\[E0331 PCM\] played=(\d+) committed=(\d+) nonzero=(\d+) ',s))]
    assert len(pcm)>1 and all(v[0]>u[0] and v[2]>=u[2] for u,v in zip(pcm,pcm[1:]))
    assert pcm[-1][2]>pcm[0][2]
    missing=sorted(tr[R].keys()-tr[F].keys())
    profile=dict(training_counts={tag:len(tr[tag]) for tag in stages},missing_game=sorted(tr[S].keys()-tr[W].keys()),
        missing_cg_finish=missing,missing_engine_telemetry=[E,D],briefing=len(records),completion_before_finish=0,
        pcm_aggregate=dict(samples=len(pcm),first=pcm[0],last=pcm[-1]),records=records,scope='GAME and CGAME only. No per-voice mixer or acoustic equivalence',
        six_stage_delivery_accepted=False,A74=a74_result,A86=a86_result)
    binding=dict(training=training,intro=replay,matched_prefix=len(later),last_control_line=None,
        completions=len(records),after_last_marker=len(records),times=dict(last_wake=wake,fade=a,deadline=b,queue=c),
        pf_script_start=sum(s.startswith('[GSC R77] started at game time ') for s in land),
        pf_script_failure=sum(s.startswith('[GSC R77] frame failed:') for s in land))
    return profile,binding,late
def control_console(reference):
    return reference.parents[4]/'native-campaign-runtime/e0669-clear/profile/main/console.log'
