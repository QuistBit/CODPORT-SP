from pathlib import Path
import sys,collections,hashlib,re,json
base=Path('build/native-campaign-runtime')
src=Path('build/native-game-runtime')
current=[src/'iteration-0596/private-test/console.log']+[base/d/'profile/main/console.log'for d in ('e0598-natural-pcm','e0597-natural-course','e0330-e0422-wire','e0330-full-continuous')]
def framein(f):
 raw=f.read_bytes()
 lines=raw.decode('cp1252','replace').splitlines()
 stop=next((ix for ix,l in enumerate(lines)if l.startswith('Server: ') and not l.startswith('Server: training')),len(lines))
 training=lines[:stop]
 frames=collections.defaultdict(list)
 route=collections.defaultdict(list)
 for nr,row in enumerate(training,1):
    if row.startswith('[OPT_FRAME] '):
        parts=dict(k.split('=')for k in row.split()[1:])
        k=parts.pop('stage')
        frames[k].append(dict(line=nr,**{a:int(b)for a,b in parts.items()}))
    m=re.match(r'^\[[A-Za-z]+ route\] owner=(\d+)/(\d+) tick=(\d+).* arrived=1 notified=(\d+) ',row)
    if m:
        slot,gen,tick,n=map(int,m.groups())
        route[(slot,gen)].append((n,tick,nr))
 return hashlib.sha256(raw).hexdigest(),frames,route,training

stamp,frames,route,training=framein(current[0])
def times(route):
 return {a:{i:t for i,t,_ in v}for a,v in route.items()}
rates=times(route)
def section(start,end):
 lo=max(v[start]for v in rates.values())
 hi=min(v[end]for v in rates.values())
 assert lo<hi
 return lo,hi
def cols(lo,hi):
 take={k:{r['first']:r for r in v if lo<=r['first'] and r['last']<hi}for k,v in frames.items()}
 return take

pairs=[(3,15),(15,16),(16,17),(17,21),(21,24),(3,24)]
def summarize(lo,hi):
 take=cols(lo,hi)
 expected={'game','gsc','entities','ai','game_post','native','course','vm_current','vm_exclusive','native_other','actors','bucket_admit','bucket_vm','bucket_post'}
 assert set(take)==expected
 tick=take['game']
 begin,end=min(tick),max(tick)+200
 assert 0<=begin-lo<250 and 0<hi-end<=250 and sorted(tick)==list(range(begin,end,250))
 nested={'bucket_admit','bucket_vm','bucket_post'}
 for key,v in take.items():
    assert set(v)==(set(take['bucket_vm']) if key in nested else set(tick))
    for j,r in v.items():
        assert r['epoch']==1 and r['hz']==10000000 and r['ticks']==5 and r['first']==j and r['last']==j+200
        assert r['paused']==r['failed']==0
        assert r['calls']==(take['bucket_vm'][j]['calls']if key in nested else 35 if key=='native_other'else 5)
        assert r['sum_ticks']>=r['max_tick_ticks']>=r['max_call_ticks']>=0
 def q(key,j):return take[key].get(j,{}).get('sum_ticks',0)
 exceed=excess=0
 for j in tick:
    assert q('game',j)>=sum(q(k,j)for k in ('gsc','entities','ai','game_post'))
    assert q('gsc',j)>=q('actors',j)+q('native',j)
    assert q('native',j)>=sum(q(k,j)for k in ('course','vm_current','vm_exclusive','native_other'))
    assert q('course',j)+q('native_other',j)>=sum(q(k,j)for k in nested)
    if q('bucket_vm',j)>q('course',j):
        exceed+=1
        excess+=q('bucket_vm',j)-q('course',j)
 def totals(key):
    rows=list(take[key].values())
    total=sum(x['sum_ticks']for x in rows)
    return dict(calls=sum(x['calls']for x in rows),windows=len(rows),sum_ticks=total,
                largest_call_ticks=max((x['max_call_ticks']for x in rows),default=0),
                largest_tick_ticks=max((x['max_tick_ticks']for x in rows),default=0),
                max_calls_in_window=max((x['calls']for x in rows),default=0),
                qpc_ms_per_game_tick=round(total/10000/len(tick)/5,5))
 return dict(first=begin,last=end,ticks=5*len(tick),windows=len(tick),stats={k:totals(k)for k in sorted(expected)},
    bucket_exceeds_course_windows=exceed,excess_qpc_ticks=excess)
