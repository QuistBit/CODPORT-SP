/* Packed query cases reach actual SV_EntityContact. */
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include "server.h"
#undef NDEBUG
#include <assert.h>
#include "contact.inc"
void SelectTriggerMap(const void*,int);
void ClearTriggerMap(void);
typedef struct {
    int model;
    vec3_t mins,maxs,origin,angles;
} Test;
int main(int argc,char**argv){
    Test input;
    unsigned count=0;
    sharedEntity_t e={0};
    FILE*f;
    void*bytes;
    long size;
    assert(argc==2&&sizeof(input)==52);
    f=fopen(argv[1],"rb");assert(f);
    assert(!fseek(f,0,SEEK_END)&&(size=ftell(f))==12537132&&!fseek(f,0,SEEK_SET));
    bytes=malloc(size);
    assert(bytes&&fread(bytes,1,size,f)==size&&!fclose(f));
    SelectTriggerMap(bytes,size);
    assert(_setmode(_fileno(stdin),_O_BINARY)>=0&&_setmode(_fileno(stdout),_O_BINARY)>=0);
    e.s.number=141;e.r.bmodel=qtrue;e.r.linked=qtrue;e.r.contents=CONTENTS_TRIGGER;
    while(fread(&input,sizeof(input),1,stdin)==1){
        qboolean result;
        e.s.modelindex=input.model;
        VectorCopy(input.origin,e.r.currentOrigin);
        VectorCopy(input.angles,e.r.currentAngles);
        result=SV_EntityContact(input.mins,input.maxs,&e,qtrue);
        assert(result==qtrue||result==qfalse);
        assert(fwrite(&result,4,1,stdout)==1);
        ++count;
    }
    assert(feof(stdin)&&!ferror(stdin)&&!fflush(stdout));
    ClearTriggerMap();free(bytes);
    return 0;
}
