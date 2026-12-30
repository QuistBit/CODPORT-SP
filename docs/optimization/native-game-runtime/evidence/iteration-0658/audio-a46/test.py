from pathlib import Path
import sys
import verify46 as v

if not __debug__:
    raise RuntimeError("assertions required")
denied = 0


def reject(f, *args):
    global denied
    try:
        f(*args)
    except (AssertionError, ValueError):
        denied += 1
    else:
        raise RuntimeError("accepted corrupt ledger")


def basis(empty):
    rows = {str(s): [0]*32 for s in v.SLOTS[:7]}
    if not empty:
        rows["220"][14] = rows["220"][16] = 1
        rows["221"][15] = rows["221"][16] = 1
        rows["222"][15] = rows["223"][15] = rows["223"][16] = 1
    game = dict(epoch=[0, 1], outside=0, owners=dict.fromkeys(rows, 1), windows=[dict(owners=rows)])
    return dict(accepted=True, A32_accepted=True, interval_sha256="fixture", measurements=dict(game=game))


def case(folder):
    def read(i):
        return (folder/f"mode{i}.log").read_bytes().splitlines(True)
    lines = read(0)
    d = basis(False)
    result = v.verify(lines, d)
    assert not v.verify(read(1), basis(True))["groups"]
    g = result["groups"]
    assert g["aim/224/fail"]["all_three"] == 1
    assert g["aim/141/fail"]["no_calls"] == 1
    assert g["frame/225/fail"]["allocation_failures"] == 1
    assert g["update/225/fail"]["invalid"] == 1
    assert g["aim/other/fail"]["goal_failed"] == 1
    assert g["aim/141/pass"]["sync"] == 2
    for i in range(2, 8):
        reject(v.records, read(i))
    for i in range(len(lines)):
        reject(v.records, lines[:i]+lines[i+1:])
        reject(v.records, lines[:i]+[lines[i]]+lines[i:])
    reject(v.records, lines[:-1]+[lines[-1].rstrip()])
    reject(v.records, lines[:1]+[b"gap\n"]+lines[1:])
    reject(v.records, lines[:1]+[lines[2], lines[1]]+lines[3:])
    reject(v.records, lines[:1]+[lines[1][:-4]+b"9\n"]+lines[2:])
    reject(v.verify, lines, basis(True))
    game = d["measurements"]["game"]
    game["owners"]["220"] = 2
    reject(v.verify, lines, d)
    game["owners"]["220"] = 1
    game["epoch"] = [0, 2]
    reject(v.verify, lines, d)
    return result


left, right = [case(Path(p)) for p in sys.argv[1:]]
print(v.compare(left, right))
reject(v.compare, right, left)
right["order"] ^= 1
reject(v.compare, left, right)
print("negative cases", denied)