summary={str(a)+'-'+str(b):summarize(*section(a,b))for a,b in pairs}

w=src/'iteration-0602'
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def old(n,f):
 p=e/f'iteration-{n:04d}'
 b=(p/f).read_bytes().replace(b'\r\n',b'\n')
 m=read(p/'MANIFEST.json')
 assert pin(b)==m.get('files',m)[f]
 return json.loads(b)
def verify(n):
 p=src/f'iteration-{n:04d}'
 saved=(old(n,'BUILD_INPUTS.json')if n<602 else read(p/'BUILD_INPUTS.json'))
 checks=read(p/'game-inputs.json')
 assert pin(json.dumps(checks,sort_keys=True,separators=(',',':')).encode())==saved['targets']['game']['revision_aware_inputs']
 assert pin((p/'game-fields/bin/qagamex86.dll').read_bytes())==saved['artifacts']['qagamex86.dll']
 controls={}
 scope={}
 for name in ('g_main.c','gsc_host/g_cod1_gsc_test.c','gsc_host/g_cod1_course_profile46.h','gsc_host/g_cod1_entity_links.inc','gsc_host/g_cod1_frame_profile35.h','gsc_host/g_cod1_native_thread_frame.inc','gsc_host/g_cod1_training_turret_host.inc','gsc_host/g_cod1_turret_host.inc'):
    k='src/game/'+name
    data=(p/'candidate-src'/k).read_bytes()
    assert pin(data)==checks[k]
    controls[k]=pin(data)
    scope[name.split('/')[-1]]=data.decode('utf-8-sig')
 def sequence(file,*parts):
    k=0
    for part in parts:k=scope[file].index(part,k)+len(part)
 sequence('g_main.c','G_Cod1EntityFrameSlot(i,G_RunFrameOwner)','C1FP35_End(C1FP35_ENTITIES','AICast_Active()','C1FP35_End(C1FP35_AI')
 sequence('g_cod1_gsc_test.c','C1FP35_End(C1FP35_NATIVE','GscTestTurretFrame(levelTime,&gscFrameCursor.nextRunner','C1FP35_End(C1FP35_ACTORS')
 sequence('g_cod1_frame_profile35.h','if(c1fp35.stage[i].calls)','now-c1fp35.first>=250','s->calls++;if(status==2)s->paused++')
 sequence('g_cod1_native_thread_frame.inc','const int stageAtStart','case NATIVE_COURSE:', 'case NATIVE_MOODY_END:', 'case NATIVE_JUMPER_END:', 'case NATIVE_CURRENT:', 'case NATIVE_EXCLUSIVE:', 'C1FP35_COURSE','C1FP35_NATIVE_OTHER')
 sequence('g_cod1_course_profile46.h','CourseClockBucket46','FoleyRunNoteBucket')
 sequence('g_cod1_turret_host.inc','CourseClockStep46(','CourseClockDrain46(','if(resume)','CourseClockBucket46(','if(retired)return 1','ActorClockContinuationSave(')
 sequence('g_cod1_training_turret_host.inc','int FoleyRunNoteBucket(','view.frame_open','C1FP35_End(C1FP35_BUCKET_ADMIT','GscProfilePhase53(','GSC53_NOTE','C1FP35_End(C1FP35_BUCKET_VM','FoleyBucketPost53(','C1FP35_End(C1FP35_BUCKET_POST')
 return controls
