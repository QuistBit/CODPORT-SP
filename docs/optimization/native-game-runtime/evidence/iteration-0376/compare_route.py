"""Compare exact four-node teams, planes and winning parent chains."""
from pathlib import Path
import json
import re

work=Path(__file__).resolve().parent


def read(name):
    return (work/name).read_text(encoding="utf-8-sig")


def main():
    retail=json.loads(read("NEXT_RETAIL_CONSTRAINED_PATH.json"))["cases"]
    wrapper=json.loads(read("NEXT_RETAIL_PATH.json"))["cases"]
    plain=read("ACTOR_ROUTE_PLAIN.txt")
    asan=read("ACTOR_ROUTE_ASAN.txt")
    assert plain==asan
    matched={}
    for name,ids in re.findall(r"^PAIRED_SEARCH (\w+) nodes=([0-9,-]+) ",plain,re.M):
        matched[name]=[] if ids=="-" else list(map(int,ids.split(",")))
    assert matched=={name:row["selected_node_ids"] for name,row in retail.items()}
    paired_queries={
        "existing_close_goal_no_search":"existing_goal_retained",
        "truncated_more_than_quarter_retained":"truncated_more_than_quarter",
        "truncated_quarter_replans":"truncated_exact_quarter",
        "z_only_change_replans":"z_change",
        "linked_entity_clears_path":"attachment_clears_path",
        "cold_node_search_no_result":"cold_no_node",
        "cold_cache_keeps_geometric_fallback":"cold_geometric_start",
        "path_replacement_has_no_reachable_goal":"replacement_goal_missing",
        "local_constraint_rejects_goal_beyond_plane":"outside_goal_prevents_solve",
        "local_constraint_rejects_start_first":"outside_cached_start_prevents_solve",
    }
    counts={}
    for name,path,start,goal,valid,fallback in re.findall(
            r"^ACTOR_ROUTE (\w+) action=\d+ path=(\d+) via=-?\d+ start_query=(\d+) goal_query=(\d+)"
            r" sight=\d+ trace=\d+ cache=-?\d+/(\d+)/(\d+)",plain,re.M):
        counts[name]=tuple(map(int,(path,start,goal,valid,fallback)))
    for retail_name,port_name in paired_queries.items():
        row=wrapper[retail_name]
        observed=(row["path_lengths"][0],row["calls"].count("find_start_node"),
                  row["calls"].count("find_goal_node"),*row["cache_flags"])
        assert counts[port_name]==observed,(retail_name,port_name,observed,counts[port_name])
    print(f"PASS paired retail port graph chains={len(matched)} and query/count/cache comparisons={len(paired_queries)} in x86 and ASan")


if __name__=="__main__":
    main()
