#!/usr/bin/env python3
"""Check an authored benchmark BSP against GAME's key, V7 and follow kernels."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import random
import re
from struct import unpack_from
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g_cod1_node_prepare.h"
#include "g_cod1_dynamic_path_graph.h"
#include "bg_cod1_follow14.h"
#undef assert
#define assert(x) do { if(!(x)){fprintf(stderr,"%d %s\n",__LINE__,#x); exit(81);} } while(0)

enum { LIMIT=2048, N=513, DEGREE=8, ANCHOR=37, PITCH=160 };
static unsigned char raw[LIMIT*116],map[LIMIT*2],prepared[N*116];
static unsigned per_id[LIMIT],parents[LIMIT],depths[LIMIT],groups[LIMIT],kinds[LIMIT];
static unsigned char payload[150000],vis[(N*(N-1)+7)/8];
static C1NAV14_V7NodeData wire_nodes[N];
static C1NAV14_V7LinkData wire_links[N*DEGREE];
static C1DPV7Row rows[N];
static C1DPV7Link edges[N*DEGREE];

static int floor_query(void *user,const float*start,const float*lo,const float*hi,
                       const float*end,unsigned skip,unsigned mask,C1DPPlaceTrace*out){
    unsigned *calls=user;
    assert(lo[2]==0 && skip==0x7ff && mask==0x00820011u);
    assert(start[0]==end[0] && start[1]==end[1]);
    if(hi[2]==30){
        assert(start[2]==25 && end[2]==-232);
        out->fraction=25.0f/257.0f;
    }else{
        assert(hi[2]==72 && start[2]==0 && end[2]==0);out->fraction=1;
    }
    out->end[0]=start[0];out->end[1]=start[1];out->end[2]=0;
    (*calls)++;
    return 1;
}

static int draw(void *user,int *value){
    unsigned *state=user;
    *state=*state*1664525u+1013904223u;
    *value=(int)((*state>>16)&32767u);
    return 1;
}

static void follow(const C1DPGraphCandidate*g){
    C1FollowPoint pts[ANCHOR+1]={{0}};
    const float position[3]={-1920,0,24};
    unsigned slot=0;
    float best=FLT_MAX;
    for(unsigned i=1;i<=ANCHOR;i++){
        const unsigned char *r=g->records+116*(i-1);
        assert(C1NAV14_SortU16(r+0x50)==1);
        if(C1FollowNear(g->physical[i-1].origin,position,&best))slot=i;
        pts[i].parent=(unsigned short)(1+C1NAV14_SortS16(C1NAV14_SortU16(r+0x54)));
        pts[i].depth=(unsigned short)C1NAV14_SortU16(r+0x52);
        if(i>1){
            unsigned pred=pts[i].parent;
            assert(pred && pred<i);
            const float *p=g->physical[i-1].origin,*q=g->physical[pred-1].origin;
            assert(p[0]-q[0]==-PITCH && fabsf(p[1]-q[1])<=PITCH);
        }
    }
    assert(slot==ANCHOR && pts[slot].depth==7 && best==576.0f);
    for(unsigned seed=1;seed<=64;seed++){
        unsigned state=seed;
        for(unsigned i=1;i<=ANCHOR;i++)pts[i].available=1;
        for(unsigned i=0;i<32;i++){
            unsigned choice=0;
            assert(C1FollowSelect(pts,1,ANCHOR,slot,-5,-1,0,0,draw,&state,&choice));
            assert(choice && choice<slot && pts[choice].available);
            assert(pts[choice].depth>=2 && pts[choice].depth<=6);
            if(i==0)assert(pts[choice].depth==6 && g->physical[choice-1].origin[0]==-1760);
            pts[choice].available=0;
        }
    }
}

static void check_graph(const char *file){
    FILE *f=fopen(file,"rb");unsigned calls=0;
    assert(f);size_t bytes=fread(payload,1,sizeof(payload),f);
    assert(bytes>0 && feof(f));fclose(f);
    C1NAV14_V7Layout v=C1NAV14_V7Inspect(payload,bytes,N);
    assert(v.valid && v.nodes==N && v.links==3832 && v.consumed==bytes);
    assert(C1NAV14_V7Decode(payload,bytes,N,wire_nodes,N,wire_links,N*DEGREE,vis,sizeof(vis)));
    for(unsigned i=0;i<sizeof(vis);i++)assert(vis[i]==0xff);
    for(unsigned i=0;i<N;i++){rows[i].first=wire_nodes[i].first;rows[i].count=wire_nodes[i].count;}
    for(unsigned i=0;i<v.links;i++){
        edges[i].target=wire_links[i].target;edges[i].distance_bits=wire_links[i].distanceBits;
    }
    C1DPGraphFailure fail;
    C1DPGraphCandidate *g=C1DP_GraphBuild(prepared,sizeof(prepared),N,rows,edges,v.links,floor_query,&calls,&fail);
    if(!g)fprintf(stderr,"graph failed at stage %u index %u\n",fail.stage,fail.index);
    assert(g && calls==N*2 && g->tree && g->keys.activePrefix==ANCHOR && !g->keys.invalidInPrefix);
    unsigned covers=0;
    for(unsigned i=0;i<N;i++){
        const float *a=g->physical[i].origin;
        const unsigned char *r=g->records+116*i;
        unsigned n=0;
        assert(a[2]==0 && g->physical[i].type==(fabsf(a[0])==480.0f?3u:1u));
        if(g->physical[i].type==3){
            float yaw;
            memcpy(&yaw,r+0x44,4);
            assert(yaw==(a[0]<0?0.0f:180.0f) && (C1NAV14_SortU16(r+0x2a)&0x8000));
            covers++;
        }
        for(unsigned j=0;j<N;j++){
            const float *b=g->physical[j].origin;
            if(i!=j && fabsf(a[0]-b[0])<=PITCH && fabsf(a[1]-b[1])<=PITCH)n++;
        }
        if(rows[i].count!=n)exit(82);
        for(unsigned l=rows[i].first;l<rows[i].first+rows[i].count;l++){
            unsigned j=edges[l].target;
            const float *b=g->physical[j].origin;
            float dx=fabsf(a[0]-b[0]),dy=fabsf(a[1]-b[1]),d;
            memcpy(&d,&edges[l].distance_bits,4);
            if(i==j || dx>PITCH || dy>PITCH || d!=sqrtf(dx*dx+dy*dy))exit(82);
            for(unsigned k=rows[i].first;k<l;k++)assert(edges[k].target!=j);
        }
    }
    assert(covers==38);
    follow(g);
    C1DP_GraphDestroy(g);
    printf("PASS physical graph %u nodes %u links %u covers, 64 runs of 32 follow goals\n",v.nodes,v.links,covers);
}

int main(int argc,char **argv){
    assert(argc==3);
    FILE *f=fopen(argv[1],"r");unsigned n,cases=0;
    assert(f);
    while(fscanf(f,"%u",&n)==1){
        C1NAV14_KeysResult out;
        assert(n>0 && n<=LIMIT);
        for(unsigned i=0;i<n;i++){
            C1NPInput v={0};unsigned name,target;int x,y,yaw;
            assert(fscanf(f,"%u%u%u%d%d%d%u%u%u%u",&kinds[i],&name,&target,&x,&y,&yaw,
                          &per_id[i],&groups[i],&depths[i],&parents[i])==10);
            v.index=i;v.type=kinds[i];v.origin[0]=(float)x;v.origin[1]=(float)y;v.origin[2]=24;
            v.targetname=(unsigned short)name;v.target=(unsigned short)target;
            v.hasYaw=yaw>=0;v.yaw=(float)yaw;
            assert(C1NP_Prepare(raw+116*i,&v));
        }
        if(!cases){assert(n==N);memcpy(prepared,raw,sizeof(prepared));}
        assert(C1NAV14_NodeKeys(raw,sizeof(raw),n,map,sizeof(map),0,&out));
        assert(out.status==C1NAV14_KEYS_OK && !out.invalidInPrefix);
        for(unsigned i=0;i<n;i++){
            unsigned j=C1NAV14_SortU16(map+2*i);
            assert(j==per_id[i] && j<n && C1NAV14_Key(raw,j,0x28)==i);
            assert(C1NAV14_Key(raw,j,0x50)==groups[i] && C1NAV14_Key(raw,j,0x52)==depths[i]);
            assert(C1NAV14_Key(raw,j,0x54)==parents[i]);
            assert(C1NAV14_SortU32(raw+116*j+0x24)==kinds[i]);
        }
        cases++;
    }
    assert(feof(f));fclose(f);
    check_graph(argv[2]);
    printf("PASS %u GAME node sort and chain remap comparisons\n",cases);
    return 0;
}
"""