m=old(596,'ENTRY.json')
prior=old(595,'ENTRY.json')
wire=old(420,'LIVE.json')
legacy=old(336,'NATURAL_CAMPAIGN.json')['e0330-full-continuous']
pins=[m['user_test']['log']['sha256'],m['private_hashes']['console.log']['sha256'],prior['private_hashes']['console.log']['sha256'],
      wire['proof']['profile/main/console.log'],legacy['logs']['console']['sha256']]
assert len(set(pins))==5 and stamp==pins[0]
assert m['runtime_inputs']['qagamex86.dll']==prior['runtime_inputs']['qagamex86.dll']==old(594,'BUILD_INPUTS.json')['artifacts']['qagamex86.dll']
proof={'E0596':verify(594),'E0604':verify(602)}
assert all(v==proof['E0604'][k] for k,v in proof['E0596'].items() if not k.endswith(('g_cod1_gsc_test.c','g_cod1_entity_links.inc')))
assert len(training)==16118
def segments(path,p):
 stamp,fr,rt,log=framein(path)
 assert stamp==p and len(rt)==7 and set(rt)==set(route) and all(g==1 for a,g in rt)
 ts=times(rt)
 for v in rt.values():
    assert [a[0]for a in v]==list(range(3,18))+list(range(21,25))
    assert all(t%50==0 for k,t,n in v)
    assert all(a[1]<b[1] for a,b in zip(v,v[1:]))
 def counts(a,b):return dict(collections.Counter(v[b]-v[a]for v in ts.values()))
 delays={str(a)+'-'+str(b):counts(a,b)for a,b in [(14,15),(15,16),(16,17),(17,21),(21,22),(22,23),(23,24)]}
 assert delays['15-16']=={10500:7} and delays['21-22']=={700:7} and delays['22-23']=={2350:7}
 assert set(delays['16-17'])<={8450,8500}
 return dict(actors=len(rt),arrival_lines_with_notified_serial=sum(map(len,rt.values())),delays_ms=delays),ts,log
compare={}
for k,path,expected in zip(('E0596-private','E0598','E0597','E0422','E0338'),current,pins):
 vals,ts,log=segments(path,expected)
 compare[k]=vals
 if k!='E0422':continue
 start=[]
 for a,r in wire['actors'].items():
    owner=(int(a),r['generation'])
    commits=[int(m[1])for l in log if (m:=re.search('POSTURE_COMMIT\\] owner='+a+'/'+str(owner[1])+r' host=(\d+)',l))]
    assert len(commits)==4 and commits[0]-r['start_vm_ms']==950
    assert [i-commits[0]for i in commits]==r['posture_offsets_ms']
    assert r['clip_offsets_ms'][:3]==[0,1450,2250]
    start.append(commits[0]-ts[owner][15])
 assert sorted(start)==[50,50,100,100,100,200,200]
 vals.update(host_minus_vm=950,first_clip_after_arrival_row_15_ms=sorted(start),second_clip_after_first_ms=1450)
total=summary['3-24']
assert total['windows']==183 and total['ticks']==915
assert total['stats']['bucket_vm']['calls']==670 and total['bucket_exceeds_course_windows']==54
report=dict(functional_inputs=proof,profiles=summary,route_checks=compare,qpc_hz=10000000,
  shared_windows_only=True,sparse_rows_zero_filled=True,excess_is_not_owner_attribution=True,
  registered_controller_calls_are_not_individual_actor_invocations=True,per_actor_equality_measured_in_later_runs=False,
  user_log_published=False,original_game_comparison=False,thread_time_or_fps=False)
entry=Path(__file__).parent/'JOINED.json'
res=json.loads(json.dumps(report))
if entry.parent.resolve()==w.resolve() and not entry.exists():entry.write_bytes((json.dumps(res,sort_keys=True,indent=2)+'\n').encode())
assert read(entry)==res
print(total['ticks'],total['stats']['bucket_vm']['calls'],total['bucket_exceeds_course_windows'],total['excess_qpc_ticks'])
