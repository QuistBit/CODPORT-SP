"""Compare the shared client rebase and step with the R237 SP x86 clock oracle."""
import json
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
report = root / "docs/optimization/evidence/native-actor-runtime/stage-4/retail-clock/client-transfer.json"
rows = []
for record in json.loads(report.read_bytes())["observations"]:
    phase, old, cycle, old_cycle, remaining, goal, current, rate = record["client"] or [0]*8
    c_value = ",".join(map(str, (phase, old, remaining, goal, current, rate, cycle, old_cycle)))
    rows.append('{"%s",%s,%u,%u,{%s}}' % (record["action"], record["value"], record["cycle"], record["present"], c_value))
with tempfile.TemporaryDirectory(prefix="cod1-transfer-") as name:
    tmp = Path(name)
    (tmp/"retail_client_transfers.inc").write_text("static const Observation obs[]={\n"+",\n".join(rows)+"\n};\n")
    exe = tmp / "transfer.exe"
    source = Path(__file__).with_name("shared_dobj_client_transfer_test.c").resolve()
    subprocess.run(["cl", "/nologo", "/std:c11", "/O2", "/MT", "/D_CRT_SECURE_NO_WARNINGS",
                    "/I"+str(tmp), str(source), "/Fe"+str(exe)], cwd=tmp, check=True)
    subprocess.run([exe], cwd=tmp, check=True)
