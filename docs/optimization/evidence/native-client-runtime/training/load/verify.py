"""Check the native Training load profiler output and its nested inclusive timings."""
from pathlib import Path
import gzip
import hashlib
import json
import re


def decode(folder):
    receipt=json.loads((folder/"receipt.json").read_bytes())
    raw=(folder/"log.jsonl.gz").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==receipt["selection_sha256"]
    rows=[json.loads(line) for line in gzip.decompress(raw).splitlines()]
    assert rows==sorted(rows)
    lines=[s for _,s in rows]
    assert any('"com_cod1LoadProfile" is:"1^7"' in s for s in lines)
    assert any("z:        here." in s for s in lines)
    result={}
    rx=re.compile(r"^\[OPT_LOAD\] scope=(\w+) map=([^ ]+) (?:stage=(\w+) ms=(\d+)|total_ms=(\d+))$")
    for s in lines:
        m=rx.fullmatch(s)
        if m and m[1] in ("cg_graphics","cg_init_detail") and m[2]=="maps/training.bsp":
            scope=result.setdefault(m[1],{})
            key=m[3] or "total"
            assert key not in scope
            scope[key]=int(m[4] or m[5])
    assert result["cg_graphics"]["items"]>=0 and result["cg_init_detail"]["flamechunks"]>=0
    for values in result.values():
        assert abs(sum(v for k,v in values.items() if k!="total")-values["total"])<=1
    return result


if __name__=="__main__":
    d=Path(__file__).resolve().parent
    result=decode(d)
    assert result==json.loads((d/"stages.json").read_bytes())
    print(result)
