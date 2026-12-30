"""Model future /sourceDependencies with one private include substitution."""
from pathlib import Path
import copy
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import after
import audit
import report


def reject(fn,*args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise RuntimeError("unexpected pass")


def test(root, pair, trial):
    plan = audit.read(pair/"PLAN.json")
    deps = root/"game-fields/obj/game/dependencies"
    actual = [audit.read(p)["Data"] for p in sorted(deps.glob("*.json"))]
    tree = (root/"profile-src").resolve()
    check = after.check_dependencies
    reject(check,tree,plan,actual)
    proposed = copy.deepcopy(actual)
    host = next(d for d in proposed if Path(d["Source"]).name == Path(audit.ENTITY).name)
    host["Includes"] = [str(tree/audit.PRIVATE) if Path(x).name == Path(audit.ORIGINAL).name else x for x in host["Includes"]]
    check(tree,plan,proposed)
    reject(check,tree,plan,proposed[:-1])
    reject(check,tree,plan,proposed+proposed[:1])
    for key in [audit.ORIGINAL,"tools/source-revisions/541A/qcommon/cod1_actor_generic_tree14.h"]:
        host["Includes"].append(str(tree/key))
        reject(check,tree,plan,proposed)
        host["Includes"].pop()
    pair_files = []
    for side in ("baseline","candidate"):
        files = {f.relative_to(pair/side).as_posix():audit.pin(f.read_bytes()) for f in (pair/side).rglob("*") if f.is_file()}
        assert len(files) == 8 and files == plan["branches"][side]["files"]
        pair_files.append(files)
    assert sorted(k for k in pair_files[0] if pair_files[0][k] != pair_files[1][k]) == [audit.ENTITY,audit.PRIVATE]
    # The retained C fixture contains rejections after three calls, invalid input,
    # failed allocation and failed goal. Exercise the report without pretending it was a GAME log.
    helpers = Path(__file__).resolve().parent.parent/"audio-a46"
    sys.path.insert(0,str(helpers))
    import verify46
    with trial.open("rb") as stream:
        epoch,variant,groups,seen,order = verify46.records(stream)
    assert variant == 0
    x = {}
    total = 0
    for key,vals in groups.items():
        fields = dict(zip(verify46.FIELDS,vals))
        fields["invalid"] = fields["calls"]-fields["requested_bytes"]//66496
        fields["allocation_failures"] = fields["requested_bytes"]//66496-fields["allocations"]
        fields["goal_failed"] = fields["allocations"]-fields["goal_ok"]
        total += fields["input_bytes"]+fields["output_bytes"]
        x[f"{verify46.LANES[key//16]}/{(key//2)%8}/{'pass' if key&1 else 'fail'}"] = fields
    d = dict(valid_input=True, interval="fixture", epoch=epoch, A40=dict(complete_emission=True,game_requests_and_span_match=False),
             A46=dict(groups=x,epoch=epoch,interval="fixture",variant=0,transferred=total))
    rows = report.summarize(d)["lanes"]
    assert rows["aim/fail"]["outer_failed_after_three"] == 1
    assert rows["aim/fail"]["started_without_three_successes"] == 1
    assert rows["frame/fail"]["allocation_failures"] == rows["update/fail"]["invalid"] == 1
    assert rows["aim/fail"]["goal_failed"] == rows["aim/fail"]["no_calls"] == 1
    d["A46"]["transferred"] += 1
    reject(report.summarize,d)
    print(json.dumps(rows,sort_keys=True))


if __name__ == "__main__":
    test(*map(Path,sys.argv[1:]))