def arena_module(path):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "tools/render_test"))
    spec = importlib.util.spec_from_file_location("benchmark_builder", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def wire(builder):
    bsp = builder.build()
    assert bsp == builder.build() and bsp[:8] == b"IBSP;\0\0\0"

    def part(i):
        size, start = unpack_from("<II", bsp, 8 + 8*i)
        return bsp[start:start + size]

    nodes = []
    for record in re.findall(r"\{([^{}]*)\}", part(29).decode("ascii")):
        fields = dict(re.findall(r'"([^"]+)"\s+"([^"]+)"', record))
        kind = fields["classname"]
        if not kind.startswith("node_"):
            continue
        x, y, z = map(int, fields["origin"].split())
        assert z == 24
        if kind == "node_cover_crouch":
            assert fields["angles"] == ("0 0 0" if x < 0 else "0 180 0")
        nodes.append(builder.Node((x, y), kind, fields.get("targetname", ""), fields.get("target", "")))
    assert nodes == builder.arena_nodes()
    assert [n.point for n in nodes if n.name == "ab_anchor"] == [(-1920, 0)]
    print("BSP", len(bsp), hashlib.sha256(bsp).hexdigest(), flush=True)
    return nodes, part(31)


def cases(builder, nodes):
    yield nodes
    yield list(reversed(nodes))
    rng = random.Random(2003)
    for n in (*range(1, 21), 31, 32, 63, 64, 128, 513, 2048):
        for mixed in (False, True):
            yield [builder.Node((j, 0), "node_cover_crouch" if mixed and rng.randrange(2)
                                else "node_pathnode") for j in range(n)]
    for _ in range(15):
        sample = nodes[:]
        rng.shuffle(sample)
        yield sample
    # More than one independent tree, with a different authored root order.
    other = [n._replace(name="z" + n.name if n.name else "",
                        target="z" + n.target if n.target else "") for n in nodes]
    for _ in range(5):
        sample = nodes + other
        rng.shuffle(sample)
        yield sample


def describe(builder, nodes):
    tokens = {"": 0}
    order = builder.physical_order(nodes)
    keys = builder.node_keys(nodes)
    physical = {authored: index for index, authored in enumerate(order)}
    yield str(len(nodes))
    for i, node in enumerate(nodes):
        group, depth, parent, kind = keys[i]
        assert -kind == {"node_pathnode": 1, "node_cover_crouch": 3}[node.kind]
        row = dict(re.findall(r'"([^"]+)"\s+"([^"]+)"', node.text()))
        yaw = int(row["angles"].split()[1]) if "angles" in row else -1
        args = (-kind, tokens.setdefault(node.name, len(tokens)),
                tokens.setdefault(node.target, len(tokens)),
                *node.point, yaw, physical[i], -group, depth, physical[parent] if parent >= 0 else 65535)
        yield " ".join(map(str, args))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--build", type=Path, default=ROOT / "tools/actor_benchmark/build.py")
    args = parser.parse_args()
    builder = arena_module(args.build)
    nodes, nav = wire(builder)
    rows = [line for case in cases(builder, nodes) for line in describe(builder, case)]
    wrong = builder.navigation([n.point for n in nodes])
    assert wrong != nav
    for invalid in ([builder.Node((0, 0), name="x", target="x")],
                    [builder.Node((i, 0), name=str(i), target=str(1-i)) for i in range(2)],
                    [builder.Node((0, 0), target="x"), builder.Node((1, 0), target="x"),
                     builder.Node((2, 0), name="x")]):
        try:
            builder.physical_order(invalid)
        except ValueError:
            continue
        raise AssertionError("invalid predecessors were accepted")
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        (folder / "cases.txt").write_text("\n".join(rows) + "\n", encoding="ascii")
        (folder / "good.v7").write_bytes(nav)
        (folder / "bad.v7").write_bytes(wrong)
        (folder / "test.c").write_text(CHECK, encoding="ascii")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl.exe", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src/game"),
                        "test.c", "/link", "/incremental:no", "/stack:8388608"],
                       cwd=folder, check=True)
        subprocess.run([str(folder / "test.exe"), "cases.txt", "good.v7"], cwd=folder, check=True)
        refusal = subprocess.run([str(folder / "test.exe"), "cases.txt", "bad.v7"], cwd=folder)
        assert refusal.returncode == 82
        print("PASS stale adjacency in authored order rejected")


if __name__ == "__main__":
    main()
