"""Compare the active GAME movement prefix with published original witnesses."""
import argparse
import json
import struct
from pathlib import Path

def near(actual, expected):
    return len(actual)==len(expected) and all(abs(a-b)<=3e-6 for a,b in zip(actual,expected,strict=True))

def parse(path):
    cases={}
    active=None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("PASS "):
            assert active is None
            continue
        name,*values=line.split()
        if active is None:
            assert not values
            active={"calls":[]}
            cases[name]=active
        elif name=="trace":
            mask,contents,*points=values
            coordinates=list(map(float,points))
            active["calls"].append([name,coordinates[:3],coordinates[3:],int(mask),int(contents)])
        elif name=="medium":
            active["calls"].append([name,bool(int(values[0]))])
        elif name=="link":
            active["calls"].append([name,list(map(float,values))])
        elif name=="water_event":
            active["calls"].append([name,list(map(int,values[:3])),list(map(float,values[3:]))])
        elif name=="end":
            status,base,fraction,*points=map(float,values)
            active.update(status=int(status),z_base=base,fraction=fraction,origin=points[:3],
                          start=points[3:6],direction=points[6:])
            active=None
        else:
            raise ValueError(line)
    assert active is None
    return cases

def compare_calls(observed, expected):
    assert [row[0] for row in observed]==[row[0] for row in expected],(observed,expected)
    for got,want in zip(observed,expected,strict=True):
        if got[0]=="trace":
            assert near(got[1],want[1]) and near(got[2],want[2]) and got[3:]==want[3:],(got,want)
        elif got[0]=="link":
            assert near(got[1],want[1]),(got,want)
        else:
            assert got==want,(got,want)

def compare(flight, water, plain, asan):
    ref=json.loads(flight.read_text(encoding="utf-8"))
    wet=json.loads(water.read_text(encoding="utf-8"))
    assert ref["original_game_sha256"]==wet["original_game_sha256"]
    assert plain.read_text(encoding="utf-8")==asan.read_text(encoding="utf-8")
    actual=parse(plain)
    total=0
    for name,want in ref["cases"].items():
        got=actual[name]
        expected=[row for row in want["calls"] if row[0] in ("medium","trace","link")]
        terminal=[row for row in want["calls"] if row[0] in ("impact","free")]
        compare_calls(got["calls"],expected)
        assert near(got["origin"],want["origin"]) and abs(got["z_base"]-want["z_base"])<=3e-6,name
        assert got["status"]==bool(expected),name
        if expected:
            primary=next(row for row in expected if row[0]=="trace")
            fraction=.5 if terminal and terminal[0][0]=="free" else terminal[0][1] if terminal else 1
            assert near(got["start"],primary[1]) and got["fraction"]==fraction,name
            assert got["fraction"]==((.5 if terminal[0][0]=="free" else terminal[0][1]) if terminal else 1),name
        total+=sum(row[0]=="trace" for row in expected)

    for want in wet["cases"]:
        z=want["stored_z"]
        name=f"water_{'pos' if z>0 else 'neg'}_{abs(z)}"
        got=actual[name]
        rays=want["rays"]
        expected=[["medium",False],["trace",rays[0][1],rays[0][2],rays[0][0],0x4000],
                 ["water_event",want["event_bytes_2_4_5_8_9"][:3],rays[0][1]],
                 ["trace",rays[1][1],rays[1][2],rays[1][0],0x4000],
                 ["link",[struct.unpack("<f",struct.pack("<f",(a+b)/2))[0] for a,b in zip(rays[1][1],rays[1][2],strict=True)]]]
        compare_calls(got["calls"],expected)
        assert got["status"]==1 and got["fraction"]==want["impact"][2],name
        assert near(got["direction"],want["impact"][0]) and near(got["start"],want["impact"][1]),name
        assert near(got["origin"],expected[-1][1]),name
        total+=2
    assert len(actual)==len(ref["cases"])+len(wet["cases"])
    return {"original_game_sha256":ref["original_game_sha256"],"cases":actual,
            "original_cases":len(actual),"rays_total":total,"plain_and_asan":"identical"}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flight",type=Path)
    parser.add_argument("water",type=Path)
    parser.add_argument("plain",type=Path)
    parser.add_argument("asan",type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())),indent=2))
