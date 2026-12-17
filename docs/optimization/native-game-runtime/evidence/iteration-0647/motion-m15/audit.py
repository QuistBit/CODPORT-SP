"""M15. Apply to a private string only, with or without the pinned M13 overlay."""
import hashlib
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).parent
ORIGINAL = "9b2594a46755cef2d406c144213da97cbcf68aae1b4fc9acb619878ca770f93e"
M13 = "322c312e4b1b34d931443b8a174fe633c41d718c74dfa3591677c0600d9514d7"
PINS = {
    "bg_cod1_node_candidates.h":"5677274ce18756a1f9e568e88baae4c08578903da9cbc043043f1a8dfbc9c714",
    "bg_cod1_node_reachable.h":"030c04309baab601d142ff93df00f426267288d95732fbd3a03011594820dc61",
    "bg_cod1_path_navigation.h":"f85a99599f5d4aff0f505f34664795f582fdb7ea2270d0b167cd582b2d087506",
    "bg_cod1_path_search.h":"9984d967b559a7ca08c6a007d976b8140c8d80defc3a9ae2c29ea2b0dfe1efc5",
    "g_cod1_node_tree.h":"b3579d51ec24d0e4ae6722fb13c8405ed83daf3dd67bae9e5346495b45f4c4c2",
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def overlay(text):
    crlf = "\r\n" in text
    text = text.replace("\r\n","\n")
    digest = sha(text.encode())
    require(digest in (ORIGINAL,M13), "baseline")

    def change(anchor, replacement):
        nonlocal text
        require(text.count(anchor)==1, anchor)
        text=text.replace(anchor,replacement)

    if digest == M13:
        change("!memcmp(value.request.goal,cod1GraphPrepared->records+996*116+0x38,12)", "m15Attempt")
    key="int G_Cod1NodeGraphPlanActorPath("
    change(key,(HERE/"scan.inc").read_text()+"\n"+key)
    key="cod1ActorRouteGraphPlan_t plan={0};"
    change(key,key+"\n static int m15Printed;\n M15Counts m15={0};int m15Attempt=0;")
    key="plan.graphReceipt=call.pin.receipt;plan.topologyRevision=call.pin.revision;"
    change(key,key+"""
 if(!m15Printed && plan.result.goalQueries==1){
  m15Attempt=1;M15Scan(&m15,value.request.goal,call.pin.revision);
 }""")
    key="*out=plan;"
    change(key,key+"\n"+(HERE/"emit.inc").read_text())
    require(text.index("m15Attempt=1")<text.index("if(!Cod1RouteGraphEnd(&call.pin)||!ok")<text.index("[M15 area]"),"scope")
    require(text.count("[M15 ")==3,"output")
    return text.replace("\n","\r\n") if crlf else text


def parse(log):
    schema = [
        ("area","tick receipt topology xyz valid n source both left added area zChanged"),
        ("filters","zero flag height eligible center centerOK pruned capped kept linked box"),
        ("result","tick receipt topology planes targets closest rays goal"),
    ]
    rows=[line[line.index("[M15 "):] for line in log.splitlines() if "[M15 " in line]
    require(len(rows)==3,"budget")
    v={}
    for line,(name,fields) in zip(rows,schema):
        tag=f"[M15 {name}] "
        require(line.startswith(tag),"order")
        pairs=line[len(tag):].split()
        require(len(pairs)==len(fields.split()),"width")
        for pair,k in zip(pairs,fields.split()):
            key,raw=pair.split("=")
            require(key==k,"key")
            if k=="xyz":
                value=tuple(map(float,raw.split(",")))
                require(len(value)==3 and all(math.isfinite(x) for x in value),"center")
            else:
                require(re.fullmatch(r"-?\d+",raw),"integer")
                value=int(raw)
                require(value>=(-1 if k in ("closest","goal") else 0),"sign")
            require(k not in v or v[k]==value,"identity")
            v[k]=value
    require(v["receipt"] and v["topology"] and v["valid"]==1 and 0<v["n"]<=2048,"invalid view")
    require(v["source"]==v["both"]+v["left"] and v["area"]==v["both"]+v["added"]
            and v["source"]+v["added"]<=v["n"],"domain")
    require(v["area"]==sum(v[k] for k in ("zero","flag","height","eligible")),"filters")
    require(v["eligible"]==sum(v[k] for k in ("pruned","capped","kept")),"walk")
    require(v["zChanged"]<=v["area"] and v["centerOK"]<=v["center"]<=v["area"]
            and v["centerOK"]<=v["eligible"],"positions")
    require(max(v["linked"],v["box"])<=v["kept"]<=64 and (not v["capped"] or v["kept"]==64),"capacity")
    require(v["rays"]<=v["targets"]<=64 and v["planes"]<=4 and
            max(v["goal"],v["closest"])<v["n"],"result")
    require((v["closest"]>=0)==bool(v["targets"]) and (v["targets"] or v["goal"]==-1),"index")
    return v, v["kept"]==v["targets"]


def test():
    rows="""[M15 area] tick=11 receipt=7 topology=9 xyz=0,0,-2.5 valid=1 n=9 source=5 both=4 left=1 added=2 area=6 zChanged=4
[M15 filters] zero=1 flag=1 height=1 eligible=3 center=1 centerOK=1 pruned=1 capped=0 kept=2 linked=1 box=1
[M15 result] tick=11 receipt=7 topology=9 planes=0 targets=2 closest=4 rays=0 goal=4"""
    assert parse(rows)[1] and not parse(rows.replace("targets=2","targets=1"))[1]
    for bad in (rows+ "\n"+rows,rows.splitlines()[0],rows.replace("tick=11","tick=12",1),
                rows.replace("-2.5","nan"),rows.replace("valid=1","valid=0"),rows.replace("kept=2","kept=1"),
                rows.replace("capped=0 kept=2","capped=1 kept=1"),rows.replace("left=1","left=0"),
                rows.replace("flag=1","zero=1"),rows.replace("flag=1","flag=2"),rows.replace("goal=4","goal=9")):
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError("bad input admitted")


if __name__=="__main__":
    require(__debug__,"enable assertions")
    game=Path(sys.argv[1])
    for name,pin in PINS.items():
        require(sha((game/name).read_bytes())==pin,name)
    source=(game/"g_cod1_node_graph_stage.inc").read_text()
    edited=overlay(source)
    assert overlay(source.replace("\n","\r\n")).replace("\r\n","\n")==edited
    for bad in (source+" ",edited):
        try:
            overlay(bad)
        except ValueError:
            continue
        raise AssertionError("unverified source")
    test()
    print("PASS pins, overlay, CRLF, parser, mismatch and negative controls",sha(edited.encode()))
