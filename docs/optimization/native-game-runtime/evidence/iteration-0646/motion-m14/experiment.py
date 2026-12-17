"""M14. Isolated synthetic records and verified metadata, no native calls."""
from pathlib import Path
from dataclasses import dataclass, replace
import hashlib
import json
import math
import re
import struct
import sys
import zipfile

if not __debug__:
    raise RuntimeError("Enable assertions")


def pinned(data, digest):
    assert hashlib.sha256(data).hexdigest() == digest
    return data


def source_check(base):
    manifest = json.loads((base/"game-inputs.json").read_bytes())
    pinned(json.dumps(manifest,sort_keys=True,separators=(',',':')).encode(),
           "460e79a3740f4c498210271d30a4226b9023b0d15fba9f96699718e02c8a5efe")

    def get(file):
        name = "src/game/" + file
        return pinned((base/"candidate-src"/name).read_bytes(),manifest[name]["sha256"]).decode()

    features = get("gsc_host/g_cod1_campaign_features47.h")
    assert re.search(r"X\(OPENING,\w+,1,0,0\)",features)
    assert re.search(r"X\(GRAPH_STARTUP,\w+,1,0,1\)",features)
    assert "C1CP47_ExpectedFeature(profile,feature,&value)" in get("gsc_host/g_cod1_campaign_lane47.h")
    main = get("g_main.c")
    assert main.index("G_Cod1GscTestGraphBeforePlayer(arg0)") < main.index("G_Cod1PrepareTrainingGoals()")
    registry = get("g_cod1_node_registry.inc")
    training = get("g_cod1_training_goal_placement.inc")
    assert "G_Cod1GscFeature47(C1CP47_F_OPENING)!=1" in training
    assert "if(!trainingGoals.graphReceipt || trainingGoals.epoch!=cod1NodeEpoch)return 0;" in training
    assert "TrainingGraphOrigin(record,out->vector)" in registry
    assert "memcpy(out->vector,record->origin" in registry
    assert "!memcmp(r->origin,position,sizeof(r->origin))" in registry
    goal = get("gsc_host/g_cod1_actor_goal.inc")
    assert goal.index('nodes->read(nodes->user,&q.node,"origin"') < goal.index("mapped&&G_Cod1NodePathGoalCurrent")
    assert "defaults.cell0020=placed.status==1?placed.yaw:-1.0f" in goal
    assert "G_Cod1NodePathGoalCurrent(&g->node,g->position)&&ActorMapRawGoalCurrent" in get("gsc_host/g_cod1_actor_scripted_controller.inc")
    assert "if(why)value.type=0;memcpy(value.origin,result.end,12)" in get("g_cod1_dynamic_path_place.h")
    assert "C1NAV14_KeysStore(map+(size_t)C1NAV14_Key(p,i,0x28)*2,i)" in get("g_cod1_node_keys_data.h")


def metadata(main):
    pins = json.loads((Path(__file__).parent.parent/"motion-m06"/"pins.json").read_bytes())
    with zipfile.ZipFile(main/"pak4.pk3") as z:
        def read(name):
            assert z.namelist().count(name)==1
            return pinned(z.read(name),pins["pak4.pk3/"+name])
        b = read("maps/pathfinder.bsp")
        lines = read("maps/pathfinder.gsc").decode("latin1").splitlines()
    n,p = struct.unpack_from("<II",b,8+29*8)
    entities = [dict(re.findall(r'"([^"]*)"\s*"([^"]*)"',x)) for x in re.findall(r'\{([^}]*)\}',b[p:p+n].decode('latin1'))]
    nodes = [e for e in entities if e["classname"].startswith("node_")]

    def unique(name):
        i, = [i for i,node in enumerate(nodes) if node.get("targetname")==name]
        return i

    first = unique(re.search(r'getnode\s*\(\s*"([^"]+)"\s*,\s*"targetname"',lines[1664]).group(1))
    second = unique(nodes[first]["target"])
    assert [first,second]==[1007,996]
    assert all("setgoalnode" in lines[i-1].lower() for i in [1666,1670])
    assert "node.target" in lines[1666] and all(x in lines[1668] for x in ("node.target","targetname","getnode"))
    assert "angles" not in nodes[first] and float(nodes[second]["angles"].split()[1])==90
    assert all(nodes[i]["classname"]=="node_pathnode" for i in [first,second])


