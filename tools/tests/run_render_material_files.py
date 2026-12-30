"""Exercise the actual shader file scanner with a synthetic virtual filesystem."""
import argparse
from run_render_material_common import ROOT, run_probe

PREFIX = r"""
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX_QPATH 64
#define CVAR_ROM 1
#define h_low 0
#define PRINT_ALL 0
#define PRINT_WARNING 1
#define PRINT_DEVELOPER 2
#define Com_sprintf snprintf

static char *s_shaderText;
static int shaderChecksumLookup[2];
static int emptyOnly, reads, freed, lists, warnings, emptyWarnings, fx, indexed;
static char *effects[] = {"empty.shader", "one.shader"};
static char *scripts[] = {"first.shader", "zero.shader", "failed.shader",
    "null.shader", "oversize.shader", "second.shader"};

static char **listFiles(const char *dir, const char *suffix, int *num) {
    (void)suffix;
    lists++;
    if (!strcmp(dir,"fxshaders")) { *num=emptyOnly?1:2; return effects; }
    *num=emptyOnly?0:6;
    return scripts;
}
static void freeList(char **files) { (void)files; lists--; }
static int readFile(const char *path, void **out) {
    const char *name=strchr(path,'/')+1;
    const char *content;
    *out=NULL;
    if (!strcmp(name,"failed.shader")) return -1;
    if (!strcmp(name,"null.shader")) return 0;
    content=(!strcmp(name,"empty.shader") || !strcmp(name,"zero.shader")) ? "" : name;
    *out=malloc(strlen(content)+1);
    if (!*out) exit(2);
    strcpy((char *)*out, content);
    reads++;
    return !strcmp(name,"oversize.shader") ? 16*1024*1024+1 : (int)strlen(content);
}
static void freeFile(void *p) {
    if (!p) exit(3);
    free(p);
    freed++;
}
static void message(int level,const char *fmt,...) {
    char text[512];
    va_list ap;
    if (level!=PRINT_WARNING) return;
    va_start(ap,fmt); vsnprintf(text,sizeof(text),fmt,ap); va_end(ap);
    warnings++;
    if (strstr(text,"empty.shader") || strstr(text,"zero.shader")) emptyWarnings++;
}
static void getVar(const char *key,const char *value,int flags) {
    (void)key; (void)value; (void)flags;
}
static void setVar(const char *key,const char *value) {
    if (!strcmp(key,"r_cod1EfxShaders")) fx=atoi(value);
}
static void *allocText(int size,int type) { (void)type; return calloc(1,size); }
static void BuildShaderChecksumLookup(void) { indexed++; }
static struct {
    char **(*FS_ListFiles)(const char*,const char*,int*);
    void (*FS_FreeFileList)(char**);
    int (*FS_ReadFile)(const char*,void**);
    void (*FS_FreeFile)(void*);
    void (*Printf)(int,const char*,...);
    void (*Cvar_Get)(const char*,const char*,int);
    void (*Cvar_Set)(const char*,const char*);
    void *(*Hunk_Alloc)(int,int);
} ri={listFiles,freeList,readFile,freeFile,message,getVar,setVar,allocText};
"""

MAIN = r"""
int main(void) {
    ScanAndLoadShaderFiles();
    if (!s_shaderText || strcmp(s_shaderText,"\nsecond.shader\nfirst.shader\none.shader")) return 4;
    if (indexed!=1 || fx!=1 || lists || reads!=6 || reads!=freed) return 5;
    free(s_shaderText);
    printf("mixed warnings=%d empty=%d\n", warnings,emptyWarnings);
    emptyOnly=1;
    warnings=emptyWarnings=0;
    ScanAndLoadShaderFiles();
    if (s_shaderText || indexed!=1 || fx || lists || reads!=7 || reads!=freed) return 6;
    printf("empty-only warnings=%d empty=%d\n", warnings,emptyWarnings);
    return 0;
}
"""


def source():
    code = (ROOT / "src/renderer/tr_shader.c").read_text("utf-8", errors="replace")
    start = code.index("#define MAX_SHADER_FILES ")
    end = code.index("\n}", code.index("static void ScanAndLoadShaderFiles(", start)) + 2
    return PREFIX + code[start:end] + MAIN


def check(asan):
    observed = run_probe(source(), "renderer", asan)
    # Mixed: failed read, missing storage and the size limit must all warn.
    # Empty-only: report that no shaders were loaded, with no per-file error.
    if observed != ["mixed warnings=3 empty=0", "empty-only warnings=1 empty=0"]:
        raise AssertionError(observed)
    print("Shader loading order, empty files, read failures and size limits OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    check(parser.parse_args().asan)
