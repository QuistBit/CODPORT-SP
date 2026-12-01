"""Verify submitted owner generations on a recorded local SP route, after the renderer's return."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import struct


def verify(directory):
    model=json.loads((directory/'observed-owners.json').read_bytes())
    header=struct.Struct('<Iiiiq')
    event=struct.Struct('<q11I2i13f')
    counts=defaultdict(Counter)
    timeline=defaultdict(list)
    with gzip.open(directory/'present-scene.bin.gz','rb') as stream:
        version,n,cap,size,hz=header.unpack(stream.read(header.size))
        assert version==1 and 0<n<=cap and size==event.size and hz>0
        remaining=n
        while remaining:
            batch=min(8192,remaining)
            data=stream.read(batch*event.size)
            assert len(data)==batch*event.size
            for row in event.iter_unpack(data):
                if row[3]!=4 or row[13]!=1:continue
                q,actor,generation,wire,tick,handle=row[0],str(row[5]),row[6],row[4],row[7],row[8]
                counts[actor][str(generation)]+=1
                if not timeline[actor] or timeline[actor][-1]['generation']!=generation:
                    # This trace records direct submitted actors in Training only.
                    # A full new map that also has direct actors needs a separate map identity.
                    timeline[actor].append({'generation':generation,'first_observed_qpc':q,
                        'first_observed_tick':tick,'wire':wire,'handle':handle})
            remaining-=batch
    assert dict(counts)==model['accepted_by_slot_generation']
    assert dict(timeline)==model['generation_timeline']
    changes={int(actor) for actor,rows in timeline.items() if len(rows)>1}
    assert changes==set(model['slots_with_more_than_one_submitted_generation'])
    for rows in timeline.values():
        values=[r['generation'] for r in rows]
        assert len(values)==len(set(values)),('previous owner returned',values)
    with gzip.open(directory/'visual-counters.log.gz','rt',encoding='utf-8') as stream:
        final=[s.rstrip() for s in stream if s.startswith(('[shared pose]','[shared presentation]')) and
               ('reason=shutdown' in s or 'reason=command' in s)]
    assert final==model['map_closure']
    route=json.loads((directory/'startup.json').read_bytes())['route']
    if route=='full':
        assert any('map=maps/training.bsp reason=shutdown' in s for s in final)
        assert any('map=maps/us_intro.bsp reason=command' in s for s in final)
    else:
        assert route=='short'
        assert any('map=maps/training.bsp reason=command' in s for s in final)
    print(f'{sum(sum(v.values()) for v in counts.values())} successful submissions, changed owner slots {sorted(changes)}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    verify(parser.parse_args().archive)
