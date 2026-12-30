"""Check CPU alpha in the renderer's TGA/DDS decode and level-zero Upload32.

The GL upload function is replaced by a reader. No GL context is required.
Without --main or --manifest the probe only uses a synthetic RGBA TGA.
"""
import argparse
from pathlib import Path
import struct
import zipfile

from run_render_material_common import ROOT, archive_paths, run_probe

PREFIX = r"""
#include <stdio.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#else
#include <strings.h>
#define _stricmp strcasecmp
#endif
#include "tr_local.h"
#include "tr_cod1_image_trace.h"
#include "tr_cod1_stance_image.h"

refimport_t ri;
glconfig_t glConfig;
static cvar_t zero,one;
cvar_t *r_lowMemTextureSize=&zero,*r_lowMemTextureThreshold=&zero;
cvar_t *r_rmse=&zero,*r_simpleMipMaps=&one,*r_roundImagesDown=&one;
cvar_t *r_picmip=&one,*r_picmip2=&one,*r_texturebits=&zero,*r_colorMipLevels=&zero;
static byte *buffer;
static int size,baseLevels;
static void *temporary(int n){return malloc(n);}
static int readfile(const char *name,void **out){*out=buffer;return size;}
static void release(void *file){}
static void QDECL quiet(int level,const char *format,...){}
static void QDECL fail(int level,const char *format,...){fprintf(stderr,"renderer error %d\n",level);exit(7);}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
short LittleShort(short x){return x;}
void GL_CheckErrors(void){}
static void stats(const byte *rgba,int w,int h) {
    int i,lo=255,hi=0,zeros=0,black=0;
    for(i=0;i<w*h;i++) {
        const byte *p=rgba+i*4;
        if(!p[3])zeros++;
        if(p[3]<lo)lo=p[3];
        if(p[3]>hi)hi=p[3];
        if(p[3] && !(p[0]|p[1]|p[2]))black++;
    }
    printf("%d %d %d %d %d %d %d ",w,h,lo,hi,zeros,black,rgba[3]);
}
static void APIENTRY pixels(GLenum target,GLint level,GLint fmt,GLsizei w,GLsizei h,
                            GLint border,GLenum layout,GLenum type,const void *rgba) {
    if(level)return;
    if(!rgba || layout!=GL_RGBA || type!=GL_UNSIGNED_BYTE)exit(8);
    baseLevels++;
    stats((const byte*)rgba,w,h);
    printf("%x\n",fmt);
}
static void APIENTRY sampler(GLenum target,GLenum key,GLfloat value){}
void (APIENTRY *qglTexImage2D)(GLenum,GLint,GLint,GLsizei,GLsizei,GLint,GLenum,GLenum,const void*)=pixels;
void (APIENTRY *qglTexParameterf)(GLenum,GLenum,GLfloat)=sampler;
"""
MAIN = r"""
int main(void) {
    unsigned header[2];
    int i;
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
#endif
    one.integer=1;
    one.value=1.0f;
    glConfig.maxTextureSize=4096;
    glConfig.textureCompression=TC_EXT_COMP_S3TC;
    ri.Printf=quiet;ri.Error=fail;
    ri.FS_ReadFile=readfile;ri.FS_FreeFile=release;
    ri.Hunk_AllocateTempMemory=temporary;ri.Hunk_FreeTempMemory=free;
    for(i=0;i<256;i++)s_gammatable[i]=s_intensitytable[i]=(byte)i;
    while(fread(header,sizeof(unsigned),2,stdin)==2) {
        byte *rgba=NULL;
        int w=0,h=0,internal=0,uw=0,uh=0;
        qboolean mip=header[1]?qtrue:qfalse;
        size=(int)header[0];
        if(size<4 || size>16777216)return 2;
        buffer=(byte*)malloc(size);
        if(!buffer || fread(buffer,1,size,stdin)!=(size_t)size)return 3;
        if(!memcmp(buffer,"DDS ",4))LoadDDSFile("probe.dds",buffer,size,&rgba,&w,&h);
        else LoadTGAInternal("probe.tga",&rgba,&w,&h,qtrue,NULL);
        if(!rgba || w<=0 || h<=0)return 4;
        stats(rgba,w,h);
        baseLevels=0;
        Upload32((unsigned*)rgba,w,h,mip,mip,qfalse,qfalse,&internal,&uw,&uh,qfalse,qfalse,"probe",0);
        if(baseLevels!=1)return 5;
        free(buffer);
    }
    R_FreeImageBuffer();
    return ferror(stdin)?6:0;
}
"""


