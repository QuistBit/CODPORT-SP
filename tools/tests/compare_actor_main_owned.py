"""Check the frozen public API, candidate public API and by-value Session/VM path."""
import argparse
import json
from pathlib import Path

FIELDS=("vm","scenario","adapter","ok","session_state","selected","last_frame","task_serial","receipt",
        "references","old_owner_releases","animation_steps","error","callbacks")
SCENARIOS=("retain_waiter","retain_sleeper","stale_input","borrowed_actor_mutated","map_replaced",
           "actor_reused","reentrant_session","replace_without_release","external_range_mutated",
           "map_replaced_in_last_callback","replace","retire_after_replace","first_entry")

def decode(path):
    result={}
    for row in json.loads(path.read_text()):
        assert len(row)==len(FIELDS)
        item=dict(zip(FIELDS,row))
        key=(int(item.pop("vm")),int(item.pop("scenario")),item.pop("adapter"))
        assert key not in result
        result[key]=item
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("reference","candidate","output"):p.add_argument(arg,type=Path)
    a=p.parse_args()
    old,new=decode(a.reference),decode(a.candidate)
    assert len(old)==26 and len(new)==50
    matched=0
    rows=[]
    for vm in range(2):
        for case,name in enumerate(SCENARIOS):
            ref=old[vm,case,"public"]
            assert ref==new[vm,case,"public"],(vm,name,"public regression")
            observed=new.get((vm,case,"owned"))
            if case==8:
                assert observed is None
                status="pointer-only external alias"
            elif case==9:
                assert ref["ok"]=="1" and observed["ok"]=="0"
                status="typed retired the late-replaced map"
            else:
                assert ref==observed,(vm,name,"typed regression")
                status="equal";matched+=1
            rows.append({"vm":["classic","stack"][vm],"scenario":name,"result":status,
                         "baseline":ref,"typed":observed})
    result={"public_equal":len(old),"typed_equal":matched,
            "callback_key":{"m":"map.current","c":"actor certificate.current","v":"allocator.validate",
                            "s":"select","a":"animation step","0":"prepare replacement","1":"commit replacement",
                            "i":"enter recursive Session call","r":"recursive Session returned"},
            "cases":rows}
    a.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print("26 frozen/public observations equal; 22 shared typed observations equal; 2 late map retirements.")

if __name__=="__main__":main()
