"""Verify exclusive QPC partitions and count independent actor matrix requests."""
from collections import Counter
import gzip
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[2] / 'stage-2/paired/cost'
spec = importlib.util.spec_from_file_location('stage2_cost', OLD / 'compare.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)

NAMES = ['face_entry','face_only','face_scripted','face_source','unmounted',
         'detached_mg','mounted_mg_generic','mounted_mg_body','topology_bone_lookup']
EVENT = struct.Struct('<Q2I8i128s')


def tags(path, bounds):
    by_tag = {}
    owners = Counter()
    tick_counts = Counter()
    counts = Counter()
    examples = {}
    entries = Counter()
    data = gzip.decompress(path.read_bytes())
    assert len(data) % EVENT.size == 0
    for epoch,slot,generation,tick,kind,phase,bone,prior,same_tick,model,world,name in EVENT.iter_unpack(data):
        assert kind in range(len(NAMES)), 'lost tag records or invalid channel'
        if not bounds[0] <= tick < bounds[1]:
            continue
        name = name.split(b'\0',1)[0].decode('ascii').lower()
        assert name and epoch and generation and phase in (0,1)
        if not phase:
            entries[NAMES[kind]] += 1
            continue
        assert bone >= 0 and kind in range(1,8) and world <= model <= prior and same_tick <= prior
        group = by_tag.setdefault(NAMES[kind]+'/'+name,Counter())
        fields = dict(completed=1,same_owner_as_previous=prior,same_tick=same_tick,
                      identical_model_pose=model,identical_world_pose=world,
                      same_tick_identical_model_pose=same_tick*model,same_tick_identical_world_pose=same_tick*world)
        group.update(fields);counts.update(fields)
        owners[(epoch,slot,generation)] += 1
        tick_counts[tick] += 1
        examples.setdefault((kind,name),dict(tick=tick,slot=slot,generation=generation,bone=bone))
    assert sum(entries[n] for n in ('face_entry','unmounted','mounted_mg_generic')) >= counts['completed']
    return dict(bounds_half_open=bounds,admitted_entries=dict(sorted(entries.items())),
                returns_by_path_and_name=dict(sorted(by_tag.items())),overall=counts,
                served_owners=len(owners),served_ticks=len(tick_counts),
                most_served_in_one_tick=max(tick_counts.values(),default=0),
                first_return={NAMES[k]+'/'+n:v for (k,n),v in examples.items()})


def run():
    baseline = previous.measured(OLD/'candidate-cost.log.gz')
    candidate = previous.measured(HERE/'candidate-cost.log.gz')
    out = dict(b02=baseline,b03a=candidate)
    for name in ('route','course_goals_21_to_23'):
        if name in baseline and name in candidate:
            a,b = baseline[name]['mean_self_ms'],candidate[name]['mean_self_ms']
            out[name+'_difference_ms'] = {k:b[k]-a[k] for k in a}
    out['tag_requests'] = tags(HERE/'tag-events.bin.gz', candidate['route']['bounds_half_open'])
    return out


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
