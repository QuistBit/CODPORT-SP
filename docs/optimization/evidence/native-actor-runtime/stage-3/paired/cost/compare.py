"""Recalculate Stage 3 self-time buckets and actual DObj cache operations."""
from collections import Counter,defaultdict
import gzip
import importlib.util
import json
from pathlib import Path
from extract_intervals import read_landmarks
import struct

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]/'stage-2b/paired/cost'
ORIGINAL_MEASURER=HERE.parents[2]/'stage-2/paired/cost/compare.py'
spec=importlib.util.spec_from_file_location('exclusive_actor_cost',ORIGINAL_MEASURER)
measurer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(measurer)
EVENT=struct.Struct('<ii3I128s')
PROVIDERS=['','face','face_scripted','face_source','unmounted','detached_mg','mounted_mg_generic','mounted_mg_body']


def bone_counts(path,bounds):
    lo,hi=bounds
    names=Counter();plans=Counter();builds=Counter();turns=defaultdict(Counter);summary=Counter()
    with gzip.open(path,'rb') as stream:
        data=stream.read()
    for tick,kind,units,physical,ordinal,name in EVENT.iter_unpack(data):
        if kind not in range(6):raise ValueError(f'lost or invalid event, kind={kind}, count={units}')
        if not lo<=tick<hi:continue
        if kind==0:
            assert ordinal<physical<128 and units<=physical
            plans[units]+=1;summary['planned_missing_rows']+=units
            turns[tick]['plans']+=1;turns[tick]['planned_rows']+=units
            turns[tick]['misses']+=int(units>0);summary['prepared_queries']+=1
            summary['cache_hits' if units==0 else 'cache_misses']+=1
        elif kind==1:
            assert 0<units<=physical<128 and ordinal<physical
            builds[units]+=1;summary['completed_hierarchy_builds']+=1;summary['new_model_rows']+=units
            turns[tick]['built_rows']+=units;turns[tick]['builds']+=1
        elif kind==2:
            assert units==1 and ordinal<physical<128
            summary['placed_world_matrices']+=1;summary['full_rows_if_each_were_dense']+=physical
            turns[tick]['placements']+=1
        elif kind==3:
            assert units==1 and 0<physical<128
            summary['pose_cache_resets_with_resource']+=1
        elif kind==4:
            assert units==physical and 0<physical<128
            summary['other_full_C1AD14_builds']+=1;summary['other_full_C1AD14_rows']+=units
        else:
            assert units==1 and 0<physical<len(PROVIDERS)
            tag=name.split(b'\0',1)[0].decode('ascii').lower()
            assert tag
            names[(PROVIDERS[physical],tag)]+=1;summary['delivered_actor_tag_matrices']+=1
            turns[tick]['delivered']+=1
    if not summary['placed_world_matrices']:raise ValueError('missing successful native DObj route')
    for tick, counts in turns.items():
        if not (counts['plans']==counts['placements']==counts['delivered']
                and counts['misses']==counts['builds']
                and counts['planned_rows']==counts['built_rows']):
            raise ValueError(f'incomplete DObj plan/build/place/deliver at tick {tick}: {counts}')
    for k in ('cache_hits','cache_misses','new_model_rows','other_full_C1AD14_builds','other_full_C1AD14_rows'):
        summary[k]+=0
    return dict(bounds_half_open=bounds,counts=dict(sorted(summary.items())),
                requested_missing_rows_histogram=dict(sorted(plans.items())),completed_build_rows_histogram=dict(sorted(builds.items())),
                successful_actors_by_provider_and_tag={p+'/'+t:c for (p,t),c in sorted(names.items())},
                maximum_new_model_rows_in_one_tick=max(c['built_rows'] for c in turns.values()),
                logical_ticks_with_tag_activity=len(turns))


def report():
    before=measurer.measured(BASE/'candidate-cost.log.gz')
    after=measurer.measured(HERE/'candidate-cost.log.gz')
    # In the final short one trainee has no recorded assignment. Retain the
    # unmatched identities and use only the common set to bound this subinterval.
    owners = read_landmarks(HERE/'ladder-events.txt')
    after['owners'] = owners
    common = sorted(n for n in owners if n in before.get('owners',{}) and
                    all(k in r for r in (owners[n], before['owners'][n]) for k in ('21','23')))
    out={'b03a':before,'stage3':after,
         'common_ladder_owners':common,
         'baseline_owners_missing_candidate_markers':sorted(set(before['owners'])-set(owners))}
    if common:
        for dataset, path in ((before,BASE/'candidate-cost.log.gz'),(after,HERE/'candidate-cost.log.gz')):
            _,_,windows,samples,_ = measurer.read_log(path)
            start=min(dataset['owners'][owner]['21'] for owner in common)
            end=max(dataset['owners'][owner]['23'] for owner in common)
            dataset['common_course_21_to_23']=measurer.summarize(windows,samples,start,end+1,True)
    for name in ('route','common_course_21_to_23'):
        if name not in before or name not in after:continue
        a,b=before[name]['mean_self_ms'],after[name]['mean_self_ms']
        out[name+'_difference_ms']={k:b[k]-a[k] for k in a}
        out[name+'_bone_counts']=bone_counts(HERE/'cache-events.bin.gz',after[name]['bounds_half_open'])
    return out


if __name__=='__main__':
    print(json.dumps(report(),indent=2))
