"""Count original GAME and CGAME clock observations. Distinct render times are not display presents."""
from collections import Counter, defaultdict
from hashlib import sha256
import argparse
import gzip
import json
from pathlib import Path
from stock_profiler import survey,verify_image


ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT.parents[1]/'stage-1'


def histogram(values):
    return {str(k):n for k,n in sorted(Counter(values).items())}


def measure(label,receipt):
    raw=gzip.decompress((ARCHIVE/f'stock-{label}-pose.jsonl.gz').read_bytes())
    course_raw=gzip.decompress((ARCHIVE/f'stock-{label}-course.json.gz').read_bytes())
    assert sha256(raw).hexdigest()==receipt['raw_jsonl_sha256']
    assert sha256(course_raw).hexdigest()==receipt['course_json_sha256']
    course=json.loads(course_raw)
    assert course['exit']==0 and len(course['seen'])==7
    it=iter(map(json.loads,raw.splitlines()))
    header=next(it)
    assert header['binaries_sha256']==receipt['binaries_sha256']
    by_tick=defaultdict(set)
    interior=defaultdict(dict)
    snap_widths=Counter()
    footer=None
    rows=0
    for rec in it:
        if 'frames' in rec:
            assert footer is None
            footer=rec
            continue
        assert footer is None
        game=rec['game_ms'];render=rec['render_ms'];a,b=rec['snap_ms'];alpha=rec['alpha']
        assert game%50==a%50==b%50==0
        by_tick[game].add(render)
        snap_widths[b-a]+=1
        if b-a==50 and a<render<b and abs(alpha-(render-a)/50)<1e-5:
            interior[game,a,b][render]=alpha
        rows+=1
    ticks=sorted(by_tick)
    assert footer and rows==footer['frames']==receipt['observer']['frames']
    assert min(y-x for x,y in zip(ticks,ticks[1:]))==50
    groups=histogram(len(v) for v in by_tick.values())
    best=max(interior,key=lambda k:len(interior[k]))
    witness={'game':best[0],'snapshot_ms':list(best[1:]),
             'render_ms_and_alpha':sorted([k,v] for k,v in interior[best].items())}
    return {'pose_log_sha256':sha256(raw).hexdigest(),'course_sha256':sha256(course_raw).hexdigest(),
            'sample_target_hz':header['target_hz'],'records':rows,'observed_game_times':len(ticks),
            'first_last_game_ms':[ticks[0],ticks[-1]],'adjacent_observed_game_delta_ms':histogram(y-x for x,y in zip(ticks,ticks[1:])),
            'distinct_render_ms_per_observed_game_time':groups,
            'snapshot_width_ms_per_record':{str(k):v for k,v in sorted(snap_widths.items())},
            'same_game_and_snapshot_pair_strict_interior_render_ms_histogram':histogram(len(v) for v in interior.values()),
            'same_game_and_snapshot_pair_example':witness}


def results():
    receipts=json.loads((ARCHIVE/'retail-pose-samples.json').read_bytes())
    return {label:measure(label,rec) for label,rec in zip(('pipe','wire','foley'),receipts,strict=True)}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--local-receipts',type=Path,help='Optionally check original external timing receipts in the local outputs directory')
    ap.add_argument('--engine',type=Path,help='Optionally check the stock profiler in the hashed retail memory image')
    ap.add_argument('--local-logs',type=Path,help='Optionally check the original archive of original-/retail- run directories')
    args=ap.parse_args()
    if args.engine:
        print(verify_image(args.engine))
    if args.local_logs:
        manifest=survey(args.local_logs)
        assert manifest==json.loads((ROOT/'console-survey.json').read_bytes())
        print(manifest['main_console_logs'],'archived logs;',sum(manifest['frame_profile_records_by_log'].values()),'stock per-frame profile records')
    data=results()
    assert data==json.loads((ROOT/'observations.json').read_bytes())
    wall=json.loads((ROOT/'external-times.json').read_bytes())
    for label,rec in wall['whole_observed_run'].items():
        assert rec['course_sha256']==data[label]['course_sha256']
        assert rec['complete'] and rec['elapsed_s']>0
    if args.local_receipts:
        for rec in [*wall['whole_observed_run'].values(),*wall['map_to_diary'].values()]:
            original=(args.local_receipts/rec['source']).read_bytes()
            assert sha256(original).hexdigest()==rec['source_sha256']
            raw=json.loads(original)
            assert raw.get('source',raw.get('program'))['CoDSP.exe']['sha256']==wall['codsp_sha256']
            if 'elapsed_s' in rec:
                assert raw['record']['sha256']==rec['course_sha256']
                assert raw['elapsed_s']==rec['elapsed_s'] and raw['complete']==rec['complete']
            else:
                times=raw['events']
                assert times['post_cgame_pause']-times['map_submit']==rec['first_paused_observation_s']
                assert raw['last_poll_without_diary_s']-times['map_submit']==rec['last_unpaused_observation_s']
    for key,row in data.items():
        print(key,row['observed_game_times'],row['distinct_render_ms_per_observed_game_time'],
              row['same_game_and_snapshot_pair_example'])


if __name__=='__main__':
    main()
