"""Differential replay of CGAME impact alias loading.

By default, no game files are needed. --main or --manifest adds the local
soundaliases/*.csv in sorted table order over stdin. No audio is played.
The file and sound callbacks record their order, including failed attempts.
"""
import argparse
from pathlib import Path
import random
import struct
import zipfile

from run_render_material_common import ROOT, archive_paths, run_probe

PREFIX = r'''
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <stdint.h>
#include <string.h>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
#include "bg_cod1_soundalias.h"
#define CHECK(x) do { if(!(x)) {fprintf(stderr,"impact check failed at %d: %s\n",__LINE__,#x); exit(2);} } while(0)
typedef int sfxHandle_t;
#define MAX_QPATH 64
'''

FIXTURE = r'''
typedef struct {int tableErrors;ciSound sound[2][CI_MATERIALS];} state;
static state ciState, expected;
static struct {char mapname[MAX_QPATH];} cgs;
static struct {int size,grouped;char *data;} files[CI_FILES];
static int nfiles,mode,position,opens,registers,prints,allocFail,attempts;
static char names[CI_FILES][MAX_QPATH];
static uint64_t bytes,scans;
static char history[1<<21];static size_t used,compareAt;
static int comparing;
static void record(char type,const char *s) {
    size_t n=strlen(s)+1;
    if(comparing) {
        CHECK(compareAt+1+n<=used && history[compareAt++]==type);
        CHECK(!memcmp(history+compareAt,s,n));
        compareAt+=n;
    } else {
        CHECK(used+1+n<=sizeof(history));
        history[used++]=type;memcpy(history+used,s,n);used+=n;
    }
}
static void CG_Printf(const char *fmt,...) {
    char text[512];va_list ap;
    va_start(ap,fmt);vsnprintf(text,sizeof(text),fmt,ap);va_end(ap);
    ++prints;record('!',text);
}
static int ciFileNames(const char *path,char (*dst)[MAX_QPATH]) {
    int i;record('L',path);
    for(i=0;i<nfiles;i++)snprintf(dst[i],MAX_QPATH,"%03d.csv",i);
    return nfiles;
}
static int ceRead(const char *path,char **text,int limit) {
    int i=position++,n;
    CHECK(i<nfiles);record('R',path);n=files[i].size;
    if(n<0 || n>limit)return -1;
    *text=(char *)malloc((size_t)n+1);CHECK(*text);
    memcpy(*text,files[i].data,(size_t)n);(*text)[n]=0;
    return n;
}
static int ciFileExists(const char *path) {
    record('F',path);++opens;
    return !strstr(path,"missing") && (mode!=2 || opens%7!=2);
}
static int trap_S_RegisterSound(const char *path) {
    record('S',path);++registers;
    return !mode || (mode==2 && registers%3==2) ? 0 : registers;
}
static int scan(const char *data,int n,const char *name,cwSoundAliasVariant *rows,int count) {
    bytes+=n;++scans;
    return CW_SoundAliasVariants(data,n,name,rows,count);
}
static void *batchAlloc(size_t n) {
    ++attempts;
    CHECK(position>0 && n>0 && n<=(size_t)files[position-1].size);
    return allocFail ? NULL : malloc(n);
}
#define CW_SoundAliasVariants scan
'''

REFERENCE = r'''
/* Full scan reference. Metafields, capacity, sequence deduplication and
 * failure callbacks are part of the observable result, even with no sound
 * device. */
static void reference(char (*list)[MAX_QPATH]) {
    int n=ciFileNames("soundaliases",list),t,c,m,total=0;
    if(n<0){++ciState.tableErrors;return;}
    for(t=0;t<n;t++) {
        char *data,path[128];int size;
        snprintf(path,sizeof(path),"soundaliases/%s",list[t]);
        size=ceRead(path,&data,CE_CSV_LIMIT);if(size<0)continue;
        if(size>CI_SOUND_BYTES-total){free(data);++ciState.tableErrors;break;}
        total+=size;
        for(c=0;c<2;c++)for(m=0;m<CI_MATERIALS;m++) {
            ciSound *s=&ciState.sound[c][m];
            cwSoundAliasVariant rows[CI_SOUND_VARIANTS+1];int i,j,num;
            char key[96];
            if(s->count)continue;
            snprintf(key,sizeof(key),"bullet_%s_%s",c?"large":"small",ciMaterials[m]);
            num=CW_SoundAliasVariants(data,size,key,rows,CI_SOUND_VARIANTS+1);
            if(num>CI_SOUND_VARIANTS) {
                CG_Printf("CoD1 IMPACT_R1: %s exceeds %d sound variants; using first supported variants.\n",key,CI_SOUND_VARIANTS);
                num=CI_SOUND_VARIANTS;
            }
            for(i=0;i<num;i++) {
                cwSoundAliasVariant *v=&rows[i];int h;
                if(!CW_SoundAliasLoadSpecMatches(v->loadspec,cgs.mapname))continue;
                for(j=0;j<s->count;j++) {
                    const cwSoundAliasVariant *old=&s->variant[j].native;
                    if(old->sequence==v->sequence && !strcmp(old->path,v->path))break;
                }
                if(j<s->count || !ciFileExists(v->path))continue;
                h=trap_S_RegisterSound(v->path);if(!h)continue;
                s->variant[s->count].native=*v;s->variant[s->count++].handle=h;
            }
        }
        free(data);
    }
}
#define malloc batchAlloc
'''

