"""Verify complete, mutable CW records against GAME's private comparison images.

MSVC x86. Without --main or --manifest only synthetic definitions are used.
With local PK3s also replay the 48-row Mask and CAR ownership suite, passing
the weapon definitions over stdin. Use --full for every live byte in row 47.
"""
from pathlib import Path
import argparse
import re
import struct
import subprocess
import tempfile
import zipfile

from run_render_material_common import archive_paths

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game"


def payload(paths):
    if not paths:
        return b""
    chosen = next(p for p in paths if p.name.lower() == "pak0.pk3")
    result = bytearray()
    with zipfile.ZipFile(chosen) as archive:
        members = [p for p in archive.infolist()
                   if p.filename.lower().startswith("weapons/sp/") and not p.is_dir()]
        assert len(members) == 48
        for member in members:
            name = member.filename[11:].lower().encode("ascii")
            assert re.fullmatch(rb"[a-z0-9_-]{1,63}", name) and 0 < member.file_size < 16384
            data = archive.read(member)
            result += struct.pack("<64sI", name, len(data)) + data
    return bytes(result)


def function(text, name):
    start = re.search(r"(?m)^int\s+" + name + r"\s*\(", text).start()
    return text[start:text.index("\n}", start) + 2]


READER = r"""
#include <fcntl.h>
#include <io.h>
static char names[48][64],definitions[48][CW_TEXT_SIZE];
static unsigned sizes[48];
static void load(void){
 _setmode(_fileno(stdin),_O_BINARY);
 for(unsigned i=0;i<48;i++){
  CHECK(fread(names[i],64,1,stdin)==1&&memchr(names[i],0,64));
  CHECK(fread(sizes+i,4,1,stdin)==1&&sizes[i]<CW_TEXT_SIZE);
  CHECK(fread(definitions[i],sizes[i],1,stdin)==1);
 }
}
static int WRList(void*u,char*out,int cap){
 int n=0;for(int i=0;i<48;i++){int z=(int)strlen(names[i])+1;CHECK(n+z<cap);memcpy(out+n,names[i],z);n+=z;}
 return 48;
}
static int WRRead(void*u,const char*path,char*out,int cap){
 CHECK(!strncmp(path,"weapons/sp/",11));
 for(int i=0;i<48;i++)if(!strcmp(path+11,names[i])){CHECK(sizes[i]<=(unsigned)cap);memcpy(out,definitions[i],sizes[i]);return sizes[i];}
 return -1;
}
"""


