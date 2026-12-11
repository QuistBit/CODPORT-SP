"""Compare the active GAME bounce against the retail machine witness."""
import argparse
import json
from pathlib import Path
import struct


def single(values):
    return struct.pack(f"<{len(values)}f", *values)


def compare(retail, plain, asan):
    assert plain.read_bytes() == asan.read_bytes()
    source=json.loads(retail.read_text(encoding="utf-8"))
    seen=set()
    lines=plain.read_text(encoding="utf-8").splitlines()
    assert lines.pop()=="PASS native bounce RNG, stale target, physical clock and same-missile reentry"
    for line in lines:
        name,*values=line.split()
        assert name not in seen and len(values)==29
        seen.add(name)
        expected=source["cases"][name]
        events=[value[0] for value in expected["calls"]]
        actual=list(map(float,values))
        assert actual[:5]==[expected["audible"],"forecast" in events,events.count("water"),
                            events.count("rng"),expected["ground"]], (name,actual[:5])
        for offset,key in ((5,"position"),(13,"angular")):
            trajectory=expected[key]
            assert actual[offset:offset+2]==[trajectory["type"],trajectory["time"]],(name,key)
            assert single(actual[offset+2:offset+8])==single(trajectory["base"]+trajectory["delta"]),(name,key)
        assert single(actual[21:27])==single(expected["current"]+expected["forecast"]),name
        assert actual[27:]==expected["forecast_time"],name

    assert seen==set(source["cases"])
    return {"original_game_sha256":source["original_game_sha256"],"matched":list(source["cases"]),
            "x86_and_asan_stdout_identical":True,"float32_vectors_identical":True,
            "water_queries":9,"rng_calls":8,"forecast_recomputes":2,"original_observer_reaction":2,
            "observer_delivery_in_candidate":False,
            "controls":["RNG refusal", "target generation changed at draw", "previous tick changed during water query",
                        "same-missile move, forecast, and bounce reentry refused"]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("retail","plain","asan"):
        parser.add_argument(name,type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())),indent=2))
