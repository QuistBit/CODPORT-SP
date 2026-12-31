"""Verify the active campaign overlay, map/root pairing and optional real BSP inventory."""
import argparse
from collections import Counter
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "g_cod1_campaign_lane47.h"

static int legacy(const char *k){abort();return 0;}
static void read_legacy(const char *k,char *s,int n){abort();}
static int accepts(c1cp47Owner *o,uint64_t epoch,const char *map,const char *live,int mask){
 if(!C1CP47_OwnerArm(o,epoch,mask&1))return 0;
 return C1CP47_OwnerAdmit(o,epoch,map,live,!(mask&2),!(mask&4),mask&8,mask&16,mask&32,mask&64,mask&128);
}
int main(void){
 c1cp47Owner o={0};
 unsigned count=sizeof(c1cp47Routes)/sizeof(c1cp47Routes[0]),i,j,mask;
 uint64_t epoch=0;
 const char *invalid[]={NULL,"","mp_dawnville","Burnville","../factory","maps/dam","dam/","gamefinished","pathfinder.bsp"};
 assert(count==33&&count+1==C1CP47_PROFILE_ACTOR_BENCHMARK);
 assert(count+2==C1CP47_PROFILE_COUNT);
 assert(C1CP47_FindMap("actor_benchmark")==&c1cp47Benchmark);
 assert(C1CP47_FindProfile(C1CP47_PROFILE_ACTOR_BENCHMARK)==&c1cp47Benchmark);
 assert(!C1CP47_FindProfile((c1cp47Profile)-1)&&!C1CP47_FindProfile(C1CP47_PROFILE_NONE));
 assert(!C1CP47_FindProfile(C1CP47_PROFILE_COUNT));
 for(i=0;i<sizeof(invalid)/sizeof(*invalid);i++)assert(!C1CP47_FindMap(invalid[i]));
 for(i=0;i<count;i++){
  const c1cp47Route*r=c1cp47Routes+i;
  int startup=c1cp47Startups[r->profile];
  char name[64],root[64];
  assert(C1CP47_FindMap(r->map)==r&&C1CP47_FindProfile(r->profile)==r);
  snprintf(name,sizeof(name),"maps/%s.gsc",r->map);
  assert(!strcmp(name,r->root)&&C1CP47_IsRoot(r->id,name));
  for(j=0;j<count;j++){
   const c1cp47Route*other=c1cp47Routes+j;
   assert(C1CP47_IsRoot(r->id,other->root)==(i==j));
   if(i!=j)assert(!accepts(&o,++epoch,r->map,other->map,0));
  }
  for(mask=1;mask<256;mask++)assert(!accepts(&o,++epoch,r->map,r->map,mask));
  assert(accepts(&o,++epoch,r->map,r->map,0));
  assert(!C1CP47_OwnerActivate(&o,epoch,r->map,1,1,0,0,0));
  assert(C1CP47_OwnerActivate(&o,epoch,r->map,1,1,0,0,1));
  assert(C1CP47_Lane(&o,epoch,1,1,0)==1&&C1CP47_Lane(&o,epoch-1,1,1,0)==0);
  assert(!C1CP47_OwnerCurrent(&o,epoch,c1cp47Routes[(i+1)%count].map,1,1,0,0));
  C1CP47_LaneString(1,o.profile,C1CP47_K_ROOT,root,sizeof(root),read_legacy);
  assert(!strcmp(name,root));
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_CLIENT_STARTUP,legacy)==1);
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_MODE,legacy)==43);
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_GRAPH_STARTUP,legacy)==(startup!=C1CP47_BRIEFING));
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_BSP_CONSTRUCT,legacy)==(startup!=C1CP47_BRIEFING));
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_ACTOR_PREFIX,legacy)==(startup!=C1CP47_BRIEFING));
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_OPENING,legacy)==(startup==C1CP47_COURSE));
  assert(C1CP47_LaneInteger(1,o.profile,C1CP47_F_FINALE,legacy)==(startup==C1CP47_COURSE));
  C1CP47_OwnerRetire(&o);
  assert(!C1CP47_OwnerCurrent(&o,epoch,r->map,1,1,0,0));
  assert(!C1CP47_OwnerArm(&o,epoch,0));
  printf("%s %s\n",name,startup==C1CP47_COURSE?"course":startup==C1CP47_BRIEFING?"briefing":"world");
 }
 assert(!C1CP47_LegacyTransition("dam","maps/dam.gsc"));
 assert(C1CP47_LegacyTransition("us_intro","maps/training.gsc")->id==C1CP47_US_INTRO);
 return 0;
}
"""


def bsp_entries(paths):
    levels, modules = {}, set()
    for path in paths:
        with zipfile.ZipFile(path) as pack:
            for info in pack.infolist():
                key = info.filename.lower().replace("\\", "/")
                if not key.startswith("maps/") or key.count("/") != 1:
                    continue
                if key.endswith(".gsc"):
                    modules.add(key)
                elif key.endswith(".bsp"):
                    levels[key[:-4] + ".gsc"] = path, info
    for name in sorted(levels.keys() & modules):
        path, info = levels[name]
        with zipfile.ZipFile(path) as pack, pack.open(info) as bsp:
            header = bsp.read(272)
            if len(header) != 272 or header[:8] != struct.pack("<4sI", b"IBSP", 59):
                raise ValueError(f"{name} needs a BSP59 world")
            length, offset = struct.unpack_from("<II", header, 8 + 29 * 8)
            if offset < 272 or offset + length > info.file_size or not 0 < length <= 16 * 1024 * 1024:
                raise ValueError(f"{name} invalid entity lump")
            bsp.seek(offset)
            data = bsp.read(length)
        if len(data) != length:
            raise ValueError(f"{name} short entity lump")
        classes = Counter(key.lower() for key in re.findall(rb'"classname"\s*"([^"]+)"', data, re.I))
        if classes == {b"worldspawn": 1, b"info_player_start": 1}:
            startup = "briefing"
        elif (classes[b"worldspawn"] == 1 and any(c.startswith(b"actor_") for c in classes)
              and any(c.startswith(b"node_") for c in classes)):
            startup = "course" if name == "maps/training.gsc" else "world"
        else:
            raise ValueError(f"{name} unexpected startup requirements")
        yield name, startup


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        for header in ("lane", "owner", "entry", "features", "config"):
            name = f"g_cod1_campaign_{header}47.h"
            relative = Path("src/game/gsc_host") / name
            candidate = CAMPAIGN / relative
            (path / name).write_bytes((candidate if candidate.is_file() else ROOT / relative).read_bytes())
        (path / "maps.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "maps.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        rows = subprocess.check_output([path / "maps.exe"], cwd=path, text=True).splitlines()
    routes = dict(row.split() for row in rows)
    assert len(routes) == 33 and Counter(routes.values()) == dict(course=1, briefing=6, world=26)
    print("PASS 33 map owners, 1056 cross-map pairs, 8415 exclusions, startup flags and epoch retirement")
    if args.archives:
        observed = dict(bsp_entries(args.archives))
        if routes != observed:
            raise ValueError(f"unmatched map evidence {set(routes.items()) ^ set(observed.items())}")
        print("PASS original BSP59 and GSC pairs, 6 briefings, 1 course and 26 worlds")


if __name__ == "__main__":
    main()
