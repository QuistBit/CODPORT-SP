#include <io.h>
#include <fcntl.h>
static struct {char key[32];unsigned n;void*data;} archive57[128];
static unsigned total57,selected57,read57;
static void Load57(void){
 CHECK(_setmode(_fileno(stdin),_O_BINARY)!=-1);
 CHECK(fread(&total57,4,1,stdin)==1&&total57<=128);
 for(unsigned i=0;i<total57;i++){
  CHECK(fread(archive57[i].key,1,32,stdin)==32&&archive57[i].key[31]==0);
  CHECK(fread(&archive57[i].n,4,1,stdin)==1&&archive57[i].n>0&&archive57[i].n<16777216);
  archive57[i].data=malloc(archive57[i].n);
  CHECK(archive57[i].data&&fread(archive57[i].data,1,archive57[i].n,stdin)==archive57[i].n);
 }
 CHECK(getchar()==EOF);
}
static unsigned Find57(const char*s){
 for(unsigned i=0;i<total57;i++)if(!strcmp(archive57[i].key,s))return i;
 fprintf(stderr,"missing %s\n",s);abort();
}
static void Copy57(const char*s,void*b,unsigned n){
 unsigned i=Find57(s);CHECK(n<=archive57[i].n);memcpy(b,archive57[i].data,n);
}
static unsigned Open57(const char*s){
 selected57=Find57(s);read57=0;return archive57[selected57].n;
}
static size_t Read57(void*p,unsigned n){
 CHECK(n<=archive57[selected57].n-read57);
 memcpy(p,(char*)archive57[selected57].data+read57,n);read57+=n;return n;
}
static int Closed57(void){return read57==archive57[selected57].n;}
static void *SAReadFile(const char*s,size_t*bytes){
 void*p;*bytes=archive57[Find57(s)].n;p=malloc(*bytes);CHECK(p);Copy57(s,p,*bytes);return p;
}
