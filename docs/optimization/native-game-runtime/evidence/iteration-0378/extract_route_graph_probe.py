"""Build the graph-owner component with production operation bodies."""
from pathlib import Path
import re
work=Path(__file__).resolve().parent
game=work/"candidate-src/src/game"
stage=game/"g_cod1_node_graph_stage.inc"
session=game/"cod1_gsc/gsc_session_node_graph.inc"
extra=game/"g_cod1_node_disconnectpaths.inc"
registry=game/"g_cod1_node_registry.inc"


def extract(path,name):
    text=path.read_text(encoding="utf-8")
    a=text.index(name)
    start=text.index("{",a)
    end=start
    depth=0
    tokens=re.finditer(r'/\*.*?\*/|//[^\n]*|"(?:(?:\\.)|[^"\\])*"|[{}]',text[start:],re.S)
    for token in tokens:
        if token[0]=="{":
            depth+=1
        elif token[0]=="}":
            depth-=1
            if depth==0:
                end=start+token.end()
                break
    assert end>start,(path,name)
    return text[a:end]


s=stage.read_text(encoding="utf-8")
declarations=s[s.index("static C1NPPrepared*"):s.index("static void Cod1RouteGraphClear")]
acquire=s[s.index("typedef struct {GscSession*session;uint64_t id,world,receipt;"):s.index("static int Cod1GraphResourceCurrent")]
late=s[s.index("static struct {int active,built,checking;"):s.index("int G_Cod1NodeGraphPostCohortPrivate")]
actor=s[s.index("static struct {int active;GscSession*session;uint64_t id,receipt;GscEntityRef row;"):s.index("static void Cod1GraphRelease")]
route=s[s.index("typedef struct {\n Cod1RouteGraphPin pin;"):s.index("static int Cod1ActorRouteServicesMatch")]
out=[
    declarations,late,actor,acquire,route,"static cod1NavigationResource_t cod1GraphResource;",
    "static int Cod1GraphAcquireCurrent(const C1GraphAcquire*);",
    "static int Cod1GraphInitialOwners(C1GraphAcquire*,C1DPGraphCandidate*);",
    extract(registry,"static int Cod1NodeOverlap("),
    extract(stage,"static void Cod1RouteGraphClear("),
    extract(stage,"static void Cod1GraphTopologyChanged("),
    extract(stage,"static int Cod1RouteGraphPrivate("),
    extract(stage,"static const C1PNGraph*Cod1RouteGraphView("),
    extract(stage,"int G_Cod1NodeGraphPostCohortPrivate("),
    extract(stage,"static void Cod1GraphRelease("),
    extract(stage,"void G_Cod1NodeGraphStageClear("),
    extract(stage,"void G_Cod1NodeGraphStageDiscard("),
    extract(stage,"static void Cod1GraphSessionRetire("),
    extract(stage,"static int Cod1GraphResourceCurrent("),
    extract(session,"int gsc_session_node_graph_current("),
    extract(session,"int gsc_session_node_graph_check_begin("),
    extract(session,"int gsc_session_node_graph_check_current("),
    extract(session,"int gsc_session_node_graph_end("),
    extract(stage,"static int Cod1GraphPublishedOwnerCurrent("),
    extract(stage,"int G_Cod1NodeGraphPublish("),
    extract(stage,"static int Cod1GraphTargetPrivate("),
    extract(stage,"int G_Cod1NodeGraphPublishedInitialOwners("),
    extract(stage,"int G_Cod1NodeGraphConnectPaths("),
    extra.read_text(encoding="utf-8"),
    extract(stage,"static int Cod1RouteGraphClockCurrent("),
    extract(stage,"static int Cod1RouteGraphPinCurrent("),
    extract(stage,"static int Cod1RouteGraphEnd("),
    extract(stage,"static int Cod1RouteGraphBegin("),
    extract(stage,"static int Cod1ActorRouteServicesMatch("),
    extract(stage,"static int Cod1ActorRouteGraphCurrent("),
    extract(stage,"static int Cod1ActorRouteGraphSight("),
    extract(stage,"static int Cod1ActorRouteGraphTrace("),
    extract(stage,"static const C1PNGraph*Cod1ActorRouteGraphBorrow("),
    extract(stage,"int G_Cod1NodeGraphPlanActorPath("),
]
(work/"graph_owner_bodies.inc").write_text("\n\n".join(out)+"\n",encoding="utf-8",newline="\n")
