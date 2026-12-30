"""Compare the production cache with the recorded original GAME wrapper."""
import argparse
import json
from pathlib import Path

NAMES = (
    "cache_axis_0", "cache_axis_1", "cache_axis_2", "duration_100", "duration_101", "duration_250",
    "bounce_flag_return_tick_without_impact", "start_solid_uses_current_origin_and_tick",
    "non_bouncing_impact_writes_both_ticks", "no_impact_surface_uses_current_origin_and_tick",
)

def compare(original, plain, asan):
    original = json.loads(original.read_text(encoding="utf-8"))
    data = plain.read_text(encoding="utf-8").splitlines()
    assert data == asan.read_text(encoding="utf-8").splitlines()
    assert len(data)==len(NAMES)+1 and data[-1].startswith("PASS native cache owner")
    cases = {}
    for expected_name, row in zip(NAMES,data[:-1],strict=True):
        name, returned, sampled, x, y, z, rays = row.split()
        assert name==expected_name
        original_case=original["cases"][name]
        observed={"return_tick":int(returned),"sample_tick":int(sampled),
                  "xyz":[float(x),float(y),float(z)],"ray_count":int(rays)}
        assert observed=={"return_tick":original_case["return_tick"],"sample_tick":original_case["out_tick"],
                          "xyz":original_case["forecast"],"ray_count":len(original_case["flight_traces"])},name
        cases[name]=observed
    return {"original_game_sha256":original["game_sha256"],"cases":cases,
            "rays_total":sum(case["ray_count"] for case in cases.values()),
            "plain_and_asan":"identical"}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original",type=Path)
    parser.add_argument("plain",type=Path)
    parser.add_argument("asan",type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())),indent=2))
