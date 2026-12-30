#include <io.h>
#include <fcntl.h>
#include <stdarg.h>
void dllEntry(int (QDECL *)(int,...));
int ProbeFeature(c1cp47Feature f){assert(f==C1CP47_F_RIGS);return 0;}
static int opened,readsDone,closed,remaining;
static int QDECL filesystem(int op,...){
    va_list ap;int result=0;
    va_start(ap,op);
    if(op==G_FS_FOPEN_FILE){
        const char *path=va_arg(ap,const char *);
        fileHandle_t *file=va_arg(ap,fileHandle_t *);
        assert(!strncmp(path,"xanim/",6)&&va_arg(ap,int)==FS_READ&&!*file);
        assert(!remaining&&opened==closed);
        printf("?%s\n",path);
        assert(fread(&remaining,4,1,stdin)==1&&remaining>0);
        result=remaining;*file=13;opened++;
    }else if(op==G_FS_READ){
        void *bytes=va_arg(ap,void *);
        int n=va_arg(ap,int);
        assert(va_arg(ap,int)==13&&opened==closed+1&&n==remaining);
        assert(fread(bytes,1,n,stdin)==(size_t)n);
        remaining=0;readsDone++;
    }else if(op==G_FS_FCLOSE_FILE){
        assert(va_arg(ap,int)==13&&!remaining&&opened==closed+1);
        closed++;
    }else if(op!=G_PRINT){fprintf(stderr,"unexpected op %d\n",op);abort();}
    va_end(ap);return result;
}