@dataclass(frozen=True)
class Row:
    alias: int
    name: int
    target: int
    pos: tuple
    kind: int = 1
    flags: int = 0
    yaw: float = 0.


@dataclass(frozen=True)
class Graph:
    epoch: int
    receipt: int
    mapping: tuple
    rows: tuple


def by_name(graph,key):
    if not key:
        raise ValueError
    row, = [r for r in graph.rows if r.name==key]
    return graph.epoch,1,row.alias


def resolve(graph,ref,receipt,catalog):
    epoch,generation,i = ref
    if not (graph.epoch==epoch and generation==1 and receipt==graph.receipt and receipt
            and 0<=i<len(catalog)==len(graph.mapping)==len(graph.rows)):
        raise ValueError
    k = graph.mapping[i]
    if not 0<=k<len(graph.rows):
        raise ValueError
    row = graph.rows[k]
    if (row.alias!=i or not all(math.isfinite(x) for x in row.pos)
            or (row.name,row.target)!=(catalog[i].name,catalog[i].target)):
        raise ValueError
    return row


def command(row,prior):
    # Numeric equality preserves existing vector bits. Yaw is handled after apply.
    return prior if row.pos==prior else row.pos, row.yaw%360 if row.flags&0x8000 else -1.


def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected refusal")


def controls():
    a,b = Row(0,7,8,(2.,5.,90.)),Row(1,8,0,(3.,6.,91.),flags=0x8000,yaw=90.)
    catalog = (a,b)
    refs = [(4,1,0),(4,1,1)]
    graph = Graph(4,17,(1,0),(replace(b,pos=(3.,6.,-5.),kind=0),replace(a,pos=(2.,5.,4.))))
    first = by_name(graph,7)
    x = resolve(graph,first,17,catalog)
    second = by_name(graph,x.target)
    y = resolve(graph,second,17,catalog)
    assert [first,second]==refs and graph.rows[second[2]]!=y
    assert command(x,a.pos)==(x.pos,-1.) and command(y,x.pos)==(y.pos,90.)
    assert y.kind==0 and not (0xfffffffe & (1<<y.kind))
    # A probe around the resolved endpoint need not select its own row.
    other = replace(y,kind=1,alias=2,name=9,pos=(4.,6.,-4.))
    assert abs(other.pos[2]-y.pos[2])<=64 < abs(other.pos[2]-b.pos[2])
    assert (other.pos[0]-y.pos[0])**2+(other.pos[1]-y.pos[1])**2<=192**2
    for row in [x,y]:
        old = catalog[row.alias]
        assert old.pos!=row.pos  # authored read and authored guard both diverge
    assert command(b,a.pos)==(b.pos,90.)  # unchanged XYZ still requires yaw
    prior = (-0.,1.,2.)
    assert command(replace(b,pos=(0.,1.,2.)),prior)[0] is prior
    reject(by_name,graph,0)
    reject(by_name,replace(graph,rows=(x,x)),7)
    for wrong in [(5,1,1),(4,2,1),(4,1,2)]:
        reject(resolve,graph,wrong,17,catalog)
    for bad in (replace(graph,mapping=(1,1)),replace(graph,mapping=(1,2)),
                replace(graph,receipt=18),replace(graph,rows=(replace(y,name=0),x)),
                replace(graph,rows=(replace(y,pos=(1.,2.,math.nan)),x))):
        reject(resolve,bad,second,17,catalog)
    reject(resolve,graph,second,0,catalog)


if __name__=="__main__":
    source_check(Path(sys.argv[1]))
    metadata(Path(sys.argv[2]))
    controls()
    print("PASS E0646 anchors, aliases, independent XYZ/yaw, zero type, stale and malformed data")