def source():
    code = (ROOT / "src/renderer/tr_image.c").read_text("utf-8", errors="replace")

    def part(first, last):
        start = code.index(first)
        stop = code.index("\n}", code.index(last, start)) + 2
        return code[start:stop] + "\n"

    return "".join((PREFIX,
                    part("static byte s_intensitytable", "void R_FreeImageBuffer("),
                    part("static void ResampleTexture(", "static void Upload32("),
                    part("static void LoadTGAInternal(", "static void LoadTGAInternal("),
                    part("static unsigned int DDS_ReadLE32(", "static void LoadDDSFile("),
                    MAIN))


def check(args):
    header = bytearray(18)
    header[2] = 2
    header[12:18] = bytes([4, 0, 4, 0, 32, 40])
    raw = bytes(header) + bytes([1, 2, 3, 0, 4, 5, 6, 255] * 8)
    cases = {"synthetic.tga": raw}
    names = ("gfx/effects/whitesmoke.tga", "gfx/effects/medium_smoke.tga",
             "gfx/effects/dark_smoke.tga", "gfx/effects/pjsmoke.dds", "gfx/effects/pjsmoke.tga",
             "gfx/effects/c47_singledetail.dds", "gfx/hud/hud@compassback.tga",
             "gfx/hud/hud@compassface.tga", "gfx/hud/hud@compasshighlight.tga",
             "gfx/hud/hud@compass_arrow.tga", "gfx/hud/hud@objective_tank.dds",
             "gfx/hud/hud@objective_friendly.dds", "gfx/reticle/mg42_cross.tga",
             "gfx/reticle/center_cross.tga", "gfx/reticle/hud@side_small_arc.tga",
             "gfx/reticle/side_skinny.tga", "ui/assets/reticle_q.tga")
    for path in archive_paths(args):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                key = info.filename.lower().replace("\\", "/")
                if key in names:
                    cases[key] = archive.read(info)
    if args.main or args.manifest:
        missing = set(names) - cases.keys()
        if missing:
            raise SystemExit(f"Missing files: {sorted(missing)}")
    payload = b"".join(struct.pack("<II", len(data), key.startswith("gfx/effects/")) + data
                       for key, data in cases.items())
    lines = run_probe(source(), "renderer", args.asan, payload)
    if len(lines) != len(cases):
        raise SystemExit("Incomplete upload data")
    failed = []
    for key, line in zip(cases, lines):
        fields = line.split()
        pixels = [int(x) for x in fields[:-1]]
        before, after = pixels[:7], pixels[7:]
        if (before[2] >= before[3] or after[2] >= after[3]
                or int(fields[-1], 16) != 0x83F3
                or (not key.startswith("gfx/effects/") and before != after)):
            failed.append(key)
        print(f"{key} alpha={before[2]}..{before[3]} -> {after[2]}..{after[3]} "
              f"zero={after[4]} blackWithAlpha={after[5]} corner={after[6]} "
              f"size={after[0]}x{after[1]} format={fields[-1]}")
    if failed:
        raise SystemExit(f"Unexpected alpha results: {failed}")
    print(f"PASS {len(cases)} renderer alpha inputs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_args = parser.add_mutually_exclusive_group()
    source_args.add_argument("--main", type=Path)
    source_args.add_argument("--manifest", type=Path)
    parser.add_argument("--asan", action="store_true")
    check(parser.parse_args())
