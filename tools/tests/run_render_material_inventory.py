"""Read local PK3s and check script FX with CGAME's mode 6 reader.

Pass --main <Main> or --manifest <map-process-report.json>. The optional
--list report contains resource names, not original definitions or pixels.
A parsed definition still needs successful renderer registration at runtime.
"""
import argparse
from collections import Counter
from contextlib import ExitStack
import json
from pathlib import Path
import re
import struct
import zipfile

from run_render_material_common import archive_paths, run_probe

KINDS = ("", "particle", "light", "fxrunner", "emitter", "decal",
         "tail", "line", "sound", "orientedparticle")
C_PROBE = r"""
#include <stdint.h>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
#include "cg_cod1_efx_parse.h"
static char bytes[CEFX_FILE_LIMIT+1];
static ceDefinition result;
int main(void) {
    unsigned char head[4];
    char error[256];
    int i, j;
#ifdef _WIN32
    _setmode(_fileno(stdin), _O_BINARY);
#endif
    for (;;) {
        int mode=fgetc(stdin);
        uint32_t n;
        if(mode==EOF) return ferror(stdin)?2:0;
        if(fread(head,1,4,stdin)!=4) return 3;
        n=(uint32_t)head[0]|((uint32_t)head[1]<<8)|((uint32_t)head[2]<<16)|((uint32_t)head[3]<<24);
        if(n>CEFX_FILE_LIMIT || fread(bytes,1,n,stdin)!=n)return 4;
        bytes[n]=0;error[0]=0;
        if(!ceParseMode(bytes,n,&result,error,mode)){
            error[strcspn(error,"[\t\r\n")]=0;
            printf("refused\t%s\n",error);
            continue;
        }
        printf("parsed");
        for(i=0;i<result.count;i++) {
            const cePrimitive *p=&result.prim[i];
            printf("\tk:%d",p->type);
            for(j=0;j<p->shaderCount;j++) printf("\ts:%s",p->shaders[j]);
            for(j=0;j<p->modelCount;j++) printf("\tm:%s",p->models[j]);
            for(j=0;j<p->playCount;j++) printf("\tc:%s",p->play[j]);
            for(j=0;j<p->emitCount;j++) printf("\tc:%s",p->emit[j]);
            for(j=0;j<p->impactCount;j++) printf("\tc:%s",p->impact[j]);
            for(j=0;j<p->deathCount;j++) printf("\tc:%s",p->death[j]);
            for(j=0;j<p->soundCount;j++) printf("\ta:%s",p->sounds[j]);
        }
        putchar('\n');
    }
}
"""


def parse_fx(data, asan, modes=None):
    modes = modes or {}
    raw = b"".join(struct.pack("<BI", modes.get(k, 6), len(v)) + v for k, v in data.items())
    out = run_probe(C_PROBE, "cgame", asan, raw)
    if len(out) != len(data):
        raise RuntimeError("Incomplete parser results")
    results = {}
    for key, line in zip(data, out):
        status, *fields = line.split("\t")
        if status == "refused":
            results[key] = {"refused": fields[0].strip()}
            continue
        if status != "parsed":
            raise ValueError(status)
        items = {"k": [], "c": [], "s": [], "m": [], "a": []}
        for field in fields:
            kind, value = field.split(":", 1)
            items[kind].append(KINDS[int(value)] if kind == "k" else value)
        results[key] = {"kinds": dict(Counter(items["k"])), "shaders": sorted(set(items["s"])),
                        "models": sorted(set(items["m"])), "children": sorted(set(items["c"]))}
        if items["a"]:
            results[key]["sound_aliases"] = sorted(set(items["a"]))
    return results


def dependency_issue(name, records, files, stack=()):
    if name in stack:
        return "cycle " + name
    if len(stack) > 8:  # ceScriptRegister starts at depth zero.
        return "depth " + name
    if name not in records:
        return "missing " + name
    row = records[name]
    if "refused" in row:
        return "child refused " + name
    if stack and row.get("sound_aliases"):
        return "nested Sound " + name
    for model in row["models"]:
        if model not in files:
            return "missing " + model
    for child in row["children"]:
        error = dependency_issue(child, records, files, stack + (name,))
        if error:
            return error
    return None


def load_archives(paths):
    with ExitStack() as stack:
        files = {}
        for path in paths:
            archive = stack.enter_context(zipfile.ZipFile(path))
            for info in archive.infolist():
                key = info.filename.lower().replace("\\", "/")
                if not info.is_dir():
                    files[key] = (archive, info)
        data = {}
        large = []
        for key in sorted(files):
            if key.startswith("fx/") and key.endswith(".efx"):
                archive, info = files[key]
                if info.file_size > 131072:
                    large.append(key)
                else:
                    data[key] = archive.read(info)
        return set(files), data, large


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--main", type=Path)
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--list", action="store_true", help="Emit JSON with per-resource results")
    args = parser.parse_args()
    files, data, large = load_archives(archive_paths(args))
    if not data:
        parser.error("No local fx/*.efx files")
    records = parse_fx(data, args.asan)
    records.update({name: {"refused": "file over CEFX_FILE_LIMIT"} for name in large})
    problems = Counter()
    for name, row in records.items():
        if "refused" in row:
            problems[re.sub(r"^line \d+: ", "", row["refused"])] += 1
        else:
            error = dependency_issue(name, records, files)
            if error:
                row["dependency"] = error
    ready = {k: v for k, v in records.items() if not ({"refused", "dependency"} & v.keys())}
    counts = dict(total=len(records), parsed=len(records) - sum(problems.values()),
                  dependency_chain_parsed=len(ready))
    if args.list:
        print(json.dumps({"counts": counts, "refusals": problems, "effects": records}, sort_keys=True))
    else:
        print("CGAME script FX mode 6", counts)
        for name, number in problems.most_common():
            print(f"{number:4} {name}")
        print("Renderer shader handles and map-specific sound aliases require a live registration check.")
    if not ready:
        raise SystemExit("No usable definition chains")


if __name__ == "__main__":
    main()
