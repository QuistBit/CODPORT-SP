from pathlib import Path
import json
import subprocess

root=Path(__file__).resolve().parent
probe=json.loads((root/"RETAIL_HINT_ORDER.json").read_text(encoding="utf-8-sig"))
control=list(probe["cases"].values())
rows=[]
for row in control:
    flat=[value for xyz in row["authored"] for value in xyz]
    rows.append(" ".join(str(x) for x in [len(row["authored"]),*row["center"],*flat]))
inputs="\n".join(rows)+"\n"
outputs=[]
for cfg in ("retask-plain","retask-asan"):
    exe=root/cfg/"actor_retask.exe"
    res=subprocess.run([str(exe),"--hints"],input=inputs,text=True,capture_output=True,check=True)
    assert not res.stderr,res.stderr
    for line,row in zip(res.stdout.splitlines(),control,strict=True):
        count,*values=line.split()
        replay=list(map(float,values))
        assert int(count)==len(row["ordered"])
        assert replay==[value for xyz in row["ordered"] for value in xyz],(cfg,count)
    outputs.append(res.stdout)
assert outputs[0]==outputs[1]
print("PASS exact retail hint order cases=10 per configuration, including ties and 128 hints")
(root/"HINT_ORDER_RESULT.txt").write_text("PASS exact retail hint order cases=10 per configuration, including ties and 128 hints\n",encoding="utf-8")