WRAP = r'''
#undef malloc
static int checkedBegin(ciAliasBatch *b,const char *s,int size) {
    int prev=attempts,ok=ciAliasBatchBegin(b,s,size),want=files[position-1].grouped;
    if(allocFail && attempts>prev)CHECK(!ok);
    else if(want>=0)CHECK(ok==want);
    return ok;
}
#define ciAliasBatchBegin checkedBegin
'''

REPLAY = r'''
static int getint(void) {int n=0;CHECK(fread(&n,4,1,stdin)==1);return n;}
static void getfiles(void) {
    int i;nfiles=getint();CHECK(nfiles>0 && nfiles<CI_FILES);
    for(i=0;i<nfiles;i++) {
        int n;files[i].grouped=getint();files[i].size=n=getint();
        CHECK(n>=-1 && n<=CE_CSV_LIMIT+1);
        files[i].data=(char *)malloc(n>0 ? (size_t)n : 1);CHECK(files[i].data);
        if(n>0)CHECK(fread(files[i].data,1,(size_t)n,stdin)==(size_t)n);
    }
}
static void dropfiles(void){int i;for(i=0;i<nfiles;i++)free(files[i].data);}
static void reset(int check) {
    memset(&ciState,0,sizeof(ciState));
    position=opens=registers=prints=attempts=0;
    comparing=check;
    if(check)compareAt=0;else used=0;
    bytes=scans=0;
}
static void binary(void) {
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
#endif
}
'''

CHECKS = r'''
int main(void) {
    int j,n,tries=0,failures=0,limitChecks=0;
    binary();n=getint();
    for(j=0;j<n;j++) {
        int real=getint();getfiles();
        for(mode=0;mode<3;mode++) {
            uint64_t baseBytes,baseScans;
            strcpy(cgs.mapname,mode==2?"maps/Truckride.bsp":"maps/burnville.bsp");
            reset(0);reference(names);
            expected=ciState;baseBytes=bytes;baseScans=scans;
            for(allocFail=0;allocFail<=!real;allocFail++) {
                reset(1);ciLoadSounds(names);
                CHECK(compareAt==used && !memcmp(&ciState,&expected,sizeof(ciState)));
                CHECK(bytes<=baseBytes && scans<=baseScans);
                CHECK(!ciState.tableErrors);
                ++tries;
                if(attempts && allocFail)++failures;
                if(prints)++limitChecks;
                if(real)printf("local CSV mode=%d scans=%llu->%llu decoded_bytes=%llu->%llu probes=%d registrations=%d\n",
                    mode,(unsigned long long)baseScans,(unsigned long long)scans,(unsigned long long)baseBytes,
                    (unsigned long long)bytes,opens,registers);
            }
        }
        dropfiles();
    }
    CHECK(tries>0 && failures>0 && limitChecks>0);
    printf("impact alias groups: %d replays, %d forced allocation failures, %d variant-limit checks\n",tries,failures,limitChecks);
    return 0;
}
'''

def source(impact=None):
    base = ROOT / "tools/source-revisions/campaign/src/cgame"
    def active(name):
        p = base / name
        return (p if p.exists() else ROOT / "src/cgame" / name).read_text("utf-8")
    if impact is None:
        impact = active("cg_cod1_impacts.h")
    table = active("cg_cod1_impact_table.h")
    fx = active("cg_cod1_efx.h")
    def span(s, begin, end):
        first = s.index(begin)
        return s[first:s.index(end, first)]
    return (PREFIX +
            span(table, "#define CI_MATERIALS", "static const char *ciCategories") +
            span(fx, "#define CE_CSV_LIMIT ", "\n") + "\n" +
            span(impact, "#define CI_FILES ", "static struct {") +
            FIXTURE + REFERENCE +
            span(impact, "typedef struct { char name[96]", "static void ciLoadSounds(") +
            WRAP + span(impact, "static void ciLoadSounds(", "void CG_Cod1ImpactPrepare(") +
            REPLAY + CHECKS)


