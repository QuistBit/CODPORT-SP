#include <io.h>
#include <fcntl.h>
static void *SAReadFile(const char *name,size_t *bytes){
 char label[32];unsigned n;void *p;
 CHECK(_setmode(_fileno(stdin),_O_BINARY)!=-1);
 CHECK(fread(label,1,32,stdin)==32 && !memcmp(label,name,strlen(name)+1));
 CHECK(fread(&n,4,1,stdin)==1 && n>0 && n<=16777216);
 *bytes=n;p=malloc(n);CHECK(p&&fread(p,1,n,stdin)==n);return p;
}
