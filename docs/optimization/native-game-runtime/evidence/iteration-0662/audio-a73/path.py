"""A23 / A10 Pathfinder audio transport. Supplement to M81 and pair admission."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import runpy

if not __debug__:
    raise RuntimeError('Assertions required')
PIN=json.loads(Path(__file__).with_name('pins.json').read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()


def fields(s):
    pairs=[p.split('=',1) for p in s.split() if '=' in p]
    assert len(pairs)==len(dict(pairs))
    return dict(pairs)


def audit(raw,sound,historical):
    lines=raw.decode('latin1').splitlines()
    def indices(prefix):
        return [i for i,s in enumerate(lines) if s.startswith(prefix)]
    def one(prefix):
        loc=indices(prefix)
        assert len(loc)==1, prefix
        return loc[0]
    start=one('[X42] start ')
    finish=one('[X42] finish ')
    gate=one('[E0659] held ')
    button=one('[E0337 UI] stock pregame click ')
    assert one('[GSC R77] started at game time 1150ms')<start<gate<finish<button
    for i in [start,finish]:
        row=fields(lines[i])
        assert [row[k] for k in ('slot','p','h','f','grant')]==['178','1100','1150','19','0']
    refuse=one('[E0659 refused] ')
    err=one('ERROR: ')
    assert refuse<one('[Campaign] map Actor controller refused:')<err<one('----- Server Shutdown -----')
    assert lines[err].strip()=='ERROR: CoD script record lost its current owner'
    fail=fields(lines[refuse])
    assert [fail[k] for k in ('slot','serial','state','due','ready')]==['178','1','4','1150','-1']
    assert int(fail['game'])==19+int(fail['frame']) and int(fail['t'])>1200
    assert not any(s.startswith(('[GSC R77] frame failed:','[GSC R77] start failed:',
        '[M07 LIMIT]','[E0649 LIMIT]')) for s in lines)
    cuts=indices('[M67] end=')
    if historical:
        assert not indices('[M67]')
    else:
        assert len(cuts)==2 and start<cuts[0]<gate<finish<cuts[1]<refuse
        rows=[fields(lines[i]) for i in cuts]
        for j,r in enumerate(rows):
            assert [int(r[k]) for k in ('end','f','h','issue','grant')]==[j,19+j,1150+50*j,0,0]
            assert int(r['rows'])==sum(i<cuts[j] for i in indices('[M67] i='))<=128
            assert all(int(r[k])>0 and r[k]==rows[0][k] for k in ('player','epoch'))
        assert all(i<=cuts[-1] and len(lines[i])<512 for i in indices('[M67]'))
    mix=sound(raw,sha(raw))
    log=indices('[A06 CG]')
    assert sum('[A06 CG]' in s for s in lines)==len(log)
    assert button<one('[E0607 AMBIENT]')<log[0] and log[-1]+1==mix['ack']['line']<=refuse
    if cuts:
        assert cuts[-1]<log[0]
    starts=indices('[E0606 SAMPLE]')
    assert len(starts)==3
    receipts=[]
    active=None
    for i in log:
        event=lines[i].split()[2]
        row={k:int(x) for k,x in fields(lines[i]).items()}
        assert len(lines[i])<1024 and 0<row['j']<=row['total']<=128
        if row['j']>1:
            assert lines[i-1].startswith('[A06 CG]')
        if event=='QUEUE':
            assert active is None and row['j']==1
            active=row
        elif event in ('UPDATE','STOP'):
            assert active and row['f']==active['f']+1 and row['x']==active['s']
            mutation=row
        elif event=='ACK':
            assert active and row['j']==row['total']
            assert row['s']==active['s'] and row['live']==active['live']
            assert row['x']==active['y']+1 and row['f']==mutation['f']
            assert row['t']==mutation['t']==active['t']
            witness=starts[len(receipts)] if row['live'] else mix['retirement']['line']-1
            got=fields(lines[witness])
            assert int(got['time'])==row['t'] and got['owner']=='178' and got['gen']=='1'
            assert got['state']=='1' and got['active']==got['audible']==str(row['live'])
            assert witness<i and (not receipts or receipts[-1]['line']<=witness)
            receipts.append(dict(sequence=row['s'],cg=row['t'],frame=row['f'],line=i+1))
            active=None
    assert active is None and len(receipts)==4
    return dict(acks=receipts,cuts=[i+1 for i in cuts],refusal=fail,frames=mix['frames'],
                refresh=mix['counts']['A06 CG']['REFRESH'],game_delivery_observed=False)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('iteration',type=Path)
    p.add_argument('campaign',type=Path)
    p.add_argument('--new-sha',help='new completed M67 console SHA, same audio path')
    args=p.parse_args()
    w=args.iteration
    r=args.campaign
    log=r/'profile/main/console.log'
    raw=log.read_bytes()
    if not args.new_sha:
        for path in [log,r/'report.json',w/'PAIR.json',w/'owner-results.json',w/'startup.jsonl']:
            assert sha(path.read_bytes())==PIN['files'][path.name]
    else:
        assert sha(raw)==args.new_sha.lower()
    assert sha((w/'sound.py').read_bytes())==PIN['files']['sound.py']
    pair=json.loads((w/'PAIR.json').read_bytes())
    report=json.loads((r/'report.json').read_bytes())
    assert pair['trial']==r.name and report['settings']['logfile']=='2'
    assert report['settings']['sv_fps']=='20' and report['settings']['s_e0331Pcm']=='1'
    assert pair['artifacts']['WolfSP.exe']==PIN['host'] and pair['artifacts']['cgamex86.dll']==PIN['client']
    watch=[json.loads(s) for s in (w/'startup.jsonl').read_bytes().splitlines()]
    assert watch[0]==dict(pid=report['owner']['pid'],creation=report['owner']['creation_filetime'],trial=r.name)
    for rec in watch[1:-1]:
        assert 0<=rec['offset']<rec['length']<=len(raw)
        assert sha(raw[:rec['length']])==rec['sha256']
    sound=runpy.run_path(str(w/'sound.py'))['verify']
    result=audit(raw,sound,not args.new_sha)
    if not args.new_sha:
        for old,new in [(b's=8 live=0 inc=3 f=275 x=10',b's=8 live=0 inc=3 f=275 x=9'),
                        (b'ACK n=3 j=3 total=3 lost=0 t=8194',b'ACK n=3 j=3 total=3 lost=0 t=8195'),
                        (b'[E0606 SAMPLE] time=8194',b'[E0606 SAMPLE] time=1150'),
                        (b'[A06 CG] REFRESH n=4 ',b'[omitted] '),
                        (b'due=1150',b'due=24800'),
                        (b'[E0659 refused]',b'[omitted]')]:
            assert old in raw
            try:
                audit(raw.replace(old,new),sound,True)
            except AssertionError:
                continue
            raise RuntimeError(old)
        result['negative']=6
    print(json.dumps(result))


if __name__=='__main__':
    main()
