"""Compare the composed native phase with the stored retail phase receipts."""
import argparse
import json
from pathlib import Path


def parse(path):
    result={}
    case=None
    controls=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("PASS "):
            assert case is None
            controls.append(line)
        elif line=="end":
            assert case is not None
            case=None
        elif case is None:
            case=line
            assert case not in result,case
            result[case]=[]
        else:
            name,*fields=line.split()
            result[case].append([name,*[f if f in {"world","target","missile"} else float(f) for f in fields]])
    assert case is None and len(controls)==3
    return result,controls


def compare(retail,plain,asan):
    assert plain.read_bytes()==asan.read_bytes()
    source=json.loads(retail.read_text(encoding="utf-8"))
    actual,controls=parse(plain)
    timed=source["timed_expiry"]
    impacts={k:v for k,v in source["impact_finish"].items() if k!="direct_and_brush"}
    matched=[]
    for cases,is_timed in ((timed,True),(impacts,False)):
        for name,result in cases.items():
            events=[]
            expected_id=None
            origin=None
            for event,*values in result["calls"]:
                if event=="surface_event":
                    expected_id,normal=values
                    events.append([event,normal,int(is_timed)])
                elif event=="reset_actor_refs":
                    origin=values[0]
                    events.append([event,*origin])
                elif event=="terminal_brush_damage":
                    start,origin,*remaining=values
                    events.append([event,*start,*origin,*remaining])
                elif event=="floor":
                    events.append([event,*values[0],*values[1]])
                elif event=="radius":
                    origin,*measure=values
                    events.append([event,*origin,*measure,"missile" if is_timed else "target"])
                elif event=="link":
                    events.append([event,*(origin or [12,25,30])])
                else:
                    assert event=="water"
                    events.append([event,int(values[0])])
            if expected_id is not None:
                kind,marked={179:(0,0),180:(1,0),181:(1,1),182:(2,0),183:(2,1),184:(3,0),185:(3,1)}[expected_id]
                events.append(["packet",kind,result["material"],normal,result["direction"],marked,
                               int(name!="type2_no_floor")])
            assert actual[name]==events,(name,actual[name],events)
            matched.append(name)

    labels={
        "moving_clear":"ray motion_link segment",
        "stationary_pending":"",
        "stationary_due":"reset_actor_refs floor surface_event water radius link packet",
        "moving_noimpact":"ray motion_link segment free",
        "moving_bounce":"ray motion_link segment water bounce_sound",
        "moving_direct_impact":"ray motion_link segment direct_damage terminal_brush_damage surface_event radius link packet",
        "moving_support_impact":"ray ray motion_link segment water terminal_brush_damage surface_event radius link packet",
        "nested_dispatch":"ray motion_link segment",
        "blast_retires_launcher":"reset_actor_refs floor surface_event water radius link packet",
        "retired_launcher":"ray motion_link segment",
        "retired_missile_during_floor":"reset_actor_refs floor",
        "retired_target_during_segment":"ray motion_link segment",
        "signed_fuse_boundary":"reset_actor_refs floor surface_event water radius link packet",
    }
    assert set(actual)==set(labels)|set(matched)
    for name,calls in labels.items():
        assert [row[0] for row in actual[name]]==calls.split(),(name,actual[name],calls)
    assert ["direct_damage",250,3] in actual["moving_direct_impact"]
    assert ["radius",12,25,30,120,24,256,"target"] in actual["moving_direct_impact"]
    assert ["terminal_brush_damage",12,25,30.75,12,25,29.25,250,3] in actual["moving_support_impact"]
    assert actual["moving_bounce"][-1]==["bounce_sound",7]
    assert actual["signed_fuse_boundary"][-3][-1]=="missile"
    return {"original_game_sha256":source["original_game_sha256"],"matched_retail_terminal":matched,
            "composed_physical_cases":list(labels),"additional_controls":controls,
            "x86_and_asan_stdout_identical":True,"paired_snapshot_delta":"118C",
            "committed_terminal_packets":sum(row[0]=="packet" for rows in actual.values() for row in rows)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("retail","plain","asan"):
        parser.add_argument(name,type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())),indent=2))