def local_tables(args):
    tables = {}
    for path in archive_paths(args):
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                key = entry.filename.lower().replace("\\", "/")
                if key.startswith("soundaliases/") and key.endswith(".csv") and key.count("/") == 1:
                    if entry.file_size > 1024 * 1024:
                        raise ValueError(f"{key} exceeds the CGAME CSV limit")
                    tables[key] = archive.read(entry)
    if (args.main or args.manifest) and not tables:
        raise ValueError("No sound alias tables in the selected original archives")
    return [(-1, data) for key, data in sorted(tables.items())]


def synthetic():
    basic = b"name,file,sequence,loadspec\n"
    key = b"bullet_small_wood"
    wood = key + b",timber.wav,3,!Truckride\n"
    cold = key + b",snow.wav,3,Truckride\n"
    mixed = (b'\xef\xbb\xbf"# metadata",ignored\r\n,,,\n"NaMe","file",sequence,vol_min,vol_max,'
             b'pitch_min,pitch_max,dist_min,dist_max,probability,channel,loadspec,masterslave\r'
             b'"BULLET_SMALL_WOOD" ,"oak.wav",9,2,1,1.3,1.2,0,500,-4,"a,b",!Truckride,master\n'
             b'bullet_small_wood,oak.wav,9\nbullet_small_wood,oak.wav,8\n'
             b'bullet_small_wood,missing.wav,9\nbullet_small_wood,bad:dir/x.wav,5\r\n'
             b'"bullet_large_rock","quoted,""file""",0\nbullet_large_rock,stone.wav,1\n'
             b'bullet_small_wood\x00junk,embedded.wav,1\nbullet_small_wood,noquote.wav,2,'
             + b"x"*256 + b'\r\n"bullet_small_wood"!,invalid.wav\n"bullet_small_wood,open.wav')
    yield [(1, mixed), (1, basic + wood + cold)]
    yield [(1, basic + wood + cold), (1, mixed)]
    yield [(1, basic + b"unrelated,other.wav\n"), (1, basic), (1, b"name,file")]
    yield [(0, None), (0, b""), (0, b"\n#only comments"), (0, b"\xef\xbb")]
    yield [(0, b"file,name\rabc.wav,bullet_small_wood\r"),
           (0, b"name,file,name\nother,last.wav,bullet_small_wood\n")]
    yield [(0, b"name,bad\nother,file\nbullet_small_wood,recovered.wav\n"),
           (0, b"name,file," + b"z"*256 + b"\n" + basic + wood)]
    yield [(1, b'name,file,file\nbullet_small_wood,wrong.wav,right.wav\n'),
           (0, b"name,bad\nbullet_large_dirt,skipped.wav\n")]
    # More than 64 valid variants, far beyond 4 KiB and many disjoint ranges.
    interleaved = b"".join(
        (b"bullet_small_wood,timber/%03d.wav,%d,\n"
         b"bullet_large_dirt,dirt/%03d.wav,%d,\r\n"
         b"bullet_small_wood,../invalid.wav,2,\r" % (i, i, i, i)) for i in range(160))
    yield [(1, basic + interleaved), (1, basic + cold)]
    # Vary case, quotes, delimiters, invalid cells, comments and final newline.
    rng = random.Random(2003)
    titles = [b"bullet_large_wood", b"BULLET_SMALL_WOOD", b"Bullet_Large_Flesh", b"unused", b"# ignored", b""]
    for _ in range(24):
        data = bytearray(basic)
        for i in range(32):
            name = rng.choice(titles)
            if rng.randrange(3) == 1:
                name = b'"' + name + b'"'
            data.extend(name + b"," + rng.choice((b"ok.wav", b'"quoted.wav"', b"missing.wav", b"bad:dir", b"")))
            data.extend(b"," + str(i % 5).encode() + b"," + rng.choice((b"", b"!Truckride", b"Truckride")))
            data.extend(rng.choice((b"\n", b"\r", b"\r\n")))
        yield [(1, bytes(data).rstrip(b"\r\n"))]


def encode(tables):
    out = bytearray(struct.pack("<i", len(tables)))
    for expected, data in tables:
        out.extend(struct.pack("<ii", expected, len(data) if data is not None else -1))
        out.extend(data or b"")
    return out


def payload(args):
    cases = [(0, group) for group in synthetic()]
    local = local_tables(args)
    if local:
        cases.append((1, local))
    data = bytearray(struct.pack("<i", len(cases)))
    for real, group in cases:
        data.extend(struct.pack("<i", real))
        data.extend(encode(group))
    return bytes(data)


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument("--main", type=Path)
    source_group.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    opts = options()
    print("\n".join(run_probe(source(), "game", opts.asan, payload(opts))))