DRIVER = r"""
static int compare_image(const c1CWImage_t*w,const cwDef_t*d){
 static const unsigned char blank[CW_TEXT_SIZE]={0};
 const unsigned char*p=(const unsigned char*)d;
 unsigned i=w->prefix;
 int result=C1CWI_Equal(w,d);
 if((i^w->complement)!=65535u||i<C1CWI_TEXT||i>C1CWI_END||(i-C1CWI_TEXT)%C1CWI_BLOCK){
    CHECK(!result);return 0;
 }
 CHECK(result==(!memcmp(p,w->packed,i)&&!memcmp(p+i,blank,C1CWI_END-i)&&
    !memcmp(p+C1CWI_END,w->packed+i,C1CWI_TAIL)));
#if C1EXACT242_VECTOR_PATH || defined(__SSE2__)
 CHECK(result==C1CWI_EqualSSE2(p,w->packed,i));
#endif
#if defined(_MSC_VER) && _MSC_VER>=1800 && (defined(_M_IX86)||defined(_M_X64))
 if(R325_HasAvx2())CHECK(result==C1CWI_EqualAVX2(p,w->packed,i));
#endif
 return result;
}
static void images(void){
 static cwDef_t live;
 static c1CWImage_t image;
 unsigned char*p=(unsigned char*)&live;
 unsigned i,j,changed=0;
 for(unsigned tail=0;tail<=CW_TEXT_SIZE;tail+=128){
  memset(&live,0x55,sizeof(live));memset(live.text+tail,0,CW_TEXT_SIZE-tail);
  C1CWI_Capture(&image,&live);
  CHECK(image.prefix==C1CWI_TEXT+tail&&compare_image(&image,&live));
  for(i=0;i<5;i++){
   unsigned edge[]={0,image.prefix-1,image.prefix,C1CWI_END-1,sizeof(live)-1};
   j=edge[i];p[j]^=1;CHECK(!compare_image(&image,&live));p[j]^=1;
  }
  image.complement^=1;CHECK(!compare_image(&image,&live));image.complement^=1;
  image.packed[image.prefix]^=1;CHECK(!compare_image(&image,&live));image.packed[image.prefix]^=1;
  CHECK(compare_image(&image,&live));
 }
 memset(&live,0,sizeof(live));live.text[4083]=42;
 C1CWI_Capture(&image,&live);
 for(i=0;i<sizeof(live);i++){
  p[i]^=1;CHECK(!compare_image(&image,&live));p[i]^=1;++changed;
 }
 CHECK(compare_image(&image,&live));
 /* Mutate every retained byte in a partial image. The unselected bytes
  * after its tail do not confer ownership of any part of the live span. */
 for(i=0;i<sizeof(image.packed);i++){
  image.packed[i]^=7;
  CHECK(compare_image(&image,&live)==(i>=image.prefix+C1CWI_TAIL));
  image.packed[i]^=7;
 }
 memset(&live,0x5c,sizeof(live));C1CWI_Capture(&image,&live);
 for(i=0;i<sizeof(live);i++){
  p[i]^=0x40;CHECK(!compare_image(&image,&live));p[i]^=0x40;
 }
 CHECK(compare_image(&image,&live));
 printf("PASS paired scalar and vector comparisons for every live byte and retained boundary\n");
 for(i=0;i<3;i++){
  const unsigned invalid[]={C1CWI_TEXT-1,C1CWI_TEXT+1,C1CWI_END+128};
  image.prefix=(unsigned short)invalid[i];image.complement=(unsigned short)~invalid[i];
  CHECK(!compare_image(&image,&live));
 }
 printf("PASS %u live bytes, zero blocks, full text and malformed snapshots\n",changed);
}
int main(int argc,char**argv){
 images();
 if(argc>1){
  int families;
  load();WRLoad();WRPrime();
  CHECK(WRRegistryFingerprint(&families)==0x56ad0aa0u&&families==43);
  for(unsigned i=0;i<48;i++){
   unsigned char*p=(unsigned char*)cwDefs[i].text+CW_TEXT_SIZE-1;
   CHECK(compare_image(&carCurrentCache.definitions[i],cwDefs+i));
   *p^=1;
   CHECK(!Cod1WeaponRegistrySnapshot(CW_RegistryRevision(),CW_Count()));
   CHECK(!WRMask()&&!CAR_CacheMatches());
   *p^=1;
   CHECK(WRMask()&&CAR_CacheMatches());
  }
  WRCheck(0,atoi(argv[1])?sizeof(cwDef_t):1);
 }
 return 0;
}
"""


def source():
    shared = (GAME / "q_shared.c").read_text("utf8")
    support = "\n".join(function(shared, n) for n in ("Q_islower", "Q_stricmpn"))
    mask = (OVERLAY / "g_cod1_weapon_mask.inc").read_text("utf8")
    mask = mask[mask.index("typedef struct {unsigned revision;int count;"):
                mask.index("static int Cod1WeaponMaskCapture(")]
    baseline = (ROOT / "tools/tests/weapon_registry_cost_test.c").read_text("utf8")
    code = (baseline[:baseline.index("static int WRList(")] + READER +
            baseline[baseline.index("static int WRMask("):baseline.index("static void WRLayout(")] +
            baseline[baseline.index("#define STATE("):baseline.index("static uint64_t WRFT(")] + DRIVER)
    return (code.replace('#include "q_stricmpn_actual.inc"', support)
            .replace('#include "weapon_mask_current.inc"', mask)
            .replace('#include "weapon_registry_cost_build.h"', ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    data = payload(archive_paths(args))
    if args.full and not data:
        parser.error("--full requires --main or --manifest")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "registry.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/W3", "/MT", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(OVERLAY), "/I" + str(GAME),
                        *flags, "registry.c", "/link", "/incremental:no"], cwd=path, check=True)
        argv = [str(int(args.full))] if data else []
        subprocess.run([path / "registry.exe", *argv], cwd=path, input=data, check=True)


if __name__ == "__main__":
    main()
