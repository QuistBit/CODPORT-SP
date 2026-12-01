"""Check overlapping server entries, pacing exclusion and two partials of a single tick."""
from pathlib import Path
from tempfile import TemporaryDirectory
from slice_intervals import HEADER,RECORD,parse,measure

def check():
    rows=[]
    def add(t,tag,arg=0,tid=1):rows.append((t,tid,tag,arg))
    add(1,11);add(3,12);add(3,2);add(4,28,0);add(4,3,0);add(5,26);add(9,27)
    add(10,7);add(11,2);add(12,28,50);add(12,3,50)
    add(13,13);add(14,19,100);add(15,20,100);add(16,21,100)
    add(17,22,100);add(18,25,0);add(19,14,50)
    add(20,17);add(21,8);add(25,9);add(26,18);add(27,1,tid=2);add(28,10)
    add(29,7);add(30,2,50);add(31,3,50)
    add(32,13,50);add(33,21,100);add(34,22,100);add(35,25,2);add(36,14,50);add(37,1,tid=2);add(38,10)
    add(39,7);add(40,2,50);add(41,15,50);add(42,26);add(42,23,100);add(43,24,100);add(43,27)
    add(44,16,50);add(45,28,100);add(45,3,100);add(46,1,tid=2);add(47,10)
    raw=HEADER.pack(2,len(rows),64,20,1000)+b''.join(RECORD.pack(*r) for r in rows)
    d=measure(parse(raw),0,50,100)
    assert d['qpc']==[11,45]
    # Frame(11..12), client(13..19), frame(30..31), client(32..36), frame(40..45).
    assert d['server_union_ms']['n']==5 and d['server_union_total_ms']==17
    assert d['server_union_ms']['max']==6 and d['scopes_ms']['barrier']['max']==3
    assert d['main_contiguous_excluding_wait_ms']['n']==2
    assert d['main_contiguous_excluding_wait_ms']['max']==9
    assert d['scopes_ms']['cap_wait']['max']==4 and d['scopes_ms']['pace']['max']==6
    assert d['partial_result_counts']=={0:1,2:1} and d['partial_count_by_target']=={2:1}
    assert d['renderer_swaps_between_partials_of_same_tick']=={1:1}
    service=d['completed_tick_service_including_incoming_packets']
    assert service['service_per_tick_ms']['mean']==10.5 and service['service_per_tick_ms']['max']==16
    assert service['additional_packet_service_per_tick_ms']['mean']==2
    print('PASS QPCv2 scope union, main segment split, logical target and presentation count')

if __name__=='__main__':check()
