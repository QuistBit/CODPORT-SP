"""Verify the packaged checksums and recalculate the paired result without MSVC."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import median

HERE = Path(__file__).resolve().parent


def verify():
    for entry in (HERE / "SHA256SUMS").read_text().splitlines():
        digest, name = entry.split("  ",1)
        assert sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    meta = json.loads((HERE / "patch.json").read_text())
    assert sha256((HERE / "guard.patch").read_bytes()).hexdigest() == meta["patch_sha256"]
    measured = json.loads((HERE/"measurements.json").read_text())
    rows, summary = measured["blocks"], measured["summary"]
    assert len(rows) == summary["blocks"] == 16
    assert measured["geometry_bytes_per_process"] == 818880
    assert measured["canonical_geometry_sha256"] == "5159b45fdfcecaf433722c004a8c716cb7311744424ec98aaf7676705794f303"
    assert measured["checks"]["base"] == [[98,196,196,171]]*6
    assert measured["checks"]["candidate"] == [[98,98,196,171]]*6
    values = {"base":[], "candidate":[]}
    for i,row in enumerate(rows):
        assert row["order"] == (["base","candidate"] if i%4 in (0,3) else ["candidate","base"])
        for arm in values:
            assert len(row[arm]) == 6
            assert all(ticks>0 and frequency>0 and loops==64 for ticks,frequency,loops in row[arm])
            values[arm].append(sum(ticks/frequency/loops*1e6 for ticks,frequency,loops in row[arm])/6)
    delta = [b-a for a,b in zip(*values.values())]
    rng = Random(13182)
    groups = [delta[i:i+4] for i in range(0,len(delta),4)]
    resamples = sorted(median([x for group in rng.choices(groups,k=len(groups)) for x in group]) for _ in range(2000))
    assert summary["base_median_us"] == median(values["base"])
    assert summary["candidate_median_us"] == median(values["candidate"])
    assert summary["paired_median_delta_us"] == median(delta)
    assert summary["candidate_faster_blocks"] == sum(x<0 for x in delta)
    assert summary["interval_us"] == [resamples[49],resamples[1949]]
    print(f"Verified 16 paired blocks, 12,288 timed captures, median delta {median(delta):+.3f} us.")


if __name__ == "__main__":
    verify()
