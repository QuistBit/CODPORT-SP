"""M13. Offline inputs and two in-memory edits only."""
from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import zipfile

HERE = Path(__file__).parent
BSP = "64afbf1369e174745630af4688548558838302af2c68151b6bedebade6e125c0"
LOG = "725e65d5f4a94abd3c4107ee2812ff732b1b981bbcc0b36ec208ad7410ab3acb"
MANIFEST = "8cc2d64a23666e47dfcc4eb32da176e203231ef22f6fab3cdb24631490acdd67"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(data, expected):
    if sha(data) != expected:
        raise ValueError(expected)
    return data


def inputs(base):
    manifest = json.loads((base / "game-inputs.json").read_bytes())
    pin(json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode(), MANIFEST)
    files = {}
    for part in ("g_cod1_node_registry.inc", "g_cod1_node_prepare.inc", "g_cod1_node_prepare.h",
                 "g_cod1_dynamic_path_graph.h", "g_cod1_dynamic_path_place.h",
                 "g_cod1_node_keys_data.h", "g_cod1_node_tree.h", "g_cod1_node_graph_stage.inc",
                 "bg_cod1_node_candidates.h", "bg_cod1_node_reachable.h", "bg_cod1_path_navigation.h",
                 "g_cod1_node_disconnectpaths.inc", "gsc_host/g_cod1_actor_map_ready.inc",
                 "g_cod1_node_v7.h", "g_cod1_node_sort_data.h", "cod1_angle_normalize14.h"):
        name = ("src/qcommon/" if part.startswith("cod1_angle") else "src/game/") + part
        files[part] = pin((base / "candidate-src" / name).read_bytes(), manifest[name]["sha256"]).decode()
    return files


def after(text, anchor, code):
    if text.count(anchor) != 1:
        raise ValueError(anchor)
    return text.replace(anchor, anchor + "\n" + code)


def preview(base):
    src = inputs(base)
    graph, route = "g_cod1_dynamic_path_graph.h", "g_cod1_node_graph_stage.inc"
    g = after(src[graph], " C1NAV14_KeysResult keys;", " unsigned char m13Reason[3];")
    g = after(g, "memcpy(r+0x24,&p.type,4);memcpy(r+0x38,p.origin,12);", """
  {unsigned id=C1NAV14_SortU16(r+0x28);
   if(id>=995 && id<=997)g->m13Reason[id-995]=(unsigned char)(why+1);}""")
    r = after(src[route], "cod1ActorRouteGraphPlan_t plan={0};", """
 unsigned m13Count=0;
 struct {unsigned index,reason,beforeType,beforeFlags,back,same,inTree,kind,flags,active;
         float beforeZ,xyz[3];} m13[3]={0};""")
    r = after(r, "plan.graphReceipt=call.pin.receipt;plan.topologyRevision=call.pin.revision;",
              (HERE / "sample.inc").read_text())
    r = after(r, "*out=plan;", (HERE / "emit.inc").read_text())
    if not r.index("m13Count=3") < r.index("if(!Cod1RouteGraphEnd(&call.pin)||!ok") < r.index("[M13]"):
        raise ValueError("observer lifetime")
    return {graph: g, route: r}


def f32(n):
    return struct.unpack("<f", struct.pack("<f", n))[0]


def accept(kind, flags, xy2, dz):
    return 0 < kind < 32 and not flags & 1 and f32(xy2) <= 192**2 and dz*dz <= 64**2


def check(base, main, log):
    src = inputs(base)
    rows = pin(log.read_bytes(), LOG).decode(errors="replace").splitlines()

    def fields(tag):
        row, = [r for r in rows if "[E0647 " + tag + "]" in r]
        return dict(x.split("=", 1) for x in row.split() if "=" in x)

    req, plan = fields("REQUEST"), fields("PLAN")
    state = fields("STATE")
    assert [int(state[k]) for k in ("t","slot","node","match","pathnode")] == [24750,178,996,1,1]
    assert req["now"] == state["t"] and req["slot"] == state["slot"]
    assert req["now"] == "24750" and req["planes"] == "0"
    assert [int(plan[k]) for k in ("receipt","topology","startQueries","goalQueries","start",
            "candidates","goal","closest","targets","rays","expanded")] == [1,3,1,1,96,9,-1,-1,0,0,0]
    assert sum("pre-player graph published receipt=1 nodes=1057 links=5655" in r for r in rows) == 1
    goal = tuple(f32(float(x)) for x in req["target"].split(","))
    with zipfile.ZipFile(main / "pak4.pk3") as z:
        assert z.namelist().count("maps/pathfinder.bsp") == 1
        bsp = pin(z.read("maps/pathfinder.bsp"), BSP)
    assert bsp[:8] == struct.pack("<4sI", b"IBSP", 59)

    def lump(number):
        n, p = struct.unpack_from("<II", bsp, 8+8*number)
        assert p+n <= len(bsp)
        return bsp[p:p+n]

    classes = re.findall(r'"(node_\w+)"', src["g_cod1_node_registry.inc"].split(
        "cod1NodeClasses[]={")[1].split("};")[0])
    entities = [dict(re.findall(r'"([^"]*)"\s*"([^"]*)"', x))
                for x in re.findall(r'\{([^}]*)\}', lump(29).decode("latin1"))]
    nodes = [e for e in entities if e["classname"].startswith("node_")]
    assert len(nodes) == 1057 and len(classes) == 17
    v7 = lump(31)
    assert struct.unpack_from("<IH", v7) == (7, len(nodes))
    at, links = 6, 0
    for _ in nodes:
        n, = struct.unpack_from("<H", v7, at)
        at += 2
        assert all(struct.unpack_from("<H", v7, at+j*6)[0] < len(nodes) for j in range(n))
        at += n*6
        links += n
    need = (len(nodes)*(len(nodes)-1)+7)//8
    while need:
        marker = v7[at]
        take = 255-marker if marker >= 128 else marker+1
        assert 0 < take <= need
        at += 1 + (take if marker >= 128 else 1)
        need -= take
    assert links == 5655 and at == len(v7)
    candidates = []
    for i, node in enumerate(nodes):
        xyz = tuple(f32(float(x)) for x in node["origin"].split())
        dx,dy,dz = (x-y for x,y in zip(xyz,goal))
        xy2 = f32(dx*dx+dy*dy)
        if xy2 > 192**2:
            continue
        kind = classes.index(node["classname"])+1
        assert kind == 1 and "spawnflags" not in node
        flags = 0x8000 if "angles" in node else 0
        assert accept(kind,flags,xy2,dz)
        if i == 996:
            assert xyz == goal
        candidates.append((i, int(xy2),dz,flags))
    assert candidates == [(995,12532,-1,0),(996,0,0,32768),(997,28660,-48,0)]
    assert accept(1,32768,192**2,-64)
    assert not any([accept(0,0,0,0),accept(1,1,0,0),accept(1,0,0,-64.01),accept(1,0,192**2+1,0)])
    for text in ("", "xx"):
        try:
            after(text,"x","!")
        except ValueError:
            continue
        raise AssertionError("ambiguous anchor")
    print("PASS authored candidates (id, XY squared, dz, prepared flags)", candidates)
    for k, v in preview(base).items():
        print(k,sha(v.encode()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(*map(Path,sys.argv[1:]))
