"""Decode only safe numeric control-event metadata from a private port PE32 journal."""
import argparse
from collections import Counter
import hashlib
import json
import mmap
from pathlib import Path
import struct


def analyze(data, constants, limit=2000):
    offset, count, omitted = 0, 0, 0
    counts, records = Counter(), []
    keys = {0, constants['K_MOUSE1'], constants['K_F8'], constants['K_F11']}
    while offset < len(data):
        if count >= (512*1024*1024)//24:
            raise ValueError('Bounded event limit exceeded')
        if len(data)-offset < 24:
            raise ValueError('Truncated header')
        stamp, kind, value, value2, length, _pointer = struct.unpack_from('<iiiiII', data, offset)
        if not 0 <= kind <= 6 or length > 16*1024*1024 or length > len(data)-offset-24:
            raise ValueError('Invalid event type or truncated/oversized payload')
        counts[str(kind)] += 1
        if kind == constants['SE_MOUSE'] or (kind == constants['SE_KEY'] and value in keys):
            if len(records) < limit:
                records.append({'index':count,'time':stamp,'type':kind,'value':value,'value2':value2})
            else:
                omitted += 1
        # Payload, pointer addresses, text/console/packet/other-key contents are never returned.
        offset += 24+length
        count += 1
    return {'event_count':count,'consumed_bytes':offset,'type_counts':dict(counts),
            'control_events':records,'control_events_omitted':omitted,'payloads_exported':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--journal',type=Path,required=True)
    p.add_argument('--layout',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    layout=json.loads(a.layout.read_text(encoding='utf-8-sig'))
    expected={'sysEvent_t.evTime':0,'sysEvent_t.evType':4,'sysEvent_t.evValue':8,
              'sysEvent_t.evValue2':12,'sysEvent_t.evPtrLength':16,'sysEvent_t.evPtr':20}
    if layout['pointer_bytes']!=4 or layout['event']['sizeof']['sysEvent_t']!=24 or layout['event']['offsetof']!=expected:
        raise ValueError('Unqualified event layout')
    if not 0<a.journal.stat().st_size<=512*1024*1024 or a.out.exists():
        raise ValueError('Oversized input or existing output')
    with a.journal.open('rb') as raw, mmap.mmap(raw.fileno(),0,access=mmap.ACCESS_READ) as data:
        result=analyze(data,layout['event']['constants'])
        result.update(format='port PE32 sysEvent_t24',raw_private_path=str(a.journal.resolve()),
                      raw_sha256=hashlib.sha256(data).hexdigest(),raw_bytes=len(data),
                      scope='Queue receipt/order only, not UI consumption/action or performance')
    a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['event_count','raw_bytes','type_counts','payloads_exported']}))


if __name__=='__main__':main()
